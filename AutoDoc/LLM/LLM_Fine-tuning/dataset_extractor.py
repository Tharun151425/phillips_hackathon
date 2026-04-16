
import os
import sys
import json
import shutil
import stat
from pathlib import Path
from datetime import datetime
from git import Repo
from groq import Groq
import psutil
from dotenv import load_dotenv
load_dotenv()

# ==================== CONFIG ====================
DATASET_FILE = "training_dataset.jsonl"
GROQ_MODEL = "llama-3.3-70b-versatile"

# ==================== GIT UTILITIES ====================
def remove_readonly(func, path, _):
    """Handle readonly files on Windows"""
    try:
        os.chmod(path, stat.S_IWRITE)
        func(path)
    except:
        pass


def parse_github_url(repo_url: str) -> str:
    """Fix GitHub URL format"""
    # Remove /tree/branch or /blob/branch paths
    repo_url = repo_url.split('/tree/')[0].split('/blob/')[0]
    
    if not repo_url.startswith(("http://", "https://")):
        repo_url = "https://github.com/" + repo_url.lstrip("/")
    if not repo_url.endswith('.git'):
        repo_url += '.git'
    return repo_url


def get_repo_name(repo_url: str) -> str:
    """Extract repo name from URL"""
    return repo_url.rstrip("/").rstrip('.git').split("/")[-1]


def clone_repo(repo_url: str) -> Path:
    """Clone GitHub repo to temp folder"""
    repo_url = parse_github_url(repo_url)
    name = get_repo_name(repo_url)
    target = Path(f"temp_{name}")
    
    #print(f"📡 Cloning {repo_url}...")
    
    if target.exists():
        shutil.rmtree(target, onerror=remove_readonly)
    
    Repo.clone_from(repo_url, str(target), depth=1)
    #print(f"✅ Cloned to {target}")
    return target


def read_readme(repo_path: Path) -> tuple[str, str]:
    """Extract README.md content and return content + filename"""
    for fname in ("README.md", "readme.md", "Readme.md"):
        readme_path = repo_path / fname
        if readme_path.exists():
            content = readme_path.read_text(encoding="utf-8", errors="ignore")
            #print(f"📄 Found {fname} ({len(content)} characters)")
            return content, fname
    raise FileNotFoundError("❌ No README.md found in repository")


def clean_readme_for_training(readme_content: str) -> str:
    """
    Clean README for LLM training by removing/replacing non-text elements
    This makes training more efficient and focused on text structure
    """
    import re
    
    content = readme_content
    
    # 1. Replace escaped HTML image tags (from JSON) - MOST IMPORTANT FOR YOUR CASE
    # Matches: <img src=\"...\" alt=\"...\" width=\"...\" >
    content = re.sub(r'<img[^>]*?src=\\"[^"]*\\"[^>]*?>', '[IMAGE]', content, flags=re.IGNORECASE)
    content = re.sub(r'<img[^>]*?src=\\\'[^\']*\\\'[^>]*?>', '[IMAGE]', content, flags=re.IGNORECASE)
    
    # 2. Replace normal HTML image tags
    # Matches: <img src="..." alt="..." width="..." >
    content = re.sub(r'<img\s+[^>]*?src=["\'][^"\']*["\'][^>]*?>', '[IMAGE]', content, flags=re.IGNORECASE)
    content = re.sub(r'<img\s+[^>]*?>', '[IMAGE]', content, flags=re.IGNORECASE)
    
    # 3. Replace Markdown images: ![alt](url)
    content = re.sub(r'!\[[^\]]*\]\([^\)]+\)', '[IMAGE]', content)
    
    # 4. Replace badge URLs (shields.io) specifically
    content = re.sub(r'\[!\[[^\]]*\]\(https?://img\.shields\.io[^\)]*\)\]\([^\)]*\)', '[BADGE]', content)
    content = re.sub(r'!\[[^\]]*\]\(https?://img\.shields\.io[^\)]*\)', '[BADGE]', content)
    content = re.sub(r'!\[[^\]]*\]\(https?://[^\)]*?(shields\.io|badge|badgen)[^\)]*\)', '[BADGE]', content)
    
    # 5. Replace GIF/video markdown embeds
    content = re.sub(r'!\[[^\]]*\]\([^\)]*\.(gif|mp4|webm|mov)\)', '[GIF]', content, flags=re.IGNORECASE)
    
    # 6. Replace HTML video/iframe tags
    content = re.sub(r'<(video|iframe)\s+[^>]*>.*?</\1>', '[VIDEO]', content, flags=re.IGNORECASE | re.DOTALL)
    content = re.sub(r'<(video|iframe)\s+[^>]*/?>', '[VIDEO]', content, flags=re.IGNORECASE)
    
    # 7. Replace SVG inline
    content = re.sub(r'<svg[^>]*>.*?</svg>', '[SVG]', content, flags=re.IGNORECASE | re.DOTALL)
    
    # 8. Replace picture tags
    content = re.sub(r'<picture[^>]*>.*?</picture>', '[IMAGE]', content, flags=re.IGNORECASE | re.DOTALL)
    
    # 9. Remove base64 images
    content = re.sub(r'!\[[^\]]*\]\(data:image/[^)]+\)', '[IMAGE]', content)
    content = re.sub(r'<img[^>]*src=["\']data:image/[^"\']+["\'][^>]*>', '[IMAGE]', content, flags=re.IGNORECASE)
    
    # 10. Remove HTML comments
    content = re.sub(r'<!--.*?-->', '', content, flags=re.DOTALL)
    
    # 11. Clean up multiple consecutive placeholders
    content = re.sub(r'(\[IMAGE\]\s*){2,}', '[IMAGE]\n', content)
    content = re.sub(r'(\[BADGE\]\s*){2,}', '[BADGE] ', content)
    content = re.sub(r'(\[GIF\]\s*){2,}', '[GIF]\n', content)
    content = re.sub(r'(\[VIDEO\]\s*){2,}', '[VIDEO]\n', content)
    
    # 12. Clean up excessive newlines
    content = re.sub(r'\n{4,}', '\n\n', content)
    
    # 13. Normalize whitespace
    lines = [line.rstrip() for line in content.split('\n')]
    content = '\n'.join(lines)
    
    return content.strip()


