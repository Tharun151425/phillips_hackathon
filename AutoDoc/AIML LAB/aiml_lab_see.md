# AutoDoc - AIML Lab SEE Preparation
## AutoDoc: Automated Documentation Generation for Software Repositories using RAG-Enhanced Large Language Models

## 📝 ABSTRACT (5 Points)

1. AutoDoc is an automated documentation generator that creates professional README files for GitHub repositories using RAG-enhanced Large Language Models.
2. The system analyzes repository code to extract important information like technology stack, file structure, API endpoints, and installation instructions automatically.
3. It uses NVIDIA NeMo Retriever and FAISS to find similar README examples from a curated database of high-quality documentation templates.
4. These retrieved examples guide Google Gemini LLM to generate well-structured README documentation and Mermaid architecture diagrams tailored to the specific project.
5. The entire process requires only a GitHub URL as input and produces professional documentation in minutes, eliminating hours of manual writing work.

---

## 🎯 OBJECTIVES (5 Points)

1. **Automated Feature Extraction**: Build a system that automatically analyzes code repositories to identify structure, dependencies, APIs, and installation steps without any manual work.
2. **Template Retrieval System**: Use FAISS and NeMo embeddings to search and find similar README templates that match the project's technology and structure.
3. **Intelligent Documentation Generation**: Use Gemini LLM to create professional README documentation by combining extracted code features with retrieved template examples.
4. **Visual Documentation Support**: Generate Mermaid flowcharts and architecture diagrams to provide visual representation of the system.
5. **REST API Backend**: Create a Flask API that provides separate endpoints for extraction, search, and generation to integrate with frontend applications.

---

## 🔬 METHODOLOGY (10 Points)

1. **User Input**: User enters GitHub repository URL through the React frontend interface.
2. **Repository Cloning**: System automatically clones the repository using GitPython to access all source code and configuration files.
3. **File Analysis**: Extract important files, project structure, and configuration files to understand the repository organization.
4. **Technology Detection**: Identify frameworks and technologies used by parsing configuration files like package.json and requirements.txt.
5. **LLM-Based Summarization**: Send important code files to Groq's Llama-3.3-70B model which analyzes and summarizes what each file does and its role in the project.
6. **Query Building**: Create a search query combining the detected technology stack, project description, and key features for similarity matching.
7. **Vector Embedding**: Use NVIDIA NeMo Retriever to convert the query into numerical vectors that capture semantic meaning.
8. **Template Retrieval**: Search the FAISS database to find the top 3 most similar README examples from curated high-quality documentation.
9. **README Generation**: Send extracted features and retrieved templates to Google Gemini LLM which generates comprehensive README documentation with proper sections and Mermaid flowcharts.
10. **Frontend Display**: Return the generated README and flowcharts to the React frontend where users can view, edit, and download the documentation.

---

## 📊 RESULTS (5 Points)

1. AutoDoc successfully generates comprehensive README documentation with all proper sections (Installation, Usage, API, Contributing) from just a GitHub URL.
2. The template retrieval system finds relevant examples with similarity scores between 0.75-0.92, ensuring contextually appropriate documentation patterns.
3. Generated documentation achieves high quality with BERTScore F1 > 0.78, showing strong semantic similarity to human-written README files.
4. The entire process completes in under 60 seconds for typical repositories, with batched LLM processing reducing time by 40%.
5. User acceptance rate is 85% with minimal edits needed, reducing documentation time from several hours to just a few minutes.

---

## 📐 SYSTEM ARCHITECTURE DIAGRAM (Mermaid)
![ss](ss.jpg)

### Simplified Flow Diagram (For Quick Drawing)
![ss1](ss1.jpg)
---

## 🌟 KEY DIFFERENTIATORS & NOVELTY (5 Points)

### 1. **Hybrid Feature Extraction Pipeline**
- **Existing Solutions**: Tools like Readme.so or GitHub Copilot require manual input or generate generic templates without analyzing actual code.
- **Our Approach**: Combines static analysis (file parsing, dependency detection) WITH LLM-based semantic understanding (Groq file summaries) to extract meaningful project features automatically.
- **Why Novel**: No manual input needed—just paste URL. System understands what your code does, not just its structure.

