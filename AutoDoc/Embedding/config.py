"""Configuration for the vector embedding system."""

# Path to data files
DATA_FILES = [
    "../tharun3.jsonl",
    "../tharun2.jsonl", 
    "../tharun.json",
    "../tharun4.txt"
]

# Embedding model options:
# NVIDIA NeMo Retriever (using this since you have access!)
MODEL_NAME = "nvidia/llama-3.2-nemoretriever-1b-vlm-embed-v1"

# Alternative models:
# MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"  # 384-dim, fast
# MODEL_NAME = "sentence-transformers/all-mpnet-base-v2"  # 768-dim, more accurate
# MODEL_NAME = "BAAI/bge-small-en-v1.5"  # 384-dim, good quality

# Chunk settings
MAX_CHUNK_SIZE = 512  # tokens
CHUNK_OVERLAP = 50

# FAISS index settings
INDEX_PATH = "embeddings/readme_index.faiss"
METADATA_PATH = "embeddings/metadata.jsonl"

# Search settings
DEFAULT_TOP_K = 1