def save_readme_copy(readme_content: str, repo_name: str) -> str:
    """Save README to readmes folder with numbered naming"""
    readmes_dir = Path("readmes")
    readmes_dir.mkdir(exist_ok=True)
    
    # Count existing files to get next number
    existing = list(readmes_dir.glob("readme_*_*.md"))
    next_num = len(existing) + 1
    
    # Create filename: readme_1_labelme.md
    filename = f"readme_{next_num}_{repo_name}.md"
    filepath = readmes_dir / filename
    
    # Save original README (not cleaned)
    filepath.write_text(readme_content, encoding="utf-8")
    #print(f"💾 Saved original to: {filepath}")
    
    return str(filepath)


# ==================== GROQ REVERSE ENGINEERING ====================
def analyze_readme_with_groq(readme_content: str, repo_url: str) -> str:
    """
    Send README to Groq and get detailed input prompt
    Returns a 4-5 line detailed description
    """
    api_key = os.environ.get("GROQ_API_KEY", "").strip()
    if not api_key:
        raise ValueError("❌ GROQ_API_KEY not found! Set it: export GROQ_API_KEY='your_key'")
    
    # Create the prompt for Groq
    prompt = f"""You are analyzing a README.md file to create training data for an LLM.

Your task: Look at this README and generate a DETAILED INPUT PROMPT (4-5 lines) that describes what a developer would need to tell an LLM to generate this exact README.

The input prompt should include:
1. Project type and main purpose
2. Key technologies and frameworks used
3. Main features (3-5 specific features)
4. What sections to include (installation, usage, API docs, etc.)
5. Any special requirements or unique aspects

README TO ANALYZE:
{readme_content[:3000]}

Repository: {repo_url}

Return ONLY a JSON object with this format:
{{
    "input_prompt": "A detailed 4-5 line description that would generate this README..."
}}

Example good input_prompt:
"Create a comprehensive README for a full-stack e-commerce web application built with React and Next.js 14 for the frontend, with Node.js and Express backend. The application features user authentication with JWT, Stripe payment integration, real-time inventory management, and admin dashboard with analytics. Include detailed installation instructions for both frontend and backend, environment variable setup, database schema with PostgreSQL, API endpoint documentation with request/response examples, and Docker deployment guide. The README should also cover testing setup with Jest and Cypress, contribution guidelines, and troubleshooting common issues."

Make it SPECIFIC and DETAILED (4-5 lines minimum)!
"""
    
    #print("🤖 Analyzing README with Groq...")
    
    try:
        client = Groq(api_key=api_key)
        response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=1000,
            temperature=0.3
        )
        
        result = response.choices[0].message.content.strip()
        
        # Try to parse JSON
        try:
            # Remove markdown code blocks if present
            if "```json" in result:
                result = result.split("```json")[1].split("```")[0].strip()
            elif "```" in result:
                result = result.split("```")[1].split("```")[0].strip()
            
            data = json.loads(result)
            input_prompt = data.get("input_prompt", "")
            
            if not input_prompt:
                raise ValueError("No input_prompt in response")
            
            #print(f"✅ Generated input prompt ({len(input_prompt)} chars)")
            return input_prompt
            
        except json.JSONDecodeError:
            #print("⚠️ Failed to parse JSON, using raw response")
            return result
            
    except Exception as e:
        #print(f"❌ Groq API Error: {e}")
        raise


# ==================== DATASET MANAGEMENT ====================
def create_training_example(input_prompt: str, readme_content: str, repo_url: str) -> dict:
    """
    Create a training example in the format:
    {
        "input": "detailed 4-5 line prompt...",
        "output": "full README.md content..."
    }
    
    This is the SIMPLE format - just input and output!
    """
    print(readme_content)
    return {
        # "input": input_prompt,
        "output": readme_content
        # "metadata": {
        #     "repo_url": repo_url,
        #     "timestamp": datetime.now().isoformat(),
        #     "readme_length": len(readme_content),
        #     "input_length": len(input_prompt)
        # }
    }