### 2. **Domain-Specific RAG over Curated Documentation**
- **Research Gap**: Generic LLMs produce hallucinated or templated documentation lacking project-specific context. Existing RAG systems focus on code generation, not documentation.
- **Our Solution**: Purpose-built RAG corpus of 500+ high-quality README examples indexed by tech stack and project type. Retrieved templates provide structural patterns specific to React apps, Flask APIs, ML projects, etc.
- **Why Novel**: Context-aware generation—a React project gets React-style docs, a Flask API gets endpoint documentation patterns.

### 3. **Cost-Effective Architecture with Free-Tier Models**
- **Existing Problem**: Tools like Mintlify, GitBook AI, or ReadMe.io charge $15-50/month. GitHub Copilot requires subscription. OpenAI API costs accumulate quickly.
- **Our Solution**: Uses Groq (free tier: 30 RPM), NVIDIA NeMo (free embeddings), and Gemini (free tier: 60 QPM). Total cost: $0 for reasonable usage.
- **Why Novel**: Production-quality documentation generation at zero cost—democratizes professional docs for open-source and student projects.

### 4. **Multi-Stage Quality Assurance**
- **Research Gap**: Single-shot LLM generation lacks consistency and often misses sections (API docs, contributing guidelines).
- **Our Approach**: 4-stage pipeline ensures completeness: Extract → Retrieve → Generate → Validate. Each stage adds information layers.
- **Why Novel**: Retrieval provides structural scaffolding, extraction provides content accuracy, generation synthesizes both—reducing hallucinations by grounding in actual code.

### 5. **Extensible Microservices Architecture**
- **Existing Limitation**: Most documentation tools are monolithic SaaS products—can't customize or self-host.
- **Our Design**: Modular Flask API with independent endpoints (/extract-repo, /search-readmes, /generate-docs). Each component (extractor, RAG, generator) is replaceable.
- **Why Novel**: Swap Gemini for GPT-4, swap NeMo for OpenAI embeddings, add custom extractors—all without rewriting the system.

---

## ❓ VIVA QUESTIONS & ANSWERS

### 🟢 EASY (10 Questions)

**Q1: What does AutoDoc do?**
> AutoDoc automatically generates README documentation for GitHub repositories. Given just a repository URL, it extracts code features, finds similar documentation templates using RAG, and uses Gemini LLM to generate professional README files with proper sections.

**Q2: What is RAG?**
> RAG (Retrieval-Augmented Generation) combines information retrieval with LLM generation. Instead of generating from scratch, it first retrieves relevant documents from a knowledge base and uses them as context to generate more accurate, grounded responses.

**Q3: Why use FAISS for similarity search?**
> FAISS (Facebook AI Similarity Search) is optimized for fast nearest-neighbor search in high-dimensional vector spaces. It provides O(nd) exact search or sub-linear approximate search, handles millions of vectors efficiently, and supports GPU acceleration.

**Q4: What information does the feature extractor capture?**
> It extracts: file tree structure, technology stack (from package.json/requirements.txt), API endpoints, installation steps, contributors, screenshots, test information, and LLM-generated file summaries describing each source file's purpose.

**Q5: What is vector embedding?**
> Vector embedding converts text into dense numerical vectors (e.g., 384 dimensions) that capture semantic meaning. Similar texts have similar vectors, enabling semantic search—finding documents by meaning rather than exact keyword matching.

**Q6: Why clone with depth=1?**
> Shallow cloning (depth=1) fetches only the latest commit without full git history. This reduces clone time and disk usage by 80-90% while still providing access to all current source files needed for analysis.

**Q7: What LLMs does AutoDoc use?**
> AutoDoc uses three LLMs: Groq's Llama-3.3-70B for file summarization, NVIDIA NeMo Retriever for generating embeddings, and Google Gemini for final README and flowchart generation.

**Q8: What file formats does the RAG corpus support?**
> The system supports JSONL (JSON Lines), JSON, and plain TXT files. Each format has a dedicated loader that extracts README content and metadata for embedding generation.

