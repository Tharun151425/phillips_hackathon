#!/usr/bin/env python3
import os
import sys
import shutil
import argparse
import json
import stat
import psutil
from pathlib import Path
from git import Repo
import re
import textwrap
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed


# --------- LLM CONFIG ---------
from groq import Groq


LLM_MODEL = "llama-3.3-70b-versatile"
BATCH_SIZE = 10


def get_api_key() -> str:
    return os.environ.get("GROQ_API_KEY", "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").strip()


def clean_json_text(text: str) -> str:
    """Remove markdown code blocks from JSON response."""
    if "```" in text:
        match = re.search(r"```(?:json)?(.*?)```", text, re.DOTALL)
        if match:
            return match.group(1).strip()
    return text.strip()


def llm_chat(prompt: str, max_tokens: int = 512) -> str:
    api_key = get_api_key()
    if not api_key:
        return ""
    try:
        client = Groq(api_key=api_key)
        resp = client.chat.completions.create(
            model=LLM_MODEL,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=max_tokens,
        )
        return resp.choices[0].message.content.strip()
    except Exception as e:
        print(f"LLM Error: {e}")
        return ""


# --------- GIT / CLONE HELPERS ---------
def parse_github_url(repo_url: str) -> str:
    if not repo_url.startswith(("http://", "https://")):
        if "github.com" in repo_url:
            repo_url = "https://" + repo_url.lstrip("/")
        else:
            repo_url = "https://github.com/" + repo_url.lstrip("/")
    repo_url = repo_url.rstrip("/")
    if not repo_url.endswith('.git'):
        repo_url += '.git'
    return repo_url


def get_repo_name(repo_url: str) -> str:
    clean = repo_url.rstrip("/").rstrip('.git').split("/")[-1]
    return clean or "repo"


def remove_readonly(func, path, _):
    try:
        os.chmod(path, stat.S_IWRITE)
        func(path)
    except PermissionError:
        for p in psutil.process_iter(["pid", "open_files"]):
            try:
                for f in (p.info["open_files"] or []):
                    if path in f.path:
                        p.kill()
                        break
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        try:
            func(path)
        except Exception:
            pass


def clone_repo_here(repo_url: str) -> str:
    repo_url = parse_github_url(repo_url)
    name = get_repo_name(repo_url)
    target = os.path.abspath(name)
    print(f"📡 Cloning {repo_url} to {target}")
    
    if os.path.exists(target):
        print(f"🗑️  Cleaning existing: {target}")
        shutil.rmtree(target, onerror=remove_readonly)
    
    Repo.clone_from(repo_url, target, depth=1)
    print(f"✅ Cloned: {target}")
    return target


# --------- ORIGINAL README ---------
def read_readme(root: Path) -> str:
    for fname in ("README.md", "readme.md", "Readme.md"):
        p = root / fname
        if p.exists():
            return p.read_text(encoding="utf-8", errors="ignore")
    return ""


# --------- ✅ NEW: WEB DEV FILE FILTERING ---------
def is_web_dev_project(root: Path) -> bool:
    """Detect if this is a web dev project."""
    pkg = root / "package.json"
    vite = root / "vite.config.js"
    next_config = root / "next.config.js"
    return pkg.exists() or vite.exists() or next_config.exists()


def should_ignore_web_file(path: Path) -> bool:
    """Ignore unnecessary files for web dev projects."""
    fname = path.name.lower()
    parent = path.parent.name.lower()
    
    # Ignore test files (except test setup files)
    if any(x in fname for x in ['.test.', '.spec.', 'test.', '__test']):
        return True
    
    # Ignore build outputs
    if any(x in fname for x in ['build', 'dist', '.next', 'out']):
        return True
    
    # Ignore common web dev noise
    web_noise = {
        'node_modules', 'coverage', '.cache', '.nyc_output', 
        'tsconfig.tsbuildinfo', 'eslintcache', 'prettiercache'
    }
    if fname in web_noise or parent in web_noise:
        return True
    
    # Ignore type definition files (unless main entry)
    if path.suffix == '.d.ts' and 'index' not in fname:
        return True
    
    # Ignore stories (storybook)
    if '.stories.' in fname:
        return True
    
    return False