def append_to_dataset(example: dict, dataset_path: str = DATASET_FILE):
    """Append to JSONL dataset"""
    with open(dataset_path, "a", encoding="utf-8") as f:
        f.write(json.dumps(example, ensure_ascii=False) + "\n")
    ##print(f"✅ Added to dataset: {dataset_path}")


def show_dataset_stats(dataset_path: str = DATASET_FILE):
    """Show current dataset statistics"""
    if not Path(dataset_path).exists():
        #print(f"📊 Dataset is empty (file doesn't exist yet)")
        return
    
    count = 0
    total_input_chars = 0
    total_output_chars = 0
    
    with open(dataset_path, "r", encoding="utf-8") as f:
        for line in f:
            entry = json.loads(line)
            count += 1
            total_input_chars += len(entry.get("input", ""))
            total_output_chars += len(entry.get("output", ""))
    
    #print("\n" + "="*60)
    #print("📊 DATASET STATISTICS")
    #print("="*60)
    #print(f"Total examples: {count}")
    #print(f"Avg input length: {total_input_chars // count if count else 0} chars")
    #print(f"Avg output length: {total_output_chars // count if count else 0} chars")
    #print(f"Total tokens (estimate): {(total_input_chars + total_output_chars) // 4:,}")
    #print("="*60)


# ==================== MAIN ====================
def main():
    #print("\n" + "="*60)
    #print("🤖 AutoDoc Dataset Generator")
    #print("="*60)
    
    # Check for API key
    if not os.environ.get("GROQ_API_KEY"):
        #print("\n❌ ERROR: GROQ_API_KEY not set!")
        #print("Set it with: export GROQ_API_KEY='your_key_here'")
        #print("Get a key at: https://console.groq.com/keys")
        sys.exit(1)
    
    # Get GitHub link
    if len(sys.argv) < 2:
        #print("\nUsage: python generate_dataset.py <github_repo_url>")
        #print("\nExample:")
        #print("  python generate_dataset.py https://github.com/facebook/react")
        #print("  python generate_dataset.py https://github.com/vercel/next.js")
        #print("\nTo see stats: python generate_dataset.py --stats")
        sys.exit(1)
    
    # Show stats if requested
    if sys.argv[1] == "--stats":
        show_dataset_stats()
        sys.exit(0)
    
    repo_url = sys.argv[1]
    clone_dir = None
    
    try:
        # Step 1: Clone repo
        clone_dir = clone_repo(repo_url)
        repo_name = get_repo_name(repo_url)
        
        # Step 2: Extract README
        readme_content, readme_filename = read_readme(clone_dir)
        
        # Step 3: Save original README copy to readmes folder
        saved_path = save_readme_copy(readme_content, repo_name)
        
        # Step 4: Clean README for training (remove images, etc.)
        cleaned_readme = clean_readme_for_training(readme_content)
        #print(f"🧹 Cleaned README: {len(readme_content)} → {len(cleaned_readme)} chars")
        
        # Step 5: Delete cloned repo immediately
        #print(f"🗑️ Deleting cloned repo: {clone_dir}")
        shutil.rmtree(clone_dir, onerror=remove_readonly)
        clone_dir = None  # Mark as deleted
        
        # Step 6: Analyze with Groq to get detailed input prompt (use cleaned version)
        input_prompt = analyze_readme_with_groq(cleaned_readme, repo_url)
        
        # Step 4: Create training example (use cleaned README for output)
        example = create_training_example(input_prompt, cleaned_readme, repo_url)
        
        # Step 5: Save to dataset
        append_to_dataset(example)
        
        # Step 6: Show what was created
        #print("\n" + "="*60)
        #print("✅ SUCCESS! Training example created")
        #print("="*60)
        #print(f"\n📁 Original README saved to: {saved_path}")
        #print(f"🧹 Cleaned for training: {len(readme_content)} → {len(cleaned_readme)} chars")
        #print("\n📝 INPUT PROMPT (what to tell LLM):")
        #print("-"*60)
        #print(input_prompt)
        #print("-"*60)
        #print(f"\n📄 OUTPUT: Cleaned README.md ({len(cleaned_readme)} chars)")
        #print(f"💾 Dataset entry saved to: {DATASET_FILE}")
        
        # Show stats
        show_dataset_stats()
        
        #print("\n💡 Next steps:")
        #print("1. Run this script on 20-50 more repos")
        #print("2. Use the dataset to fine-tune your model")
        #print(f"3. Dataset format: Each line has 'input' and 'output' fields")
        
    except Exception as e:
        #print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    
    finally:
        # Cleanup
        if clone_dir and clone_dir.exists():
            try:
                shutil.rmtree(clone_dir, onerror=remove_readonly)
                #print(f"\n🗑️ Cleaned up temp folder")
            except:
                pass


if __name__ == "__main__":
    main()