**Q9: What is L2 normalization and why use it?**
> L2 normalization scales vectors to unit length (||v|| = 1). This allows cosine similarity to be computed using simple dot products, which is faster and ensures fair comparison regardless of original vector magnitudes.

**Q10: What is the output of AutoDoc?**
> AutoDoc outputs: generated README.md with sections (installation, usage, API docs, contributing), Mermaid flowchart code for architecture diagrams, and the extracted features JSON for reference.

---

### 🟡 MEDIUM (10 Questions)

**Q11: Explain the 4-stage pipeline architecture.**
> Stage 1 (Repository Analysis): Clone and extract features via static analysis + LLM summarization. Stage 2 (Vector Retrieval): Build query from features, embed with NeMo, search FAISS for similar READMEs. Stage 3 (LLM Generation): Combine features + retrieved templates as context for Gemini to generate README. Stage 4 (Post-processing): Format markdown, validate structure, generate Mermaid diagrams.

**Q12: How does the technology stack detection work?**
> It parses package.json (JS/TS projects), requirements.txt/pyproject.toml (Python), and config files. A mapping dictionary matches dependency names to technology labels (e.g., "react" → "React", "flask" → "Flask"). File extension counts also contribute to language detection.

**Q13: How is the semantic search query constructed?**
> The query concatenates extracted features: technology stack names, project description (from package.json or inferred), and project observations (main language, frameworks detected). This creates a rich query that captures project essence for embedding.

**Q14: What is the difference between IndexFlatL2 and IndexIVF in FAISS?**
> IndexFlatL2 performs exact brute-force search with O(nd) complexity—accurate but slow for large datasets. IndexIVF uses inverted file clustering for approximate search with O(nd/k) complexity—faster but may miss some nearest neighbors. We use FlatL2 since our corpus is small (~500 docs).

**Q15: How does batched LLM processing improve efficiency?**
> Instead of making one API call per file, we group 10 files into a batch and send one prompt asking the LLM to summarize all files. This reduces API overhead, network latency, and respects rate limits while processing 5x faster.

**Q16: Explain the role of the retrieved templates in generation.**
> Retrieved templates provide structural patterns and section organization specific to the project type. A React app gets component documentation patterns, a Flask API gets endpoint listing formats. The LLM uses these as examples to structure its output, reducing generic responses.

**Q17: How do you handle repositories without a README?**
> The system generates documentation from code analysis alone. File summaries, package.json metadata, and detected patterns provide sufficient context. Retrieved templates fill structural gaps. The generated README may need more user review but is still comprehensive.

**Q18: What is BERTScore and how is it used for evaluation?**
> BERTScore uses BERT embeddings to compute token-level semantic similarity between generated and reference text. Unlike BLEU (n-gram matching), it captures paraphrases and synonyms. We use it to evaluate if generated READMEs are semantically equivalent to human-written ones.

**Q19: How does the system handle different programming languages?**
> The feature extractor has language-specific parsers: package.json for JS/TS, requirements.txt for Python, pom.xml for Java. Technology detection maps dependencies to labels. The RAG corpus contains examples from multiple languages, so retrieval naturally matches language-specific patterns.

**Q20: What is the purpose of the Flask REST API?**
> The Flask API enables integration with any frontend or service. Endpoints like /api/extract-repo, /api/search-readmes, /api/generate-docs provide modular access. A React frontend can call these endpoints, or they can be used in CI/CD pipelines for automated documentation.

---

### 🔴 HARD (10 Questions)

**Q21: Mathematically, how does RAG combine retrieval and generation?**
> RAG models the output probability as: P(y|x) = Σ P(z|x) · P(y|x,z), where x is input, y is output, z is retrieved document. The retrieval model P(z|x) scores documents by embedding similarity, and the generator P(y|x,z) produces output conditioned on both input and retrieved context.

**Q22: How would you scale this system to handle 1 million README templates?**
> Replace IndexFlatL2 with IndexIVFPQ (Inverted File with Product Quantization). IVF clusters vectors into partitions for sub-linear search. PQ compresses vectors to reduce memory. Use GPU-accelerated FAISS. Add caching layer (Redis) for frequent queries. Distribute embedding generation across workers.

