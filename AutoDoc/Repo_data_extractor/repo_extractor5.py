import os
import sys
import tempfile
import shutil
import argparse
import json
import stat
import psutil
from git import Repo
import time
import re

# --- Git Clone Utilities ---
def clone_repository(repo_url: str, clone_to: str):
    if os.path.exists(clone_to):
        shutil.rmtree(clone_to, onerror=remove_readonly)
    Repo.clone_from(repo_url, clone_to)
    print(f"Cloned to {clone_to}")

def remove_readonly(func, path, _):
    try:
        os.chmod(path, stat.S_IWRITE)
        func(path)
    except PermissionError:
        kill_process_using_path(path)
        try: func(path)
        except Exception as e: print(f"Still failed: {e}")

def kill_process_using_path(path):
    for p in psutil.process_iter(['pid', 'open_files']):
        try:
            for f in (p.info['open_files'] or []):
                if path in f.path:
                    print(f"Killing PID {p.pid} using {path}")
                    p.kill()
                    break
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

# --- Flatten File Tree ---
def extract_file_tree(root, ignore={'.git','node_modules','__pycache__'}, max_depth=6):
    out = []
    for dp, _, fns in os.walk(root):
        if dp[len(root):].count(os.sep) >= max_depth: continue
        if any(p in ignore for p in os.path.relpath(dp, root).split(os.sep)): continue
        for f in fns:
            out.append(os.path.relpath(os.path.join(dp, f), root))
    return "\n".join(sorted(out))

# --- Key File Identification ---
KEY_PATTERNS = ['package.json', 'README.md', '.env', '.env.example', 'LICENSE']
CODE_DIRS = ['src', 'app', 'lib']
EXTENSIONS = ('.js', '.jsx', '.ts', '.tsx', '.py', '.java')
IMAGE_EXTENSIONS = ('.png', '.jpg', '.jpeg', '.gif', '.svg', '.bmp', '.webp')

def find_key_files(root_dir: str) -> list:
    """Identify files matching KEY_PATTERNS or under code directories, skipping image files."""
    key_files = []
    for dp, dns, fns in os.walk(root_dir):
        dns[:] = [d for d in dns if d not in {'node_modules', '.git', '__pycache__'}]
        for fn in fns:
            rel = os.path.relpath(os.path.join(dp, fn), root_dir)
            if fn.lower().endswith(IMAGE_EXTENSIONS):
                continue  # skip image files
            if fn in KEY_PATTERNS or rel.split(os.sep)[0] in CODE_DIRS or fn.endswith(EXTENSIONS):
                key_files.append(os.path.join(dp, fn))
    return key_files

# --- Summarization Helpers ---
def summarize_file(path: str, max_lines: int = 30) -> str:
    """Read up to max_lines from file and return a headered summary."""
    try:
        lines = []
        with open(path, 'r', encoding='utf-8', errors='ignore') as f:
            for _ in range(max_lines):
                line = f.readline()
                if not line:
                    break
                lines.append(line.rstrip())
    except Exception as e:
        return f"== Summary of {os.path.basename(path)} ==\n<Error: {e}>\n"
    header = f"== Summary of {os.path.basename(path)} ==\n"
    return header + '\n'.join(lines) + '\n'

# --- Metadata Extraction ---
def parse_package_json(root_dir: str) -> dict:
    """Extract description, homepage, license, scripts, dependencies, contributors."""
    pkg_path = os.path.join(root_dir, 'package.json')
    if not os.path.isfile(pkg_path):
        return {}
    data = json.load(open(pkg_path, 'r', encoding='utf-8'))
    return {
        'name': data.get('name'),
        'description': data.get('description'),
        'homepage': data.get('homepage'),
        'license': data.get('license'),
        'scripts': data.get('scripts', {}),
        'dependencies': list(data.get('dependencies', {}).keys()),
        'devDependencies': list(data.get('devDependencies', {}).keys()),
        'contributors': data.get('contributors') or []
    }

def extract_contributors_from_git(root_dir: str, max_authors: int = 5) -> list:
    """Use git log to get top commit authors."""
    try:
        repo = Repo(root_dir)
        authors = {}
        for commit in repo.iter_commits('--all'):
            a = commit.author.name
            authors[a] = authors.get(a, 0) + 1
        sorted_auth = sorted(authors.items(), key=lambda x: x[1], reverse=True)
        return [name for name, _ in sorted_auth[:max_authors]]
    except Exception:
        return []

