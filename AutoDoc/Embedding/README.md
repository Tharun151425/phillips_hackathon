# README Vector Embedding System

Semantic search system for README documents using sentence-transformers and FAISS.

## 🎯 Purpose

This system extracts README content from the "output" fields in your JSONL/JSON/TXT files and creates vector embeddings for semantic search across all project documentation.

## 📁 Data Sources

The system processes 4 data files:
- `tharun3.jsonl` - Training data with README outputs
- `tharun2.jsonl` - Training data with README outputs  
- `tharun.json` - JSON format README data
- `tharun4.txt` - Text/JSON format README data

All "output" fields containing README content are extracted, chunked by sections, and embedded.

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install sentence-transformers faiss-cpu numpy tqdm
```

Or if you already have these in your conda environment, you're good to go!

### 2. Generate Embeddings

This will process all data files and create the FAISS index:

```bash
python generate_embeddings.py
```

**Expected output:**
```
📖 Loading tharun3.jsonl...
✅ Loaded tharun3.jsonl
📖 Loading tharun2.jsonl...
✅ Loaded tharun2.jsonl
📖 Loading tharun.json...
✅ Loaded tharun.json
📖 Loading tharun4.txt...
✅ Loaded tharun4.txt

📊 Total document chunks: 150+

🤖 Loading model: sentence-transformers/all-MiniLM-L6-v2
📏 Embedding dimension: 384

🔄 Generating embeddings for 150+ document chunks...
100%|████████████████████| 150/150 [00:15<00:00]

🏗️  Building FAISS index...
✅ Index built with 150+ vectors

💾 Saving FAISS index...
💾 Saving metadata...
🎉 Pipeline completed successfully!
```

### 3. Search!

Interactive search:

```bash
python search_engine.py
```

Then enter queries like:
- "React authentication system"
- "CPU scheduling algorithms"
- "Android MVVM architecture"
- "Firebase integration"

Or use programmatically:

```python
from search_engine import ReadmeSearchEngine

engine = ReadmeSearchEngine()
results = engine.search("web app with React", top_k=5)

for result in results:
    print(f"{result['project_name']}: {result['similarity_score']:.4f}")
    print(f"Section: {result['section_title']}")
```

## 📊 Output Structure

After running `generate_embeddings.py`:

```
Embedding/
├── embeddings/
│   ├── readme_index.faiss    # FAISS vector index
│   └── metadata.jsonl        # Document metadata (project name, repo URL, etc.)
├── config.py                  # Configuration
├── data_loader.py            # Data extraction & chunking
├── generate_embeddings.py    # Embedding generation
├── search_engine.py          # Semantic search
└── README.md                 # This file
```

## 🔧 Configuration

Edit `config.py` to customize:

### Embedding Model

```python
# Default (fast, 384-dim)
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

# Higher quality (768-dim, slower)
# MODEL_NAME = "sentence-transformers/all-mpnet-base-v2"

# NVIDIA NeMo Retriever (if available)
# MODEL_NAME = "nvidia/llama-3.2-nemoretriever-1b-vlm-embed-v1"
```

### Chunking Strategy

```python
MAX_CHUNK_SIZE = 512  # Maximum tokens per chunk
CHUNK_OVERLAP = 50    # Overlap between chunks
```

### Search Parameters

```python
DEFAULT_TOP_K = 5  # Number of results to return
```

## 🧠 How It Works

### 1. Data Loading
- Reads all 4 data files (JSONL/JSON/TXT)
- Extracts "output" fields containing README content
- Handles different file formats automatically

### 2. Chunking
- Splits READMEs by markdown headers (`#`, `##`)
- Maintains semantic coherence within chunks
- Limits chunks to ~512 tokens

### 3. Embedding
- Uses sentence-transformers (all-MiniLM-L6-v2 by default)
- Generates 384-dimensional vectors
- Normalizes for cosine similarity

### 4. Indexing
- Builds FAISS IndexFlatL2 for exact search
- Stores metadata separately (project name, repo URL, etc.)
- Enables fast k-NN similarity search

### 5. Search
- Embeds query using same model
- Finds k most similar chunks via FAISS
- Converts L2 distance to similarity score: `1.0 / (1.0 + distance)`

## 📈 Example Queries

| Query | Expected Results |
|-------|-----------------|
| "React component library" | React-based projects, UI components |
| "CPU scheduling" | OS scheduling visualizer projects |
| "authentication system" | Projects with login/auth features |
| "Android Kotlin MVVM" | Pokedex and similar Android apps |
| "Firebase Firestore" | Journal Hub and Firebase projects |

## 🔍 Search Quality

**Similarity Score Interpretation:**
- `0.90-1.00`: Highly relevant
- `0.70-0.89`: Moderately relevant
- `0.50-0.69`: Somewhat relevant
- `<0.50`: Low relevance

## 🛠️ Troubleshooting

### "ModuleNotFoundError: No module named 'sentence_transformers'"
```bash
pip install sentence-transformers
```

### "FAISS index not found"
Run `python generate_embeddings.py` first to create the index.

### Model download is slow
The first run downloads the model (~90MB for all-MiniLM-L6-v2). Subsequent runs use cached model.

### Out of memory
Reduce batch size in `generate_embeddings.py`:
```python
embeddings = model.encode(texts, batch_size=8)  # Lower from 32
```

## 🚀 Performance

- **Indexing time**: ~30-60 seconds (150+ chunks)
- **Search time**: <100ms per query
- **Memory usage**: ~200MB (model + index)
- **Disk usage**: ~10MB (index + metadata)

## 📝 Metadata Schema

Each indexed chunk includes:

```json
{
    "readme_id": "vishal_1",
    "project_name": "CPU-scheduling-visualizer",
    "repo_url": "https://github.com/VishalBhat07/CPU-scheduling-visualizer",
    "section_title": "Features",
    "content": "- Algorithms Supported:\n  - FCFS\n  - SJF...",
    "chunk_idx": 0,
    "source_file": "tharun3.jsonl",
    "timestamp": "2025-11-30T11:50:35.513722"
}
```

## 🔮 Future Enhancements

- [ ] Hybrid search (vector + keyword)
- [ ] Fine-tune embeddings on README corpus
- [ ] Multi-language support
- [ ] Query expansion/reformulation
- [ ] Result caching
- [ ] Web UI for search

## 📚 References

- [Sentence-Transformers](https://www.sbert.net/)
- [FAISS](https://github.com/facebookresearch/faiss)
- [Vector Embeddings Explained](https://www.pinecone.io/learn/vector-embeddings/)