# --------- FILE TREE (depth<=3) ---------
def extract_file_tree(root: Path, ignore=None, max_depth: int = 3) -> str:
    if ignore is None:
        ignore = {".git", "node_modules", "__pycache__"}
    root_str = str(root)
    out = []
    for dp, _, fns in os.walk(root_str):
        rel = os.path.relpath(dp, root_str)
        depth = 0 if rel == "." else rel.count(os.sep) + 1
        if depth > max_depth:
            continue
        parts = [] if rel == "." else rel.split(os.sep)
        if any(p in ignore for p in parts):
            continue
        for f in fns:
            out.append(os.path.relpath(os.path.join(dp, f), root_str))
    return "\n".join(sorted(out))


# --------- ✅ UPDATED: SMART FILE FILTERING ---------
CODE_EXT = (".js", ".jsx", ".ts", ".tsx", ".py", ".java", ".go", ".rs", ".c", ".cpp")
KEY_PATTERNS = {"package.json", "README.md", ".env", ".env.example", "LICENSE", "vite.config.js", "next.config.js"}


def find_important_files(root: Path) -> list[Path]:
    is_web = is_web_dev_project(root)
    print(f"🎯 Detected {'Web Dev' if is_web else 'Other'} project")
    
    files = []
    for dp, _, fns in os.walk(root):
        dp_path = Path(dp)
        if any(part in {".git", "node_modules", "__pycache__"} for part in dp_path.parts):
            continue
        for fn in fns:
            p = dp_path / fn
            # Skip images and binaries
            if p.suffix.lower() in ('.png', '.jpg', '.jpeg', '.gif', '.svg', '.webp', '.ico'):
                continue
            # Apply web dev filtering
            if is_web and should_ignore_web_file(p):
                continue
            # Keep key files and code
            if fn in KEY_PATTERNS or p.suffix in CODE_EXT:
                files.append(p)
    return sorted(files)[:50]


def simple_file_info(path: Path, max_bytes: int = 4000) -> dict:
    info = {"path": str(path.relative_to(Path.cwd()))}
    try:
        text = path.read_text(encoding="utf-8", errors="ignore")[:max_bytes]
    except Exception as e:
        info["error"] = str(e)
        info["excerpt"] = ""
        return info
    info["excerpt"] = text
    info["ext"] = path.suffix.lower()
    info["size"] = len(text)
    return info


# --------- BATCHED FILE SUMMARIES ---------
def llm_file_summaries(important_files: list[Path]) -> list[dict]:
    api_key = get_api_key()
    if not api_key:
        return [
            {
                "file": str(p),
                "technical_summary": f"Heuristic: {p.name} ({p.suffix}) source file",
                "file_role": "unknown",
            }
            for p in important_files
        ]

    def process_batch(batch_files, batch_id):
        print(f"📄 Processing batch {batch_id} ({len(batch_files)} files)...")
        infos = [simple_file_info(p) for p in batch_files]
        chunks = []
        for idx, info in enumerate(infos):
            excerpt = info.get("excerpt", "")[:800]
            chunks.append(
                f"FILE {idx}:\n"
                f"Path: {info['path']}\n"
                f"Excerpt:\n{excerpt}\n"
                f"--- END FILE {idx} ---"
            )
        joined = "\n\n".join(chunks)

        prompt = textwrap.dedent(f"""
        Analyze these source files. For EACH file, return a JSON object with:
        - "file": "exact path"
        - "technical_summary": "3 line high level technical description of the project"
        - "file_role": "one of: component|service|config|model|util|router|controller|page|test|doc|asset"

        Return ONLY a JSON array. No other text.

        Files:
        {joined}
        """)

        raw = llm_chat(prompt, max_tokens=2000)
        try:
            data = json.loads(clean_json_text(raw))
            if isinstance(data, list):
                print(f"✅ Batch {batch_id} OK")
                return data
        except Exception as e:
            print(f"⚠️  Batch {batch_id} parse failed: {e}")

        # Fallback for failed batch
        fallback = []
        for info in infos:
            fallback.append({
                "file": info["path"],
                "technical_summary": f"Analysis failed for {Path(info['path']).name}",
                "file_role": "unknown",
            })
        return fallback

    all_summaries = []
    batches = [important_files[i : i + BATCH_SIZE] for i in range(0, len(important_files), BATCH_SIZE)]
    
    print(f"🚀 Processing {len(batches)} batches in parallel...")
    
    with ThreadPoolExecutor(max_workers=5) as executor:
        futures = {executor.submit(process_batch, batch, i+1): i for i, batch in enumerate(batches)}
        for future in as_completed(futures):
            all_summaries.extend(future.result())

    return all_summaries