# --- README Analysis ---
def read_readme(root_dir: str) -> str:
    """Read README.md if exists."""
    for fname in ['README.md', 'readme.md', 'Readme.md']:
        path = os.path.join(root_dir, fname)
        if os.path.isfile(path):
            return open(path, 'r', encoding='utf-8', errors='ignore').read()
    return ''

def parse_features_from_readme(readme: str) -> list:
    """Extract entries under a '## Features' section."""
    features = []
    match = re.search(r'##+\s*Features([\s\S]*?)(##+\s|$)', readme)
    if match:
        lines = match.group(1).strip().splitlines()
        for line in lines:
            if line.strip().startswith('-') or line.strip().startswith('*'):
                features.append(line.strip().lstrip('-* ').strip())
    return features

def extract_installation_steps(root_dir: str) -> list:
    """Try to extract installation steps from README or package.json scripts."""
    readme = read_readme(root_dir)
    steps = []
    match = re.search(r'(?i)##+\s*Installation([\s\S]*?)(##+\s|$)', readme)
    if match:
        for line in match.group(1).strip().splitlines():
            if line.strip():
                steps.append(line.strip())
    elif os.path.isfile(os.path.join(root_dir, 'package.json')):
        steps.append('npm install')
    return steps

def extract_usage_examples(root_dir: str) -> list:
    """Try to extract usage examples from README."""
    readme = read_readme(root_dir)
    examples = []
    match = re.search(r'(?i)##+\s*Usage([\s\S]*?)(##+\s|$)', readme)
    if match:
        for line in match.group(1).strip().splitlines():
            if line.strip():
                examples.append(line.strip())
    return examples

def extract_api_endpoints(root_dir: str) -> list:
    """Try to extract API endpoints from README or code files."""
    readme = read_readme(root_dir)
    endpoints = []
    match = re.search(r'(?i)##+\s*API Endpoints([\s\S]*?)(##+\s|$)', readme)
    if match:
        for line in match.group(1).strip().splitlines():
            if line.strip():
                endpoints.append(line.strip())
    # Optionally, scan code for fetch/axios URLs (not implemented here)
    return endpoints

def infer_project_description(root_dir: str) -> str:
    """Try to infer project description from README or package.json."""
    meta = parse_package_json(root_dir)
    readme = read_readme(root_dir)
    if meta.get('description'):
        return meta['description']
    if readme:
        first_line = readme.strip().splitlines()[0]
        if first_line and len(first_line) < 120:
            return first_line
    return ''

def extract_demo_url(root_dir: str) -> str:
    """Try to extract demo URL from README or package.json."""
    meta = parse_package_json(root_dir)
    readme = read_readme(root_dir)
    match = re.search(r'(https?://[\w\.-]+\.[\w\.-]+[\w\d\-\./?=&%#]+)', readme)
    if meta.get('homepage'):
        return meta['homepage']
    if match:
        return match.group(1)
    return ''

def extract_known_issues(root_dir: str) -> list:
    """Try to extract known issues from README."""
    readme = read_readme(root_dir)
    issues = []
    match = re.search(r'(?i)##+\s*Known Issues([\s\S]*?)(##+\s|$)', readme)
    if match:
        for line in match.group(1).strip().splitlines():
            if line.strip():
                issues.append(line.strip())
    return issues

def extract_test_info(root_dir: str) -> dict:
    """Try to extract test info from package.json or README."""
    meta = parse_package_json(root_dir)
    readme = read_readme(root_dir)
    test_cmd = meta.get('scripts', {}).get('test', '')
    info = {'test_command': test_cmd, 'readme_test_section': ''}
    match = re.search(r'(?i)##+\s*Test([\s\S]*?)(##+\s|$)', readme)
    if match:
        info['readme_test_section'] = match.group(1).strip()
    return info

# --- Environment Variables Extraction ---
def parse_env_variables(root_dir: str) -> list:
    """List variables from .env and .env.example."""
    vars = []
    for fname in ['.env', '.env.example']:
        path = os.path.join(root_dir, fname)
        if os.path.isfile(path):
            for ln in open(path, 'r', encoding='utf-8', errors='ignore'):
                if '=' in ln and not ln.strip().startswith('#'):
                    vars.append(ln.split('=')[0].strip())
    return vars

