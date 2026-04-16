"""Gemini LLM Integration for README and Flowchart Generation."""

import os
import json
import re
from google import genai
from google.genai import types
from typing import Tuple, Optional


def get_gemini_api_key() -> str:
    """Get Gemini API key from environment."""
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY environment variable is not set")
    return api_key.strip()


def get_gemini_client() -> genai.Client:
    """Get Gemini API client."""
    api_key = get_gemini_api_key()
    return genai.Client(api_key=api_key)


def clean_markdown_response(text: str) -> str:
    """Clean markdown code blocks from response."""
    # Remove ```markdown or ```md wrapper
    if text.startswith("```markdown"):
        text = text[len("```markdown"):].strip()
    elif text.startswith("```md"):
        text = text[len("```md"):].strip()
    elif text.startswith("```"):
        text = text[3:].strip()
    
    if text.endswith("```"):
        text = text[:-3].strip()
    
    return text


def extract_mermaid_code(text: str) -> list:
    """Extract all mermaid code blocks from response."""
    # Pattern to match mermaid code blocks
    pattern = r'```mermaid\s*([\s\S]*?)```'
    matches = re.findall(pattern, text, re.IGNORECASE)
    
    if matches:
        return [match.strip() for match in matches]
    
    # If no mermaid blocks found, try to extract raw flowchart/graph code
    # Look for flowchart or graph definitions
    flow_pattern = r'((?:flowchart|graph)\s+(?:TB|TD|BT|RL|LR)[\s\S]*?)(?=\n\n|\Z)'
    flow_matches = re.findall(flow_pattern, text, re.IGNORECASE)
    
    if flow_matches:
        return [match.strip() for match in flow_matches]
    
    return []


def generate_readme(features: dict, similar_readmes: list) -> str:
    """
    Generate a comprehensive README using Gemini LLM.
    
    Args:
        features: Extracted repository features
        similar_readmes: List of similar README documents from RAG
    
    Returns:
        Generated README markdown string
    """
    client = get_gemini_client()
    
    # Build context from similar READMEs
    readme_examples = ""
    for i, readme in enumerate(similar_readmes[:3], 1):
        # Use full_content from RAG results, fallback to content
        content = readme.get('full_content', readme.get('content', ''))[:2000]  # Limit each example
        readme_examples += f"\n--- Example {i} (Similarity: {readme.get('similarity_score', 0):.2f}) ---\n{content}\n"
    
    # Build feature summary
    feature_summary = {
        "repo_url": features.get("repo_url", ""),
        "tech_stack": features.get("tech_stack", []),
        "project_observations": features.get("project_observations", {}),
        "package_data": {
            "name": features.get("package_data", {}).get("name", ""),
            "description": features.get("package_data", {}).get("description", ""),
            "scripts": features.get("package_data", {}).get("scripts", {})
        },
        "file_summaries": [
            {"file": s.get("file", ""), "summary": s.get("technical_summary", ""), "role": s.get("file_role", "")}
            for s in features.get("file_summaries", [])[:15]
        ],
        "installation_steps": features.get("installation_steps", []),
        "usage_examples": features.get("usage_examples", []),
        "api_endpoints": features.get("api_endpoints", [])[:10],
        "demo_url": features.get("demo_url", ""),
        "contributors": features.get("contributors", []),
        "test_info": features.get("test_info", {})
    }
    
    prompt = f"""You are an expert technical writer. Generate a comprehensive, professional README.md for a GitHub repository.

## Repository Features:
{json.dumps(feature_summary, indent=2)}

## Similar README Examples for Reference (use these as style/structure inspiration):
{readme_examples}

## Instructions:
1. Create a well-structured README with clear sections
2. Include relevant badges (build status, license, etc.)
3. Write a compelling project description
4. Include clear installation and usage instructions
5. Document the tech stack and features
6. Add contributing guidelines if appropriate
7. Use proper markdown formatting with headers, code blocks, and lists
8. Make it professional and engaging
9. Include any API documentation if endpoints are provided
10. Add screenshots section placeholder if applicable

Generate the complete README.md content:"""

    try:
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
            config=types.GenerateContentConfig(
                max_output_tokens=4000,
                temperature=0.7,
            )
        )
        
        readme_content = response.text
        return clean_markdown_response(readme_content)
        
    except Exception as e:
        print(f"❌ Gemini README generation error: {e}")
        # Return a basic template if generation fails
        return generate_fallback_readme(features)