# --------- ✅ NEW: FILE_SUMMARY → INSTALL INSTRUCTIONS ---------
def generate_install_from_summaries(file_summaries: list[dict], pkg_data: dict) -> tuple[list[str], list[str]]:
    """Generate polished installation steps and usage from file summaries + package.json."""
    api_key = get_api_key()
    if not api_key:
        return ["Clone repo", "npm install", "npm run dev"], ["Visit localhost:3000"]
    
    # Build context from top summaries + package data
    top_summaries = "\n".join([
        f"{s['file']}: {s['technical_summary']}" 
        for s in file_summaries[:15]  # Top 15 summaries
    ])
    
    ctx = {
        "project_type": "web" if pkg_data.get("scripts") else "unknown",
        "scripts": pkg_data.get("scripts", {}),
        "key_files": top_summaries,
    }
    
    prompt = textwrap.dedent(f"""
    You are a senior developer writing setup instructions for this web project.

    Context:
    {json.dumps(ctx, indent=2)}

    Generate:
    1. Clear numbered INSTALLATION steps (5-8 steps max)
    2. 3-5 practical USAGE examples

    Return ONLY valid JSON:
    {{
        "installation_steps": ["1. Clone the repo", "2. Install dependencies", ...],
        "usage_examples": ["Visit localhost:3000", "Create account at /signup", ...]
    }}
    """)
    
    raw = llm_chat(prompt, max_tokens=800)
    try:
        data = json.loads(clean_json_text(raw))
        return (
            data.get("installation_steps", []),
            data.get("usage_examples", [])
        )
    except Exception:
        return ["Clone repo", "npm install", "npm run dev"], ["Visit localhost:3000"]


# --------- PROJECT OBSERVATIONS ---------
def get_project_observations(root: Path) -> dict:
    file_types = Counter()
    total = 0
    for dp, _, fns in os.walk(root):
        dp_path = Path(dp)
        if any(part in {".git", "node_modules", "__pycache__"} for part in dp_path.parts):
            continue
        for fn in fns:
            ext = Path(fn).suffix.lower()
            file_types[ext] += 1
            total += 1
    main_lang = "Other"
    if file_types[".js"] + file_types[".jsx"] > 0:
        main_lang = "JavaScript"
    if file_types[".ts"] + file_types[".tsx"] > 0:
        main_lang = "TypeScript"
    if file_types[".py"] > 0:
        main_lang = "Python"
    return {
        "total_files": total,
        "file_types": dict(file_types),
        "main_language": main_lang,
        "has_readme": (root / "README.md").exists(),
        "has_package_json": (root / "package.json").exists(),
    }


# --------- TECH STACK ---------
def parse_package_json(root: Path) -> dict:
    pkg = root / "package.json"
    if not pkg.exists():
        return {}
    try:
        data = json.loads(pkg.read_text(encoding="utf-8", errors="ignore"))
    except Exception:
        return {}
    return {
        "name": data.get("name"),
        "description": data.get("description"),
        "license": data.get("license"),
        "dependencies": list((data.get("dependencies") or {}).keys()),
        "devDependencies": list((data.get("devDependencies") or {}).keys()),
        "scripts": data.get("scripts", {}),
    }


def parse_python_deps(root: Path) -> list[str]:
    deps = set()
    # Check requirements.txt
    req_file = root / "requirements.txt"
    if req_file.exists():
        content = req_file.read_text(errors="ignore")
        # Match start of lines, ignoring comments/flags
        found = re.findall(r'^([a-zA-Z0-9\-_]+)', content, re.MULTILINE)
        deps.update(found)
    
    # Check pyproject.toml (basic parsing)
    toml_file = root / "pyproject.toml"
    if toml_file.exists():
        content = toml_file.read_text(errors="ignore")
        # Simple heuristic for dependencies
        deps.update(re.findall(r'([a-zA-Z0-9\-_]+)\s*=', content))
        
    return list(deps)