# --- Screenshot Finder ---
def find_screenshots(root_dir: str) -> list:
    """Collect paths to image files under assets or screenshots."""
    imgs = []
    for dp, dns, fns in os.walk(root_dir):
        for fn in fns:
            if fn.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.svg')) and ('screenshot' in fn.lower() or 'assets' in dp.lower()):
                imgs.append(os.path.relpath(os.path.join(dp, fn), root_dir))
    return imgs

# --- Project Observations ---
def get_project_observations(root_dir: str) -> dict:
    """Return high-level observations about the project structure and contents."""
    file_types = {}
    total_files = 0
    for dp, dns, fns in os.walk(root_dir):
        dns[:] = [d for d in dns if d not in {'node_modules', '.git', '__pycache__'}]
        for fn in fns:
            ext = os.path.splitext(fn)[1].lower()
            file_types[ext] = file_types.get(ext, 0) + 1
            total_files += 1
    main_lang = None
    if file_types.get('.js', 0) + file_types.get('.jsx', 0) > 0:
        main_lang = 'JavaScript/React'
    elif file_types.get('.py', 0) > 0:
        main_lang = 'Python'
    elif file_types.get('.ts', 0) + file_types.get('.tsx', 0) > 0:
        main_lang = 'TypeScript/React'
    else:
        main_lang = 'Other'
    return {
        'total_files': total_files,
        'file_types': file_types,
        'main_language': main_lang,
        'has_readme': os.path.isfile(os.path.join(root_dir, 'README.md')),
        'has_license': os.path.isfile(os.path.join(root_dir, 'LICENSE')),
        'has_package_json': os.path.isfile(os.path.join(root_dir, 'package.json')),
    }

# --- Build Payload ---
def build_input_payload(root_dir: str) -> dict:
    """Assemble all extracted information into a single payload."""
    return {
        'file_tree': extract_file_tree(root_dir),
        'metadata': parse_package_json(root_dir),
        'git_contributors': extract_contributors_from_git(root_dir),
        'file_summaries': [summarize_file(p) for p in find_key_files(root_dir)],
        'original_readme': read_readme(root_dir),
        'features': parse_features_from_readme(read_readme(root_dir)),
        'env_variables': parse_env_variables(root_dir),
        'screenshots': find_screenshots(root_dir),
        'project_observations': get_project_observations(root_dir),
        'installation_steps': extract_installation_steps(root_dir),
        'usage_examples': extract_usage_examples(root_dir),
        'api_endpoints': extract_api_endpoints(root_dir),
        'project_description': infer_project_description(root_dir),
        'demo_url': extract_demo_url(root_dir),
        'known_issues': extract_known_issues(root_dir),
        'test_info': extract_test_info(root_dir)
    }

# Remove actual control characters from Unicode codepoints (0x00 - 0x1F)
def clean_text(text):
    if not isinstance(text, str):
        return text
    return ''.join(c for c in text if ord(c) >= 32)


# Recursively clean all string values in the payload
def clean_payload(obj):
    if isinstance(obj, dict):
        return {k: clean_payload(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [clean_payload(item) for item in obj]
    elif isinstance(obj, str):
        return clean_text(obj)
    else:
        return obj

# Save cleaned payload to JSON
def save_payload(payload: dict, output_path: str) -> None:
    cleaned_payload = clean_payload(payload)
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(cleaned_payload, f, indent=2)
    print(f"Payload saved to {output_path}")


# --- Main CLI ---
if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('repo_url')
    parser.add_argument('--output', '-o', default='repo_payload.json')
    args = parser.parse_args()

    tmp = tempfile.mkdtemp(prefix='repo_clone_')
    try:
        clone_repository(args.repo_url, tmp)
        payload = build_input_payload(tmp)
        payload['file_tree'] = extract_file_tree(tmp)
        save_payload(payload, args.output)
    finally:
        time.sleep(1)
        for _ in range(3):
            try:
                shutil.rmtree(tmp, onerror=remove_readonly)
                break
            except Exception as e:
                print(f"Retry: {e}")
                time.sleep(1)