import json
import os
import sys
from typing import List, Dict, Any
from pathlib import Path
from dataclasses import dataclass, asdict
from google.generativeai import GenerativeModel
import google.generativeai as genai
from dotenv import load_dotenv
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
import openai  # For embeddings if needed

load_dotenv()

@dataclass
class RepoFeature:
    """Normalized schema for repository features"""
    repo_id: str
    name: str
    url: str
    tech_stack: List[str]
    project_summary: str
    main_language: str
    has_readme: bool
    key_files: List[Dict[str, str]]
    usage_examples: List[str]
    installation_steps: List[str]
    contributors: List[str]
    file_count: int

@dataclass
class TechStack:
    """Tech stack with curated good repos"""
    stack_id: str
    display_name: str
    good_repos: List[RepoFeature]

@dataclass
class GenerationInput:
    """Input payload for LLM README generation"""
    user_repo: RepoFeature
    matched_stacks: List[str]
    reference_repos: List[RepoFeature]
    guidelines: Dict[str, Any]

class AutoDocGenerator:
    def __init__(self, gemini_api_key: str):
        genai.configure(api_key=gemini_api_key)
        self.model = GenerativeModel('gemini-2.5-flash')
        
    def normalize_features(self, raw_features: Dict[str, Any]) -> RepoFeature:
        """Convert your raw extraction to normalized schema"""
        return RepoFeature(
            repo_id=raw_features.get("repo_id", "unknown"),
            name=raw_features.get("name", "Unknown Project"),
            url=raw_features.get("url", ""),
            tech_stack=raw_features.get("tech_stack", []),
            project_summary=raw_features.get("project_summary", 
                raw_features.get("original_readme", "")[:200] + "..."),
            main_language=raw_features.get("project_observations", {}).get("main_language", "Unknown"),
            has_readme=raw_features.get("project_observations", {}).get("has_readme", False),
            key_files=[{
                "path": f["file"], 
                "role": f["file_role"], 
                "summary": f["technical_summary"]
            } for f in raw_features.get("file_summaries", [])[:10]],  # Top 10
            usage_examples=raw_features.get("usage_examples", []),
            installation_steps=raw_features.get("installation_steps", []),
            contributors=raw_features.get("contributors", []),
            file_count=raw_features.get("project_observations", {}).get("total_files", 0)
        )
    
    def load_reference_dataset(self, dataset_path: str) -> Dict[str, List[RepoFeature]]:
        """Load good repos grouped by tech stack"""
        stacks = {}
        if Path(dataset_path).suffix == '.jsonl':
            for line in Path(dataset_path).read_text().splitlines():
                repo_data = json.loads(line)
                stack_id = repo_data.get("stack_id")
                if stack_id not in stacks:
                    stacks[stack_id] = []
                stacks[stack_id].append(self.normalize_features(repo_data["repo"]))
        else:  # JSON
            data = json.loads(Path(dataset_path).read_text())
            for stack in data.get("stacks", []):
                stacks[stack["stack_id"]] = [
                    self.normalize_features(repo["features"]) 
                    for repo in stack["good_repos"]
                ]
        return stacks
    
    def find_matching_stacks(self, user_repo: RepoFeature, reference_stacks: Dict[str, List[RepoFeature]]) -> List[str]:
        """Find best matching tech stacks"""
        user_stack = set(user_repo.tech_stack)
        matched_stacks = []
        
        for stack_id, repos in reference_stacks.items():
            # Simple overlap matching
            stack_tags = set()
            for repo in repos[:3]:  # Check top 3 repos per stack
                stack_tags.update(repo.tech_stack)
            
            overlap = len(user_stack.intersection(stack_tags))
            if overlap > 0:
                matched_stacks.append((stack_id, overlap))
        
        # Sort by overlap score
        matched_stacks.sort(key=lambda x: x[1], reverse=True)
        return [stack[0] for stack in matched_stacks[:3]]  # Top 3 stacks
    
    def get_reference_repos(self, matched_stacks: List[str], reference_stacks: Dict[str, List[RepoFeature]]) -> List[RepoFeature]:
        """Get top reference repos for matched stacks"""
        repos = []
        for stack_id in matched_stacks:
            if stack_id in reference_stacks:
                # Take top 3 repos per stack (highest quality first)
                repos.extend(reference_stacks[stack_id][:3])
        return repos[:6]  # Max 6 total reference repos
    
    def build_llm_payload(self, user_repo: RepoFeature, reference_repos: List[RepoFeature]) -> GenerationInput:
        """Build structured input for Gemini"""
        return GenerationInput(
            user_repo=user_repo,
            matched_stacks=user_repo.tech_stack[:2],  # Primary stacks
            reference_repos=reference_repos,
            guidelines={
                "tone": "professional, developer-focused, concise",
                "required_sections": [
                    "# Project Title",
                    "## Description", 
                    "## Features",
                    "## Installation",
                    "## Usage",
                    "## Examples",
                    "## Contributing",
                    "## License"
                ],
                "style_guide": "Use markdown headers, code blocks for commands, bullet points for features"
            }
        )
    
    def generate_readme(self, payload: GenerationInput) -> str:
        """Generate README using Gemini"""
        
        system_prompt = """You are an expert GitHub README generator. 

Your task: Create a high-quality README.md for the user's repository by:
1. Accurately describing their project based on extracted features
2. Following structural patterns from reference repos (don't copy text)
3. Making it professional, concise, and developer-friendly

Output ONLY valid Markdown. No explanations."""

        user_prompt = f"""
User Repository:
{json.dumps(asdict(payload.user_repo), indent=2)}

Reference Repos (use their STRUCTURE as inspiration):
{json.dumps([{
    "name": r.name,
    "tech_stack": r.tech_stack,
    "structure_patterns": [
        f"{len(r.installation_steps)} installation steps",
        f"{len(r.usage_examples)} usage examples", 
        f"{len(r.key_files)} highlighted files"
    ]
} for r in payload.reference_repos], indent=2)}

Guidelines: {json.dumps(payload.guidelines, indent=2)}

Generate the README.md:"""

        response = self.model.generate_content([system_prompt, user_prompt])
        return response.text.strip()