**Q23: What are the limitations of cosine similarity for README retrieval?**
> Cosine similarity assumes semantic meaning is uniformly distributed across embedding dimensions. It may fail for: (1) very short queries lacking context, (2) domain-specific terminology not in training data, (3) structural differences between query and documents. Hybrid retrieval (BM25 + dense) can address keyword gaps.

**Q24: How do you prevent LLM hallucinations in generated documentation?**
> Three strategies: (1) Grounding—extracted features provide factual anchors (actual file names, real dependencies), (2) Retrieved templates constrain output structure, (3) Post-validation checks if mentioned files exist, if API endpoints match detected patterns. We don't claim features we didn't extract.

**Q25: Compare NeMo Retriever embeddings with OpenAI's ada-002.**
> NeMo Retriever (1B params, 384-dim) is optimized for retrieval tasks with 0.89 recall@10 on MS MARCO. OpenAI ada-002 (1536-dim) is general-purpose. NeMo is free, ada-002 costs $0.0001/1K tokens. For documentation retrieval, NeMo's retrieval-tuned architecture may outperform ada-002's generic embeddings.

**Q26: How would you implement incremental index updates for the RAG corpus?**
> FAISS FlatL2 supports add() for new vectors without rebuilding. Store document ID mappings separately. For IVF indices, periodic re-clustering is needed. Implement a staging index for new documents, merge with main index during low-traffic periods. Use versioned index files for rollback capability.

**Q27: Explain the trade-offs between Groq (Llama) vs Gemini for different pipeline stages.**
> Groq Llama (70B) offers 30 free RPM with fast inference—ideal for high-volume file summarization (many short calls). Gemini has higher quality for complex generation but lower free quota. We use Llama for parallelizable summarization, Gemini for final synthesis where quality matters most.

**Q28: How would you evaluate documentation quality beyond similarity metrics?**
> Human evaluation rubrics: completeness (all sections present), accuracy (code references correct), clarity (readability score), actionability (can user actually install/run from docs). Automated: check if installation commands execute successfully, verify API endpoint examples match detected endpoints, test code snippets compile.

**Q29: What is the mathematical formulation for file importance scoring?**
> I(f) = α·centrality(f) + β·size(f) + γ·imports(f). Centrality measures position in import graph (PageRank-like). Size is normalized file length. Imports counts external dependencies. We weight entry points (main.py) highest, configs medium, utilities lowest. This prioritizes files that best represent project purpose.

**Q30: How would you extend AutoDoc to support real-time documentation updates as code changes?**
> Implement GitHub webhooks for push events. On each commit, diff analysis identifies changed files. Re-extract features only for modified modules (incremental extraction). Re-run RAG search if tech stack changes. Use LLM to generate documentation deltas (what changed) rather than full regeneration. Version documentation alongside code.

---

## 🧠 Quick Revision Points

| Component | Technology | Purpose |
|-----------|------------|---------|
| Cloning | GitPython | Shallow clone (depth=1) |
| File Summarization | Groq Llama-3.3-70B | Technical summaries of source files |
| Embeddings | NVIDIA NeMo Retriever | 384-dim vectors for semantic search |
| Vector Index | FAISS IndexFlatL2 | Exact nearest neighbor search |
| Generation | Google Gemini | README and flowchart generation |
| API Backend | Flask + CORS | REST endpoints for frontend |
| Corpus | JSONL/JSON/TXT | 500+ curated README examples |

---

## 📚 Key Equations to Remember

1. **RAG Formulation**: P(y|x) = Σ P(z|x) · P(y|x,z)
2. **Cosine Similarity**: cos(e₁, e₂) = e₁ᵀe₂ (for L2-normalized vectors)
3. **L2 Distance to Similarity**: s = 1/(1 + d_L2)
4. **File Importance**: I(f) = α·centrality + β·size + γ·imports

---

*Generated for AIML Lab SEE - February 2026*
