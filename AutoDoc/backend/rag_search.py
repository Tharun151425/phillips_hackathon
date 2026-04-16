"""RAG Search Engine for README templates - Backend Integration."""

import os
import json

# Set Hugging Face mirror to avoid connection timeouts (especially from some regions)
os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com'

import numpy as np
from pathlib import Path
from sentence_transformers import SentenceTransformer
import faiss

# Paths relative to backend
EMBEDDING_DIR = Path(__file__).parent.parent / "Embedding"
INDEX_PATH = str(EMBEDDING_DIR / "embeddings" / "readme_index.faiss")
METADATA_PATH = str(EMBEDDING_DIR / "embeddings" / "metadata.jsonl")
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"  # Fallback model
DEFAULT_TOP_K = 3


class RAGSearchEngine:
    """Semantic search engine for README templates using RAG."""
    
    _instance = None
    
    def __new__(cls):
        """Singleton pattern to avoid reloading model/index multiple times."""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        """Initialize search engine with FAISS index and embeddings."""
        if self._initialized:
            return
            
        print("🔧 Initializing RAG Search Engine...")
        
        # Load embedding model
        print(f"📥 Loading embedding model: {MODEL_NAME}")
        try:
            self.model = SentenceTransformer(MODEL_NAME)
        except Exception as e:
            print(f"⚠️  Error loading model: {e}")
            raise
        
        # Check if index exists
        if not Path(INDEX_PATH).exists():
            raise FileNotFoundError(f"FAISS index not found at {INDEX_PATH}. Run generate_embeddings.py first.")
        
        # Load FAISS index
        print(f"📥 Loading FAISS index from {INDEX_PATH}")
        self.index = faiss.read_index(INDEX_PATH)
        
        # Load metadata
        print(f"📥 Loading metadata from {METADATA_PATH}")
        self.metadata = []
        
        if Path(METADATA_PATH).exists():
            with open(METADATA_PATH, 'r', encoding='utf-8') as f:
                for line in f:
                    if line.strip():
                        self.metadata.append(json.loads(line.strip()))
        else:
            print(f"⚠️  Metadata file not found at {METADATA_PATH}")
            # Try to load from original data files as fallback
            self._load_fallback_metadata()
        
        print(f"✅ RAG Search Engine ready! ({len(self.metadata)} documents indexed)")
        self._initialized = True
    
    def _load_fallback_metadata(self):
        """Load metadata from original data files if metadata.jsonl doesn't exist."""
        data_files = [
            EMBEDDING_DIR.parent / "tharun3.jsonl",
            EMBEDDING_DIR.parent / "tharun2.jsonl",
            EMBEDDING_DIR.parent / "tharun.json",
            EMBEDDING_DIR.parent / "tharun4.txt"
        ]
        
        for file_path in data_files:
            if not file_path.exists():
                print(f"⚠️  File not found: {file_path}")
                continue
                
            try:
                print(f"📖 Loading fallback data from {file_path.name}...")
                
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read().strip()
                
                # Try different parsing strategies
                parsed_items = []
                
                # Strategy 1: Try parsing as a single JSON object or array
                try:
                    data = json.loads(content)
                    if isinstance(data, dict):
                        parsed_items = [data]
                    elif isinstance(data, list):
                        parsed_items = data
                except json.JSONDecodeError:
                    pass
                
                # Strategy 2: Try parsing as JSONL (one JSON per line)
                if not parsed_items:
                    for line in content.split('\n'):
                        line = line.strip()
                        if line and line.startswith('{'):
                            try:
                                data = json.loads(line)
                                parsed_items.append(data)
                            except json.JSONDecodeError:
                                continue
                
                # Strategy 3: Try parsing concatenated JSON objects (prettified)
                if not parsed_items:
                    # Find all JSON objects by matching braces
                    import re
                    # This regex finds JSON objects that span multiple lines
                    json_pattern = r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}'
                    matches = re.findall(json_pattern, content, re.DOTALL)
                    for match in matches:
                        try:
                            data = json.loads(match)
                            parsed_items.append(data)
                        except json.JSONDecodeError:
                            continue
                
                # Strategy 4: Manual brace-matching for complex nested JSON
                if not parsed_items:
                    parsed_items = self._parse_concatenated_json(content)
                
                # Process parsed items
                for data in parsed_items:
                    readme_content = data.get("output", "")
                    if not readme_content:
                        continue
                    
                    metadata = data.get("metadata", {})
                    repo_url = metadata.get("repo_url", "")
                    
                    # Extract title from repo URL or input
                    title = ""
                    if repo_url:
                        parts = repo_url.rstrip('/').split('/')
                        title = parts[-1] if parts else ""
                    if not title:
                        input_text = data.get("input", "")
                        title = input_text[:50] + "..." if len(input_text) > 50 else input_text
                    
                    self.metadata.append({
                        "content": readme_content,
                        "source": str(file_path.name),
                        "repo_url": repo_url,
                        "title": title,
                        "input": data.get("input", "")
                    })
                
                if parsed_items:
                    print(f"✅ Loaded {len(parsed_items)} items from {file_path.name}")
                else:
                    print(f"⚠️  No valid JSON items found in {file_path.name}")
                    
            except Exception as e:
                print(f"⚠️  Error loading {file_path}: {e}")
    
    def _parse_concatenated_json(self, content: str) -> list:
        """Parse concatenated JSON objects by matching braces."""
        items = []
        i = 0
        n = len(content)
        
        while i < n:
            # Find start of JSON object
            while i < n and content[i] != '{':
                i += 1
            
            if i >= n:
                break
            
            # Find matching closing brace
            start = i
            depth = 0
            in_string = False
            escape_next = False
            
            while i < n:
                char = content[i]
                
                if escape_next:
                    escape_next = False
                    i += 1
                    continue
                
                if char == '\\' and in_string:
                    escape_next = True
                    i += 1
                    continue
                
                if char == '"' and not escape_next:
                    in_string = not in_string
                elif not in_string:
                    if char == '{':
                        depth += 1
                    elif char == '}':
                        depth -= 1
                        if depth == 0:
                            # Found complete JSON object
                            json_str = content[start:i+1]
                            try:
                                obj = json.loads(json_str)
                                items.append(obj)
                            except json.JSONDecodeError:
                                pass
                            i += 1
                            break
                i += 1
        
        return items
    
    def search(self, query: str, top_k: int = DEFAULT_TOP_K) -> list:
        """
        Search for similar README templates based on query.
        
        Args:
            query: Search query (can be project description, tech stack, etc.)
            top_k: Number of results to return
        
        Returns:
            List of search results with similarity scores
        """
        if not self.metadata:
            return []
        
        # Generate query embedding
        query_embedding = self.model.encode(
            [query],
            normalize_embeddings=True
        ).astype('float32')
        
        # Search in FAISS
        distances, indices = self.index.search(query_embedding, min(top_k, len(self.metadata)))
        
        # Convert L2 distance to similarity score
        scores = 1.0 / (1.0 + distances[0])
        
        # Prepare results
        results = []
        for idx, score in zip(indices[0], scores):
            if idx < len(self.metadata) and idx >= 0:
                meta = self.metadata[idx]
                content = meta.get('content', '')
                
                # Create a preview (first 200 chars of content, cleaned up)
                preview = content[:300].replace('\n', ' ').replace('  ', ' ').strip()
                if len(content) > 300:
                    preview += "..."
                
                result = {
                    'title': meta.get('title', 'README Template'),
                    'similarity_score': float(score),
                    'content_preview': preview,
                    'source': meta.get('source', ''),
                    'repo_url': meta.get('repo_url', ''),
                    'full_content': content  # Include full content for LLM context
                }
                results.append(result)
        
        return results
    
    def search_by_features(self, features: dict, top_k: int = DEFAULT_TOP_K) -> list:
        """
        Search for similar README templates based on extracted repo features.
        
        Args:
            features: Dictionary of extracted repository features
            top_k: Number of results to return
        
        Returns:
            List of search results with similarity scores
        """
        # Build a comprehensive query from features
        query_parts = []
        
        # Add tech stack
        if features.get('tech_stack'):
            query_parts.append(f"Technologies: {', '.join(features['tech_stack'])}")
        
        # Add main language
        if features.get('project_observations', {}).get('main_language'):
            query_parts.append(f"Language: {features['project_observations']['main_language']}")
        
        # Add package description
        if features.get('package_data', {}).get('description'):
            query_parts.append(f"Description: {features['package_data']['description']}")
        
        # Add file summaries context
        if features.get('file_summaries'):
            summaries = [s.get('technical_summary', '') for s in features['file_summaries'][:5]]
            query_parts.append(f"Components: {' '.join(summaries)}")
        
        # Add API endpoints if available
        if features.get('api_endpoints'):
            query_parts.append(f"API: {' '.join(features['api_endpoints'][:3])}")
        
        query = " | ".join(query_parts) if query_parts else "web application project"
        
        print(f"🔍 RAG Query: {query[:200]}...")
        
        return self.search(query, top_k)


def get_rag_engine() -> RAGSearchEngine:
    """Get or create RAG search engine instance."""
    return RAGSearchEngine()


def search_similar_readmes(features: dict, top_k: int = 3) -> list:
    """
    Convenience function to search for similar READMEs.
    
    Args:
        features: Extracted repository features
        top_k: Number of results
    
    Returns:
        List of similar README documents
    """
    engine = get_rag_engine()
    return engine.search_by_features(features, top_k)