def sanitize_mermaid_label(label: str) -> str:
    """
    Sanitize a label to be safe for Mermaid syntax.
    Removes or replaces characters that would break parsing.
    """
    # Replace parentheses with dashes (they conflict with shape syntax)
    label = label.replace("(", " - ").replace(")", "")
    # Replace square brackets (they conflict with shape syntax)
    label = label.replace("[", " - ").replace("]", "")
    # Replace curly braces (they conflict with diamond/hexagon syntax)
    label = label.replace("{", " - ").replace("}", "")
    # Replace pipe characters (they conflict with edge labels)
    label = label.replace("|", "/")
    # Replace quotes
    label = label.replace('"', "'")
    # Remove any remaining problematic characters
    label = label.replace("`", "'")
    # Clean up multiple spaces
    label = " ".join(label.split())
    return label


def build_mermaid_from_structure(diagram: dict) -> str:
    """
    Programmatically build Mermaid flowchart code from structured data.
    
    Args:
        diagram: Dict with 'title', 'direction', 'nodes', 'edges', 'subgraphs'
    
    Returns:
        Valid Mermaid flowchart code string
    """
    direction = diagram.get("direction", "TD")
    nodes = diagram.get("nodes", [])
    edges = diagram.get("edges", [])
    subgraphs = diagram.get("subgraphs", [])
    
    lines = [f"flowchart {direction}"]
    
    # Node shape mappings
    shape_map = {
        "rectangle": ("[", "]"),
        "rounded": ("(", ")"),
        "stadium": ("([", "])"),
        "cylinder": ("[(", ")]"),
        "circle": ("((", "))"),
        "diamond": ("{", "}"),
        "hexagon": ("{{", "}}"),
        "parallelogram": ("[/", "/]"),
        "database": ("[(", ")]"),
    }
    
    # Track which nodes are in subgraphs
    nodes_in_subgraphs = set()
    
    # Build subgraphs first
    for subgraph in subgraphs:
        sg_id = subgraph.get("id", "subgraph")
        sg_label = sanitize_mermaid_label(subgraph.get("label", sg_id))
        sg_nodes = subgraph.get("nodes", [])
        
        lines.append(f"    subgraph {sg_id}[{sg_label}]")
        
        for node_id in sg_nodes:
            nodes_in_subgraphs.add(node_id)
            # Find node details
            node = next((n for n in nodes if n.get("id") == node_id), None)
            if node:
                label = sanitize_mermaid_label(node.get("label", node_id))
                shape = node.get("shape", "rectangle")
                left, right = shape_map.get(shape, ("[", "]"))
                lines.append(f"        {node_id}{left}{label}{right}")
        
        lines.append("    end")
    
    # Add standalone nodes (not in subgraphs)
    for node in nodes:
        node_id = node.get("id", "")
        if node_id and node_id not in nodes_in_subgraphs:
            label = sanitize_mermaid_label(node.get("label", node_id))
            shape = node.get("shape", "rectangle")
            left, right = shape_map.get(shape, ("[", "]"))
            lines.append(f"    {node_id}{left}{label}{right}")
    
    # Arrow style mappings
    arrow_map = {
        "solid": "-->",
        "dotted": "-.->",
        "thick": "==>",
        "invisible": "~~~",
    }
    
    # Build edges
    for edge in edges:
        from_node = edge.get("from", "")
        to_node = edge.get("to", "")
        label = sanitize_mermaid_label(edge.get("label", ""))
        style = edge.get("style", "solid")
        
        if from_node and to_node:
            arrow = arrow_map.get(style, "-->")
            if label:
                lines.append(f"    {from_node} {arrow}|{label}| {to_node}")
            else:
                lines.append(f"    {from_node} {arrow} {to_node}")
    
    # Add styling for nodes
    style_colors = {
        "primary": "#4f46e5",
        "secondary": "#7c3aed", 
        "success": "#10b981",
        "warning": "#f59e0b",
        "danger": "#ef4444",
        "info": "#3b82f6",
        "light": "#e1f5fe",
        "dark": "#1f2937",
    }
    
    for node in nodes:
        node_id = node.get("id", "")
        color = node.get("color", "")
        if node_id and color and color in style_colors:
            lines.append(f"    style {node_id} fill:{style_colors[color]},color:#fff")
    
    return "\n".join(lines)


