import os
import sys
from pathlib import Path

# Important: set the endpoint exactly as in your modified rag_search.py script 
# to fix connection timeouts to huggingface.co
os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com'

def run_tests():
    print("="*60)
    print("🧪 Starting Backend Tests")
    print("="*60)
    
    try:
        print("\n📦 1. Testing imports and initialization...")
        from rag_search import get_rag_engine
        import faiss
        from sentence_transformers import SentenceTransformer
        print("✅ Core imports successful!")
        
        print("\n🧠 2. Testing RAG Engine Initialization (This might take a moment to download the model if not cached)...")
        engine = get_rag_engine()
        print("✅ RAG Engine initialized successfully!")
        
        print("\n🔍 3. Testing FAISS Search capability...")
        test_query = "A web application built using React and Node.js with a MongoDB database"
        results = engine.search(test_query, top_k=2)
        
        if results:
            print(f"✅ Search successful! Found {len(results)} results:")
            for i, res in enumerate(results):
                print(f"  Result {i+1}: {res.get('title')} (Sim Score: {res.get('similarity_score', 0):.3f})")
        else:
            print("⚠️ Search completed, but no results found (maybe database is empty).")

        print("\n🎉 All tests passed successfully! The RAG module is working.")

    except Exception as e:
        print(f"\n❌ ERROR during tests: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    run_tests()
