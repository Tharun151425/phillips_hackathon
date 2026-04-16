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

# --- Git Clone Utilities ---
def clone_repository(repo_url: str, clone_to: str) -> None:
    """Clone the GitHub repository to the specified directory."""
    if os.path.exists(clone_to):
        shutil.rmtree(clone_to, onerror=remove_readonly)
    Repo.clone_from(repo_url, clone_to)
    print(f"Cloned repository to {clone_to}")

def remove_readonly(func, path, excinfo):
    """Handler for shutil.rmtree to remove read-only attribute and retry."""
    try:
        os.chmod(path, stat.S_IWRITE)
        func(path)
    except PermissionError:
        print(f"Retrying deletion for: {path}")
        kill_process_using_path(path)
        try:
            func(path)
        except Exception as e:
            print(f"Still failed to delete {path}: {e}")

def kill_process_using_path(path):
    """Forcefully kill any process using the path."""
    for proc in psutil.process_iter(['pid', 'open_files']):
        try:
            flist = proc.info['open_files']
            if flist:
                for f in flist:
                    if path in f.path:
                        print(f"Killing process {proc.pid} using {path}")
                        proc.kill()
                        break
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

# --- File Tree Extraction ---
def extract_file_tree(root_dir: str, ignore_dirs=None, max_depth: int = 6) -> str:
    """Walk directory up to max_depth and return a formatted file tree."""
    if ignore_dirs is None:
        ignore_dirs = {'.git', 'node_modules', '__pycache__'}
    lines = []
    def _walk(path, prefix, depth):
        if depth > max_depth:
            return
        entries = sorted(os.listdir(path))
        entries = [e for e in entries if e not in ignore_dirs]
        for idx, entry in enumerate(entries):
            full = os.path.join(path, entry)
            connector = '└── ' if idx == len(entries)-1 else '├── '
            lines.append(f"{prefix}{connector}{entry}")
            if os.path.isdir(full):
                ext = '    ' if idx == len(entries)-1 else '│   '
                _walk(full, prefix+ext, depth+1)
    lines.append(os.path.basename(root_dir) + '/')
    _walk(root_dir, '', 1)
    return '\n'.join(lines)

# --- Key File Identification ---
KEY_PATTERNS = ['package.json', 'README.md', '.env', '.env.example', 'LICENSE']
CODE_DIRS = ['src', 'app', 'lib']
EXTENSIONS = ('.js', '.jsx', '.ts', '.tsx', '.py', '.java')

def find_key_files(root_dir: str) -> list:
    """Identify files matching KEY_PATTERNS or under code directories."""
    key_files = []
    for dp, dns, fns in os.walk(root_dir):
        dns[:] = [d for d in dns if d not in {'node_modules', '.git', '__pycache__'}]
        for fn in fns:
            rel = os.path.relpath(os.path.join(dp, fn), root_dir)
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
import re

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
        'screenshots': find_screenshots(root_dir)
    }

# --- Save Payload ---
def save_payload(payload: dict, output_path: str) -> None:
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(payload, f, indent=2)
    print(f"Payload saved to {output_path}")

# --- Main CLI ---
if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Extract comprehensive repo info for LLM input')
    parser.add_argument('repo_url', help='GitHub repository HTTPS URL')
    parser.add_argument('--output', '-o', default='repo_payload.json', help='Output JSON file')
    args = parser.parse_args()

    temp_dir = tempfile.mkdtemp(prefix='repo_clone_')
    try:
        clone_repository(args.repo_url, temp_dir)
        payload = build_input_payload(temp_dir)
        save_payload(payload, args.output)
    finally:
        time.sleep(1)
        for i in range(3):
            try:
                shutil.rmtree(temp_dir, onerror=remove_readonly)
                break
            except Exception as e:
                print(f"Retry {i+1}: Failed to delete {temp_dir}: {e}")
                time.sleep(1)