def detect_tech_stack(root: Path) -> list[str]:
    tech = set()
    pkg = parse_package_json(root)
    deps = set(pkg.get("dependencies", [])) | set(pkg.get("devDependencies", []))
    
    # Add Python deps
    py_deps = parse_python_deps(root)
    deps.update(py_deps)

    mapping = {
        "react": "React", "next": "Next.js", "express": "Express", "mongoose": "Mongoose",
        "axios": "Axios", "vite": "Vite", "jest": "Jest", "vitest": "Vitest",
        "tailwindcss": "Tailwind CSS", "typescript": "TypeScript", "firebase": "Firebase",
        "flask": "Flask", "django": "Django", "fastapi": "FastAPI", "pandas": "Pandas",
        "numpy": "NumPy", "scikit-learn": "Scikit-learn", "torch": "PyTorch", "tensorflow": "TensorFlow",
    }
    for d in deps:
        lower = d.lower()
        for key, label in mapping.items():
            if key in lower:
                tech.add(label)
    obs = get_project_observations(root)
    tech.add(obs["main_language"])
    return sorted(tech)


# --------- API ENDPOINTS ---------
def extract_api_endpoints(root: Path) -> list[str]:
    endpoints = set()
    readme = read_readme(root)
    for line in readme.splitlines():
        if re.search(r"\b(GET|POST|PUT|DELETE|PATCH)\b", line) and "/" in line:
            endpoints.add(line.strip())
    return sorted(endpoints)


# --------- ✅ UPDATED: DEMO URL LOGIC ---------
def extract_demo_url(root: Path, repo_url: str) -> str:
    readme = read_readme(root)
    urls = re.findall(r"https?://[^\s\)\]]+", readme)
    
    # Priority: deployed URLs
    priority_domains = ("vercel.app", "netlify.app", "render.com", "firebaseapp.com")
    for u in urls:
        if any(domain in u for domain in priority_domains):
            return u
    
    # Fallback: first URL or repo URL as placeholder
    if urls:
        return urls[0]
    return f"{repo_url} (deploy and update this URL)"


# --------- SCREENSHOTS ---------
def find_screenshots(root: Path) -> list[str]:
    out = []
    for dp, _, fns in os.walk(root):
        dp_path = Path(dp)
        for fn in fns:
            p = dp_path / fn
            if p.suffix.lower() in (".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp"):
                if "screenshot" in fn.lower() or "assets" in str(dp_path).lower():
                    out.append(str(p.relative_to(root)))
    return sorted(out)


# --------- CONTRIBUTORS ---------
def get_contributors(root: Path, max_authors: int = 10) -> list[str]:
    try:
        repo = Repo(str(root))
        counts = Counter()
        for c in repo.iter_commits("--all"):
            if c.author and c.author.name:
                counts[c.author.name] += 1
        return [name for name, _ in counts.most_common(max_authors)]
    except Exception:
        return []


# --------- TEST INFO ---------
def detect_test_info(root: Path) -> dict:
    info = {"frameworks": [], "has_tests": False, "test_scripts": []}
    pkg = parse_package_json(root)
    scripts = pkg.get("scripts", {})
    frameworks = set()
    for name in list(pkg.get("devDependencies", [])) + list(pkg.get("dependencies", [])):
        lower = name.lower()
        if any(x in lower for x in ("jest", "vitest", "mocha")):
            frameworks.add("Jest/Vitest")
    info["frameworks"] = sorted(frameworks)
    for key, cmd in scripts.items():
        if "test" in key.lower():
            info["has_tests"] = True
            info["test_scripts"].append(f"{key}: {cmd}")
    return info


