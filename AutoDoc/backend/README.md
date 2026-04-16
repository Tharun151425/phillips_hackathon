# AutoDoc Backend

Flask backend for extracting repository features, RAG-based template search, and AI-powered documentation generation using Gemini.

## 🚀 Setup

### 1. Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 2. Set Environment Variables

Create a `.env` file (or copy from `.env.example`):

```bash
# Groq API Key (for repo extraction LLM features)
GROQ_API_KEY=your_groq_api_key_here

# Gemini API Key (for README and flowchart generation)
GEMINI_API_KEY=your_gemini_api_key_here
```

### 3. Generate Embeddings (First Time)

Before using RAG search, you need to generate the embeddings:

```bash
cd ../Embedding
python generate_embeddings.py
```

### 4. Run the Server

```bash
python app.py
```

The server will start on `http://localhost:8080`

## 📡 API Endpoints

### Health Check

```bash
GET /healthy
```

Response:

```json
{
  "status": "healthy",
  "message": "Backend is running successfully"
}
```

### 🚀 Generate Complete Documentation (Main Endpoint)

Complete pipeline: Extract repo features → RAG search → Generate README & Flowcharts

```bash
POST /api/generate-docs
Content-Type: application/json

{
  "repo_url": "https://github.com/username/repository"
}
```

Response:

```json
{
  "success": true,
  "message": "Documentation generated successfully",
  "output_file": "repository_20231231_123456.json",
  "data": {
    "extracted_features": {
      "repo_url": "...",
      "tech_stack": [...],
      "file_summaries": [...],
      ...
    },
    "similar_readmes": [
      {
        "title": "Similar Project",
        "source": "tharun3.jsonl",
        "similarity_score": 0.85,
        "content_preview": "..."
      }
    ],
    "generated_readme": "# Project Name\n\n...",
    "flowcharts": [
      "flowchart TD\n    A[User] --> B[Frontend]\n    ..."
    ]
  }
}
```

### Extract Repository Only

```bash
POST /api/extract-repo
Content-Type: application/json

{
  "repo_url": "https://github.com/username/repository"
}
```

### Search Similar READMEs (RAG)

```bash
POST /api/search-readmes
Content-Type: application/json

# Option 1: Direct query
{
  "query": "React authentication app with Firebase",
  "top_k": 5
}

# Option 2: Feature-based search
{
  "features": { ... extracted features ... },
  "top_k": 3
}
```

Response:

```json
{
  "success": true,
  "results": [
    {
      "title": "Project Name",
      "source": "tharun3.jsonl",
      "repo_url": "https://github.com/...",
      "similarity_score": 0.92,
      "content": "# Full README content..."
    }
  ],
  "count": 5
}
```

### Generate README Only

```bash
POST /api/generate-readme
Content-Type: application/json

{
  "features": { ... extracted features ... },
  "similar_readmes": [ ... optional RAG results ... ]
}
```

### Generate Flowcharts Only

```bash
POST /api/generate-flowcharts
Content-Type: application/json

{
  "features": { ... extracted features ... }
}
```

Response:

```json
{
  "success": true,
  "flowcharts": [
    "flowchart TD\n    A[User] --> B[Frontend]..."
  ]
}
```

### Get Extracted File

```bash
GET /api/get-extracted/<filename>
```

## 📁 Project Structure

```
backend/
├── app.py                 # Flask application with API routes
├── repo_extractor.py      # Repository feature extraction logic
├── rag_search.py          # RAG search engine for README templates
├── gemini_llm.py          # Gemini LLM integration for generation
├── requirements.txt       # Python dependencies
├── .env                   # Environment variables (API keys)
├── extracted_repos/       # Saved extraction results
└── temp_repos/            # Temporary cloned repositories
```

## 🔧 Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        Frontend Request                          │
│                    POST /api/generate-docs                       │
└─────────────────────────┬───────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────────┐
│  Step 1: Extract Repository Features (repo_extractor.py)        │
│  - Clone repo, analyze files, extract tech stack                │
│  - Generate file summaries using Groq LLM                       │
└─────────────────────────┬───────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────────┐
│  Step 2: RAG Search (rag_search.py)                             │
│  - Search FAISS index for similar README templates              │
│  - Return top-k similar documents with scores                   │
└─────────────────────────┬───────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────────┐
│  Step 3: Generate Documentation (gemini_llm.py)                 │
│  - Call Gemini API to generate README                           │
│  - Call Gemini API to generate Mermaid flowcharts               │
└─────────────────────────┬───────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────────┐
│                     Return Complete Response                     │
│   { features, similar_readmes, generated_readme, flowcharts }   │
└─────────────────────────────────────────────────────────────────┘
```

## 🧪 Testing

Test the API with curl:

```bash
# Health check
curl http://localhost:8080/healthy

# Generate complete documentation
curl -X POST http://localhost:8080/api/generate-docs \
  -H "Content-Type: application/json" \
  -d '{"repo_url": "https://github.com/username/repo"}'

# Search similar READMEs
curl -X POST http://localhost:8080/api/search-readmes \
  -H "Content-Type: application/json" \
  -d '{"query": "React app with authentication"}'
```

## 🔐 Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `GROQ_API_KEY` | Yes | Groq API key for file summary generation |
| `GEMINI_API_KEY` | Yes | Google Gemini API key for README/flowchart generation |

## 📝 Notes

- Cloned repositories are automatically cleaned up after extraction
- JSON files are saved with timestamps for versioning
- RAG search requires the embedding index to be generated first
- The system gracefully handles missing dependencies
- CORS is enabled for frontend communication
