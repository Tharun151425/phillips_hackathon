import os
import sys
import tempfile
import shutil
import argparse
import json
from git import Repo
import stat
def remove_readonly(func, path, excinfo):
    os.chmod(path, stat.S_IWRITE)
    func(path)

def clone_repository(repo_url: str, clone_to: str) -> None:
    """
    Clone the GitHub repository to the specified directory.
    """
    if os.path.exists(clone_to):
        shutil.rmtree(clone_to)
    Repo.clone_from(repo_url, clone_to)
    print(f"Cloned repository to {clone_to}")


def extract_file_tree(root_dir: str, ignore_dirs=None, max_depth: int = 4) -> str:
    """
    Walk the directory up to max_depth and return a pretty-printed file tree.
    """
    if ignore_dirs is None:
        ignore_dirs = {'.git', 'node_modules', '__pycache__'}
    tree_lines = []

    def _walk(dir_path, prefix, depth):
        if depth > max_depth:
            return
        entries = sorted(os.listdir(dir_path))
        entries = [e for e in entries if e not in ignore_dirs]
        for i, entry in enumerate(entries):
            path = os.path.join(dir_path, entry)
            connector = "└── " if i == len(entries) - 1 else "├── "
            tree_lines.append(f"{prefix}{connector}{entry}")
            if os.path.isdir(path):
                extension = "    " if i == len(entries) - 1 else "│   "
                _walk(path, prefix + extension, depth + 1)

    tree_lines.append(os.path.basename(root_dir) + "/")
    _walk(root_dir, "", 1)
    return "\n".join(tree_lines)


def find_key_files(root_dir: str, patterns=None) -> list:
    """
    Identify key files based on filename patterns or directories (e.g., package.json, src/**/*.jsx).
    """
    if patterns is None:
        patterns = ['package.json', 'README.md', '.env', '.gitignore']
    key_files = []
    for dirpath, dirnames, filenames in os.walk(root_dir):
        # skip unwanted folders
        dirnames[:] = [d for d in dirnames if d not in {'node_modules', '.git', '__pycache__'}]
        for fname in filenames:
            full = os.path.join(dirpath, fname)
            rel = os.path.relpath(full, root_dir)
            if fname in patterns or rel.startswith('src/') or rel.startswith('app/') or fname.endswith(('.js', '.jsx', '.ts', '.tsx')):
                key_files.append(full)
    return key_files


def summarize_file(path: str, max_lines: int = 20) -> str:
    try:
        lines = []
        with open(path, 'r', encoding='utf-8', errors='ignore') as f:
            for _ in range(max_lines):
                line = f.readline()
                if not line:
                    break
                lines.append(line.rstrip())
        summary = '\n'.join(lines)
    except Exception as e:
        return f"<Could not read {os.path.basename(path)}: {e}>"
    header = f"== Summary of {os.path.basename(path)} ==\n"
    return header + summary + '\n'


def read_readme(root_dir: str) -> str:
    """
    Read the content of the project's README.md (if exists).
    """
    for fname in ['README.md', 'readme.md', 'Readme.md']:
        path = os.path.join(root_dir, fname)
        if os.path.isfile(path):
            with open(path, 'r', encoding='utf-8', errors='ignore') as f:
                return f.read()
    return ""


def build_input_payload(root_dir: str) -> dict:
    """
    Build the payload consisting of file tree, key file summaries, and existing README.
    """
    tree = extract_file_tree(root_dir)
    key_files = find_key_files(root_dir)
    summaries = []
    for path in key_files:
        summaries.append(summarize_file(path))
    readme = read_readme(root_dir)

    payload = {
        "file_tree": tree,
        "file_summaries": summaries,
        "original_readme": readme
    }
    return payload


def save_payload(payload: dict, output_path: str) -> None:
    """
    Save the payload dictionary to a JSON file.
    """
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(payload, f, indent=2)
    print(f"Payload saved to {output_path}")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Extract file tree, summaries, and README from a GitHub repo')
    parser.add_argument('repo_url', help='HTTPS URL of the GitHub repository')
    parser.add_argument('--output', '-o', default='repo_payload.json', help='Output JSON file path')
    args = parser.parse_args()

    tmpdir = tempfile.mkdtemp(prefix='repo_clone_')
    try:
        clone_repository(args.repo_url, tmpdir)
        payload = build_input_payload(tmpdir)
        save_payload(payload, args.output)
    finally:
        shutil.rmtree(tmpdir, onerror=remove_readonly)