def parse_gemini_diagram_response(text: str) -> list:
    """
    Parse Gemini's JSON response containing diagram structures.
    
    Args:
        text: Raw response text from Gemini
    
    Returns:
        List of diagram structure dictionaries
    """
    print(f"🔍 Parsing Gemini response ({len(text)} chars)...")
    
    # Clean up the text - remove markdown code block markers
    cleaned_text = text.strip()
    
    # Remove ```json or ``` at the start
    if cleaned_text.startswith("```json"):
        cleaned_text = cleaned_text[7:].strip()
    elif cleaned_text.startswith("```"):
        cleaned_text = cleaned_text[3:].strip()
    
    # Remove ``` at the end
    if cleaned_text.endswith("```"):
        cleaned_text = cleaned_text[:-3].strip()
    
    # Try to parse the cleaned text as JSON
    try:
        data = json.loads(cleaned_text)
        if isinstance(data, list):
            print(f"✅ Parsed JSON array with {len(data)} diagrams")
            return data
        elif isinstance(data, dict) and "diagrams" in data:
            print(f"✅ Parsed JSON object with diagrams key")
            return data["diagrams"]
        elif isinstance(data, dict):
            print(f"✅ Parsed single JSON object")
            return [data]
    except json.JSONDecodeError as e:
        print(f"🔸 Cleaned text JSON parse failed: {e}")
    
    # Try to extract JSON from markdown code blocks using multiple patterns
    patterns = [
        r'```json\s*([\s\S]*?)```',
        r'```\s*([\s\S]*?)```',
        r'`{3}json\s*([\s\S]*?)`{3}',
    ]
    
    for pattern in patterns:
        matches = re.findall(pattern, text, re.IGNORECASE)
        if matches:
            print(f"🔸 Found {len(matches)} code blocks with pattern")
            for i, match in enumerate(matches):
                try:
                    data = json.loads(match.strip())
                    if isinstance(data, list):
                        print(f"✅ Parsed JSON array from code block with {len(data)} diagrams")
                        return data
                    elif isinstance(data, dict) and "diagrams" in data:
                        return data["diagrams"]
                    elif isinstance(data, dict):
                        return [data]
                except json.JSONDecodeError:
                    continue
    
    # Try to find the outermost JSON array by finding balanced brackets
    try:
        start_idx = text.find('[')
        if start_idx != -1:
            bracket_count = 0
            end_idx = start_idx
            for i, char in enumerate(text[start_idx:], start_idx):
                if char == '[':
                    bracket_count += 1
                elif char == ']':
                    bracket_count -= 1
                    if bracket_count == 0:
                        end_idx = i + 1
                        break
            
            if end_idx > start_idx:
                json_str = text[start_idx:end_idx]
                data = json.loads(json_str)
                if isinstance(data, list):
                    print(f"✅ Parsed JSON array using bracket matching with {len(data)} diagrams")
                    return data
    except json.JSONDecodeError as e:
        print(f"🔸 Bracket matching parse failed: {e}")
    
    print("❌ Could not parse any diagrams from response")
    print(f"📄 Full response:\n{text}")
    return []


