"""Load and preprocess README data from JSONL/JSON/TXT files."""

import json
import re
from pathlib import Path
from typing import List, Dict, Any


def clean_readme_text(text: str) -> str:
    """Clean README text by removing image placeholders and extra whitespace."""
    # Remove [IMAGE] placeholders
    text = re.sub(r'\[IMAGE\]', '', text)
    
    # Remove excessive newlines
    text = re.sub(r'\n{3,}', '\n\n', text)
    
    # Remove leading/trailing whitespace
    text = text.strip()
    
    return text


def chunk_by_headers(text: str, max_size: int = 512) -> List[Dict[str, str]]:
    """
    Split README into chunks by markdown headers (## or #).
    
    Args:
        text: README markdown text
        max_size: Maximum token size per chunk (approximate)
    
    Returns:
        List of chunks with metadata
    """
    chunks = []
    
    # Split by # or ## headers (preserving the header in each section)
    sections = re.split(r'(\n#{1,2}\s+.+?\n)', text)
    
    current_chunk = ""
    current_header = "Introduction"
    
    for i, section in enumerate(sections):
        # Check if this is a header
        if re.match(r'\n#{1,2}\s+', section):
            # Save previous chunk if it exists
            if current_chunk.strip():
                chunks.append({
                    "section": current_header,
                    "content": clean_readme_text(current_chunk.strip())
                })
            
            # Start new chunk with this header
            current_header = re.sub(r'\n#{1,2}\s+', '', section).strip()
            current_chunk = section
        else:
            # Add content to current chunk
            current_chunk += section
            
            # Check if chunk is getting too large (rough estimate: 4 chars ≈ 1 token)
            if len(current_chunk) > max_size * 4:
                chunks.append({
                    "section": current_header,
                    "content": clean_readme_text(current_chunk.strip())
                })
                current_chunk = ""
    
    # Don't forget the last chunk
    if current_chunk.strip():
        chunks.append({
            "section": current_header,
            "content": clean_readme_text(current_chunk.strip())
        })
    
    return chunks


def load_readme_data(jsonl_files: List[str]) -> List[Dict[str, Any]]:
    """
    Load README data from JSONL, JSON, and TXT files.
    
    Args:
        jsonl_files: List of paths to data files
    
    Returns:
        List of processed README documents
    """
    documents = []
    
    for filepath in jsonl_files:
        path = Path(filepath)
        
        if not path.exists():
            print(f"⚠️  Warning: {filepath} not found, skipping...")
            continue
        
        print(f"📖 Loading {path.name}...")
        
        file_extension = path.suffix.lower()
        
        # Handle different file formats
        if file_extension == '.jsonl':
            # JSONL format - one JSON object per line
            with open(path, 'r', encoding='utf-8') as f:
                for line_num, line in enumerate(f, 1):
                    try:
                        data = json.loads(line.strip())
                        documents.extend(process_json_entry(data, path, line_num))
                    except json.JSONDecodeError as e:
                        print(f"⚠️  Error parsing line {line_num} in {path.name}: {e}")
                        continue
        
        elif file_extension == '.json':
            # JSON format - single JSON object or array
            with open(path, 'r', encoding='utf-8') as f:
                try:
                    data = json.load(f)
                    
                    # If it's a single object
                    if isinstance(data, dict):
                        documents.extend(process_json_entry(data, path, 1))
                    
                    # If it's an array of objects
                    elif isinstance(data, list):
                        for idx, item in enumerate(data, 1):
                            documents.extend(process_json_entry(item, path, idx))
                
                except json.JSONDecodeError as e:
                    print(f"⚠️  Error parsing {path.name}: {e}")
        
        elif file_extension == '.txt':
            # TXT format - might contain JSON
            with open(path, 'r', encoding='utf-8') as f:
                content = f.read().strip()
                
                # Try to parse as JSON
                try:
                    data = json.loads(content)
                    documents.extend(process_json_entry(data, path, 1))
                except json.JSONDecodeError:
                    # If not JSON, treat whole file as README content
                    cleaned_content = clean_readme_text(content)
                    documents.append({
                        'readme_id': f"{path.stem}_txt",
                        'project_name': path.stem,
                        'repo_url': 'Unknown',
                        'content': cleaned_content,
                        'source_file': path.name
                    })
        
        print(f"✅ Loaded {path.name}")
    
    print(f"\n📊 Total document chunks: {len(documents)}")
    return documents


def process_json_entry(data: Dict, path: Path, line_num: int) -> List[Dict[str, Any]]:
    """
    Process a single JSON entry and extract README.
    
    Args:
        data: JSON object
        path: File path
        line_num: Line number (for JSONL files)
    
    Returns:
        List containing single document (whole README)
    """
    documents = []
    
    # Extract README from 'output' field
    readme_text = data.get('output', '')
    if not readme_text:
        return documents
    
    # Get metadata
    metadata = data.get('metadata', {})
    repo_url = metadata.get('repo_url', 'Unknown')
    
    # Extract project name from repo URL or use fallback
    if repo_url != 'Unknown':
        project_name = repo_url.split('/')[-1]
    else:
        project_name = f"{path.stem}_doc_{line_num}"
    
    # Clean the README text
    cleaned_text = clean_readme_text(readme_text)
    
    # Add entire README as single document
    documents.append({
        'readme_id': f"{path.stem}_{line_num}",
        'project_name': project_name,
        'repo_url': repo_url,
        'content': cleaned_text,
        'source_file': path.name,
        'timestamp': metadata.get('timestamp', 'Unknown')
    })
    
    return documents


if __name__ == "__main__":
    # Test the data loader
    from config import DATA_FILES
    
    docs = load_readme_data(DATA_FILES)
    
    # Show sample
    if docs:
        print("\n" + "="*80)
        print("📄 Sample document:")
        print("="*80)
        sample = docs[0]
        for key, value in sample.items():
            if key == 'content':
                print(f"{key}: {value[:150]}...")
            else:
                print(f"{key}: {value}")
