"""Semantic search engine for README embeddings."""

import json
import numpy as np
from pathlib import Path
from sentence_transformers import SentenceTransformer
import faiss

from config import MODEL_NAME, INDEX_PATH, METADATA_PATH, DEFAULT_TOP_K


class ReadmeSearchEngine:
    """Semantic search engine for README documents."""
    
    def __init__(self, index_path=INDEX_PATH, metadata_path=METADATA_PATH, model_name=MODEL_NAME):
        """
        Initialize search engine.
        
        Args:
            index_path: Path to FAISS index
            metadata_path: Path to metadata JSONL
            model_name: Model name/path
        """
        print("🔧 Initializing search engine...")
        
        # Load model
        print(f"📥 Loading model: {model_name}")
        try:
            self.model = SentenceTransformer(model_name)
        except Exception as e:
            print(f"⚠️  Could not load {model_name}, using all-MiniLM-L6-v2")
            self.model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
        
        # Load FAISS index
        print(f"📥 Loading FAISS index from {index_path}")
        self.index = faiss.read_index(index_path)
        
        # Load metadata
        print(f"📥 Loading metadata from {metadata_path}")
        self.metadata = []
        with open(metadata_path, 'r', encoding='utf-8') as f:
            for line in f:
                self.metadata.append(json.loads(line.strip()))
        
        print(f"✅ Search engine ready! ({len(self.metadata)} documents indexed)")
    
    def search(self, query: str, top_k: int = DEFAULT_TOP_K):
        """
        Search for similar README sections.
        
        Args:
            query: Search query
            top_k: Number of results to return
        
        Returns:
            List of search results with scores
        """
        # Generate query embedding
        query_embedding = self.model.encode(
            [query],
            normalize_embeddings=True
        ).astype('float32')
        
        # Search in FAISS
        distances, indices = self.index.search(query_embedding, top_k)
        
        # Convert L2 distance to similarity score (1 / (1 + distance))
        scores = 1.0 / (1.0 + distances[0])
        
        # Prepare results
        results = []
        for idx, score in zip(indices[0], scores):
            result = self.metadata[idx].copy()
            result['similarity_score'] = float(score)
            results.append(result)
        
        return results
    
    def print_results(self, results):
        """Print just the top README."""
        if not results:
            print("No results found.")
            return
        
        # Just print the first (top) result's README
        print(results[0]['content'])


def interactive_search():
    """Interactive search CLI."""
    engine = ReadmeSearchEngine()
    
    print("\n" + "="*80)
    print("🔍 Interactive README Search")
    print("="*80)
    print("Type your query (or 'quit' to exit)")
    print("Examples:")
    print("  - 'React authentication system'")
    print("  - 'CPU scheduling algorithms'")
    print("  - 'Android MVVM architecture'")
    print("  - 'Firebase integration'\n")
    
    while True:
        query = input("🔎 Query: ").strip()
        
        if query.lower() in ['quit', 'exit', 'q']:
            print("👋 Goodbye!")
            break
        
        if not query:
            continue
        
        results = engine.search(query, top_k=5)
        engine.print_results(results)


if __name__ == "__main__":
    interactive_search()