# --------- MAIN ---------
def main():
    parser = argparse.ArgumentParser(description="AutoDoc repo feature extractor")
    parser.add_argument("repo_url", help="GitHub repo URL or slug")
    parser.add_argument("--output", "-o", default="repo_features.json")
    parser.add_argument("--keep-repo", action="store_true", help="Don't delete cloned repo")
    args = parser.parse_args()

    clone_dir = None
    try:
        clone_dir = Path(clone_repo_here(args.repo_url))
        
        print("🔍 Extracting features...")
        original_readme = read_readme(clone_dir)
        file_tree = extract_file_tree(clone_dir)
        important_files = find_important_files(clone_dir)
        print(f"📁 Found {len(important_files)} important files")
        
        file_summaries = llm_file_summaries(important_files)
        project_observations = get_project_observations(clone_dir)
        pkg_data = parse_package_json(clone_dir)
        tech_stack = detect_tech_stack(clone_dir)
        api_endpoints = extract_api_endpoints(clone_dir)
        screenshots = find_screenshots(clone_dir)
        contributors = get_contributors(clone_dir)
        
        # ✅ NEW: Generate install/usage from file summaries
        installation_steps, usage_examples = generate_install_from_summaries(file_summaries, pkg_data)
        
        # ✅ UPDATED: Better demo URL
        demo_url = extract_demo_url(clone_dir, args.repo_url)
        test_info = detect_test_info(clone_dir)

        result = {
            "original_readme": original_readme,
            "file_tree": file_tree,
            "file_summaries": file_summaries,
            "project_observations": project_observations,
            "tech_stack": tech_stack,
            "usage_examples": usage_examples,
            "installation_steps": installation_steps,
            "api_endpoints": api_endpoints,
            "screenshots": screenshots,
            "contributors": contributors,
            "demo_url": demo_url,
            "test_info": test_info,
        }

        with open(args.output, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2)
        print(f"✅ Wrote {args.output}")

    finally:
        if clone_dir and clone_dir.exists() and not args.keep_repo:
            try:
                shutil.rmtree(clone_dir, onerror=remove_readonly)
                print(f"🗑️  Deleted: {clone_dir}")
            except Exception as e:
                print(f"⚠️  Delete failed: {e}")


def extract_repo_features(repo_url: str, output_path: str = None, keep_repo: bool = False):
    """
    Extract repository features and return them as a dictionary.
    This is a wrapper function for Flask backend integration.
    
    Args:
        repo_url: GitHub repository URL
        output_path: Optional path to save the JSON output
        keep_repo: Whether to keep the cloned repository
    
    Returns:
        dict: Extracted features
    """
    clone_dir = None
    try:
        clone_dir = Path(clone_repo_here(repo_url))
        
        print("🔍 Extracting features...")
        original_readme = read_readme(clone_dir)
        file_tree = extract_file_tree(clone_dir)
        important_files = find_important_files(clone_dir)
        print(f"📁 Found {len(important_files)} important files")
        
        file_summaries = llm_file_summaries(important_files)
        project_observations = get_project_observations(clone_dir)
        pkg_data = parse_package_json(clone_dir)
        tech_stack = detect_tech_stack(clone_dir)
        api_endpoints = extract_api_endpoints(clone_dir)
        screenshots = find_screenshots(clone_dir)
        contributors = get_contributors(clone_dir)
        
        # Generate install/usage from file summaries
        installation_steps, usage_examples = generate_install_from_summaries(file_summaries, pkg_data)
        
        # Get demo URL
        demo_url = extract_demo_url(clone_dir, repo_url)
        test_info = detect_test_info(clone_dir)

        result = {
            "repo_url": repo_url,
            "original_readme": original_readme,
            "file_tree": file_tree,
            "file_summaries": file_summaries,
            "project_observations": project_observations,
            "package_data": pkg_data,
            "tech_stack": tech_stack,
            "installation_steps": installation_steps,
            "usage_examples": usage_examples,
            "api_endpoints": api_endpoints,
            "demo_url": demo_url,
            "screenshots": screenshots,
            "contributors": contributors,
            "test_info": test_info,
        }

        # Save to JSON if output_path is provided
        if output_path:
            output_file = Path(output_path)
            output_file.parent.mkdir(parents=True, exist_ok=True)
            with open(output_file, "w", encoding="utf-8") as f:
                json.dump(result, f, indent=2, ensure_ascii=False)
            print(f"✅ Saved features to: {output_file}")

        return result

    finally:
        if clone_dir and clone_dir.exists() and not keep_repo:
            try:
                shutil.rmtree(clone_dir, onerror=remove_readonly)
                print(f"🗑️  Deleted: {clone_dir}")
            except Exception as e:
                print(f"⚠️  Delete failed: {e}")


if __name__ == "__main__":
    main()