def generate_flowcharts(features: dict) -> list:
    """
    Generate Mermaid flowchart diagrams for the project architecture.
    Uses structured JSON output from Gemini and builds Mermaid code programmatically.
    
    Args:
        features: Extracted repository features
    
    Returns:
        List of mermaid flowchart code strings
    """
    client = get_gemini_client()
    
    # Build context for flowchart generation
    file_structure = features.get("file_tree", "")
    file_summaries = features.get("file_summaries", [])
    tech_stack = features.get("tech_stack", [])
    api_endpoints = features.get("api_endpoints", [])
    
    # Group files by role
    file_roles = {}
    for summary in file_summaries:
        role = summary.get("file_role", "unknown")
        if role not in file_roles:
            file_roles[role] = []
        file_roles[role].append(summary.get("file", ""))
    
    prompt = f"""You are an expert software architect. Analyze this project and describe its architecture as structured JSON data.

## Project Information:
- Tech Stack: {', '.join(tech_stack)}
- File Structure Overview:
{file_structure[:1500]}

## File Organization by Role:
{json.dumps(file_roles, indent=2)}

## API Endpoints (if any):
{json.dumps(api_endpoints[:10], indent=2) if api_endpoints else "No API endpoints detected"}

## Instructions:
Generate 2-3 diagram definitions as a JSON array. Each diagram should describe the components and their connections.

Output a JSON array with this exact structure:
```json
[
  {{
    "title": "Architecture Overview",
    "direction": "TD",
    "nodes": [
      {{"id": "user", "label": "User", "shape": "stadium", "color": "primary"}},
      {{"id": "frontend", "label": "React Frontend", "shape": "rectangle", "color": "info"}},
      {{"id": "api", "label": "API Server", "shape": "rectangle", "color": "success"}},
      {{"id": "db", "label": "Database", "shape": "cylinder", "color": "warning"}}
    ],
    "edges": [
      {{"from": "user", "to": "frontend", "label": "interacts", "style": "solid"}},
      {{"from": "frontend", "to": "api", "label": "HTTP requests", "style": "solid"}},
      {{"from": "api", "to": "db", "label": "queries", "style": "solid"}}
    ],
    "subgraphs": [
      {{"id": "client", "label": "Client Layer", "nodes": ["user", "frontend"]}},
      {{"id": "server", "label": "Server Layer", "nodes": ["api", "db"]}}
    ]
  }}
]
```

Available shapes: rectangle, rounded, stadium, cylinder, circle, diamond, hexagon, database
Available colors: primary, secondary, success, warning, danger, info, light, dark
Available edge styles: solid, dotted, thick
Directions: TD (top-down), LR (left-right), BT (bottom-top), RL (right-left)

Rules:
- Node IDs must be simple alphanumeric strings (no spaces or special chars)
- Labels can be descriptive text
- Keep each diagram to 8-15 nodes maximum
- Create meaningful connections that show real data/control flow
- Use subgraphs to group related components

Generate the JSON array with 2-3 diagrams for this project:"""

    try:
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
            config=types.GenerateContentConfig(
                max_output_tokens=8192,
                temperature=0.3,
            )
        )
        
        print(response)
        # Parse the structured response
        diagrams = parse_gemini_diagram_response(response.text)
        
        if diagrams:
            # Build Mermaid code from each diagram structure
            flowcharts = []
            for diagram in diagrams:
                try:
                    mermaid_code = build_mermaid_from_structure(diagram)
                    if mermaid_code:
                        flowcharts.append(mermaid_code)
                except Exception as e:
                    print(f"⚠️ Error building diagram: {e}")
                    continue
            
            if flowcharts:
                return flowcharts
        
        # Fallback if parsing fails
        print("⚠️ Could not parse Gemini response, using fallback")
        return [generate_fallback_flowchart(features)]
        
    except Exception as e:
        print(f"❌ Gemini flowchart generation error: {e}")
        return [generate_fallback_flowchart(features)]


def generate_fallback_readme(features: dict) -> str:
    """Generate a basic README template when LLM fails."""
    name = features.get("package_data", {}).get("name", "Project")
    description = features.get("package_data", {}).get("description", "A software project")
    tech_stack = features.get("tech_stack", [])
    installation = features.get("installation_steps", [])
    usage = features.get("usage_examples", [])
    
    readme = f"""# {name}

{description}

## 🛠️ Tech Stack

{chr(10).join([f"- {tech}" for tech in tech_stack]) if tech_stack else "- Not specified"}

## 📦 Installation

{chr(10).join([f"{i+1}. {step}" for i, step in enumerate(installation)]) if installation else "```bash\n# Clone the repository\ngit clone <repo-url>\n\n# Install dependencies\nnpm install\n# or\npip install -r requirements.txt\n```"}

## 🚀 Usage

{chr(10).join([f"- {example}" for example in usage]) if usage else "Run the application according to the framework documentation."}

## 📄 License

This project is open source and available under the MIT License.

## 🤝 Contributing

Contributions, issues, and feature requests are welcome!
"""
    return readme


def generate_fallback_flowchart(features: dict) -> str:
    """Generate a basic flowchart when LLM fails."""
    tech_stack = features.get("tech_stack", ["Frontend", "Backend", "Database"])
    
    flowchart = """flowchart TD
    subgraph Client
        A[User] --> B[Browser]
    end
    
    subgraph Frontend
        B --> C[UI Components]
        C --> D[State Management]
    end
    
    subgraph Backend
        D --> E[API Routes]
        E --> F[Controllers]
        F --> G[Services]
    end
    
    subgraph Database
        G --> H[(Database)]
    end
    
    style A fill:#e1f5fe
    style H fill:#fff3e0"""
    
    return flowchart


def generate_complete_documentation(features: dict, similar_readmes: list) -> Tuple[str, list]:
    """
    Generate complete documentation including README and flowcharts.
    
    Args:
        features: Extracted repository features
        similar_readmes: Similar README documents from RAG search
    
    Returns:
        Tuple of (readme_content, list_of_flowcharts)
    """
    print("📝 Generating README with Gemini...")
    readme = generate_readme(features, similar_readmes)
    
    print("📊 Generating flowcharts with Gemini...")
    flowcharts = generate_flowcharts(features)
    
    return readme, flowcharts
