"""Generate embeddings and build FAISS index."""

import json
import numpy as np
from pathlib import Path
from sentence_transformers import SentenceTransformer
import faiss
from tqdm import tqdm

from config import DATA_FILES, MODEL_NAME, INDEX_PATH, METADATA_PATH
from data_loader import load_readme_data


def generate_embeddings(documents, model_name=MODEL_NAME):
    """
    Generate embeddings for all documents.
    
    Args:
        documents: List of document dictionaries
        model_name: Model name/path
    
    Returns:
        Tuple of (embeddings array, model)
    """
    print(f"\n🤖 Loading model: {model_name}")
    
    try:
        # Try loading as sentence-transformers model
        model = SentenceTransformer(model_name)
        print(f"✅ Loaded sentence-transformers model")
    except Exception as e:
        print(f"⚠️  Could not load {model_name}")
        print(f"Error: {e}")
        print(f"\n🔄 Falling back to all-MiniLM-L6-v2...")
        model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
    
    print(f"📏 Embedding dimension: {model.get_sentence_embedding_dimension()}")
    
    # Extract text content
    texts = [doc['content'] for doc in documents]
    
    print(f"\n🔄 Generating embeddings for {len(texts)} documents...")
    embeddings = model.encode(
        texts,
        show_progress_bar=True,
        batch_size=32,
        normalize_embeddings=True  # L2 normalization for cosine similarity
    )
    
    print(f"✅ Generated {len(embeddings)} embeddings")
    
    return embeddings, model


def build_faiss_index(embeddings):
    """
    Build FAISS index from embeddings.
    
    Args:
        embeddings: Numpy array of embeddings
    
    Returns:
        FAISS index
    """
    dimension = embeddings.shape[1]
    
    print(f"\n🏗️  Building FAISS index (dimension: {dimension})...")
    
    # Using IndexFlatL2 for exact L2 distance search
    # For cosine similarity with normalized vectors, L2 distance is equivalent
    index = faiss.IndexFlatL2(dimension)
    
    # Add vectors to index
    index.add(embeddings.astype('float32'))
    
    print(f"✅ Index built with {index.ntotal} vectors")
    
    return index


def save_index_and_metadata(index, documents, index_path=INDEX_PATH, metadata_path=METADATA_PATH):
    """Save FAISS index and metadata."""
    
    # Create embeddings directory
    Path(index_path).parent.mkdir(exist_ok=True)
    
    # Save FAISS index
    print(f"\n💾 Saving FAISS index to {index_path}...")
    faiss.write_index(index, index_path)
    
    # Save metadata (one JSON object per line)
    print(f"💾 Saving metadata to {metadata_path}...")
    with open(metadata_path, 'w', encoding='utf-8') as f:
        for doc in documents:
            f.write(json.dumps(doc, ensure_ascii=False) + '\n')
    
    print("✅ All data saved successfully!")


def main():
    """Main pipeline: Load data -> Generate embeddings -> Build index -> Save."""
    
    print("="*80)
    print("🚀 README Vector Embedding Pipeline")
    print("="*80)
    
    # 1. Load README data
    documents = load_readme_data(DATA_FILES)
    
    if not documents:
        print("❌ No documents loaded. Check your data files.")
        return
    
    # 2. Generate embeddings
    embeddings, model = generate_embeddings(documents)
    
    # 3. Build FAISS index
    index = build_faiss_index(embeddings)
    
    # 4. Save everything
    save_index_and_metadata(index, documents)
    
    print("\n" + "="*80)
    print("🎉 Pipeline completed successfully!")
    print("="*80)
    print(f"\n📊 Stats:")
    print(f"  - Total documents: {len(documents)}")
    print(f"  - Embedding dimension: {embeddings.shape[1]}")
    print(f"  - Index size: {index.ntotal} vectors")
    print(f"\n📂 Output files:")
    print(f"  - Index: {INDEX_PATH}")
    print(f"  - Metadata: {METADATA_PATH}")
    print(f"\n🔍 Next step: Run 'python search_engine.py' to search!")


if __name__ == "__main__":
    main()