def main():
    # Configuration
    DATASET_PATH = "good_repos_dataset.jsonl"  # Your good repos dataset
    USER_REPO_JSON = sys.argv[1] if len(sys.argv) > 1 else "user_repo_features.json"
    OUTPUT_README = "README.generated.md"
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
    
    if not GEMINI_API_KEY:
        print("Error: Set GEMINI_API_KEY in .env file")
        sys.exit(1)
    
    generator = AutoDocGenerator(GEMINI_API_KEY)
    
    # 1. Load user repo features (your extraction output)
    print("Loading user repository features...")
    with open(USER_REPO_JSON, 'r') as f:
        raw_user_features = json.load(f)
    user_repo = generator.normalize_features(raw_user_features)
    
    # Save normalized user repo
    with open("user_repo_normalized.json", 'w') as f:
        json.dump(asdict(user_repo), f, indent=2)
    
    # 2. Load reference dataset
    print("Loading reference dataset...")
    reference_stacks = generator.load_reference_dataset(DATASET_PATH)
    
    # 3. Find matching stacks and get reference repos
    print("Matching tech stacks...")
    matched_stacks = generator.find_matching_stacks(user_repo, reference_stacks)
    reference_repos = generator.get_reference_repos(matched_stacks, reference_stacks)
    
    print(f"Matched stacks: {matched_stacks}")
    print(f"Using {len(reference_repos)} reference repos")
    
    # 4. Generate README
    print("Generating README with Gemini...")
    payload = generator.build_llm_payload(user_repo, reference_repos)
    readme_content = generator.generate_readme(payload)
    
    # 5. Save output
    with open(OUTPUT_README, 'w') as f:
        f.write(readme_content)
    
    print(f"✅ README generated: {OUTPUT_README}")
    print("\nPreview:")
    print(readme_content[:500] + "..." if len(readme_content) > 500 else readme_content)

if __name__ == "__main__":
    main()
