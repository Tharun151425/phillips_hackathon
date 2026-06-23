# Fix Windows cp1252 encoding for emoji in print statements
import sys
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
if sys.stderr.encoding != 'utf-8':
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

from flask import Flask, jsonify, request
from flask_cors import CORS
import os
import json
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq

# Load environment variables
load_dotenv()

from repo_extractor import extract_repo_features
from readme_service import edit_readme_section

# Initialize Groq client
groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# Lazy imports for RAG and Gemini (to handle missing dependencies gracefully)
rag_search = None
gemini_llm = None

def get_rag_module():
    """Lazy load RAG module."""
    global rag_search
    if rag_search is None:
        try:
            from rag_search import search_similar_readmes, get_rag_engine
            rag_search = {
                'search': search_similar_readmes,
                'engine': get_rag_engine
            }
        except ImportError as e:
            print(f"⚠️  RAG module not available: {e}")
            return None
    return rag_search

def get_gemini_module():
    """Lazy load Gemini module."""
    global gemini_llm
    if gemini_llm is None:
        try:
            from gemini_llm import generate_complete_documentation, generate_readme, generate_flowcharts
            gemini_llm = {
                'generate_complete': generate_complete_documentation,
                'generate_readme': generate_readme,
                'generate_flowcharts': generate_flowcharts
            }
        except ImportError as e:
            print(f"⚠️  Gemini module not available: {e}")
            return None
    return gemini_llm

app = Flask(__name__)
CORS(app)  # Enable CORS for frontend communication

# Create output directory for storing extracted JSONs
OUTPUT_DIR = Path(__file__).parent / "extracted_repos"
OUTPUT_DIR.mkdir(exist_ok=True)

@app.route('/healthy', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'message': 'Backend is running successfully'
    }), 200


@app.route('/edit-selection', methods=['POST'])
def edit_selection():
    """
    Edit a selected section of the README using Groq LLM.
    Expects JSON: {
        "full_readme": "...",
        "highlighted_text": "...",
        "start_index": 123,
        "instruction": "Make it more concise"
    }
    Returns: JSON with updated_readme
    """
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['full_readme', 'highlighted_text', 'start_index', 'instruction']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        full_readme = data['full_readme']
        highlighted_text = data['highlighted_text']
        start_index = data['start_index']
        instruction = data['instruction']
        
        # Call the readme service
        updated_readme = edit_readme_section(
            groq_client=groq_client,
            full_readme=full_readme,
            highlighted_text=highlighted_text,
            start_index=start_index,
            instruction=instruction
        )
        
        return jsonify({
            'success': True,
            'updated_readme': updated_readme
        }), 200
        
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        print(f"Error in edit_selection: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/extract-repo', methods=['POST'])
def extract_repo():
    """
    Extract repository features from a GitHub URL.
    Expects JSON: {"repo_url": "https://github.com/user/repo"}
    Returns: JSON with extracted features
    """
    try:
        # Get repo URL from request
        data = request.get_json()
        if not data or 'repo_url' not in data:
            return jsonify({
                'error': 'Missing repo_url in request body'
            }), 400
        
        repo_url = data['repo_url'].strip()
        if not repo_url:
            return jsonify({
                'error': 'repo_url cannot be empty'
            }), 400
        
        print(f"📡 Received request to extract: {repo_url}")
        
        # Generate output filename with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        repo_name = repo_url.rstrip('/').rstrip('.git').split('/')[-1]
        output_filename = f"{repo_name}_{timestamp}.json"
        output_path = OUTPUT_DIR / output_filename
        
        # Extract features
        print(f"🔄 Starting extraction...")
        features = extract_repo_features(
            repo_url=repo_url,
            output_path=str(output_path),
            keep_repo=False  # Clean up cloned repo after extraction
        )
        
        print(f"✅ Extraction complete! Saved to: {output_path}")
        
        # Return the features along with the saved file path
        return jsonify({
            'success': True,
            'message': 'Repository extracted successfully',
            'output_file': output_filename,
            'data': features
        }), 200
        
    except Exception as e:
        print(f"❌ Error during extraction: {str(e)}")
        return jsonify({
            'error': f'Extraction failed: {str(e)}'
        }), 500

@app.route('/api/get-extracted/<filename>', methods=['GET'])
def get_extracted_file(filename):
    """
    Retrieve a previously extracted JSON file.
    """
    try:
        file_path = OUTPUT_DIR / filename
        if not file_path.exists():
            return jsonify({
                'error': 'File not found'
            }), 404
        
        import json
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        return jsonify({
            'success': True,
            'data': data
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': f'Failed to read file: {str(e)}'
        }), 500


@app.route('/api/generate-docs', methods=['POST'])
def generate_documentation():
    """
    Complete pipeline: Extract repo features -> RAG search -> Generate README & Flowcharts
    
    Expects JSON: {"repo_url": "https://github.com/user/repo"}
    
    Returns: JSON with:
        - extracted_features: Raw extracted features from the repo
        - similar_readmes: Relevant README templates found via RAG
        - generated_readme: AI-generated README markdown
        - flowcharts: List of Mermaid flowchart code strings
    """
    try:
        # Get repo URL from request
        data = request.get_json()
        if not data or 'repo_url' not in data:
            return jsonify({
                'error': 'Missing repo_url in request body'
            }), 400
        
        repo_url = data['repo_url'].strip()
        if not repo_url:
            return jsonify({
                'error': 'repo_url cannot be empty'
            }), 400
        
        print(f"\n{'='*60}")
        print(f"🚀 Starting Documentation Generation Pipeline")
        print(f"📡 Repository: {repo_url}")
        print(f"{'='*60}\n")
        
        # Step 1: Extract repository features
        print("📦 Step 1: Extracting repository features...")
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        repo_name = repo_url.rstrip('/').rstrip('.git').split('/')[-1]
        output_filename = f"{repo_name}_{timestamp}.json"
        output_path = OUTPUT_DIR / output_filename
        
        features = extract_repo_features(
            repo_url=repo_url,
            output_path=str(output_path),
            keep_repo=False
        )
        print(f"✅ Features extracted and saved to: {output_filename}")
        
        # Step 2: RAG Search for similar READMEs
        print("\n🔍 Step 2: Searching for similar README templates (RAG)...")
        similar_readmes = []
        rag = get_rag_module()
        
        if rag:
            try:
                similar_readmes = rag['search'](features, top_k=3)
                print(f"✅ Found {len(similar_readmes)} similar README templates")
                
                # Print summary of found documents
                for i, readme in enumerate(similar_readmes, 1):
                    score = readme.get('similarity_score', 0)
                    title = readme.get('title', readme.get('source', 'Unknown'))
                    print(f"   {i}. {title} (similarity: {score:.3f})")
            except Exception as e:
                print(f"⚠️  RAG search failed: {e}")
                similar_readmes = []
        else:
            print("⚠️  RAG module not available, proceeding without similar examples")
        
        # Step 3: Generate README and Flowcharts with Gemini
        print("\n🤖 Step 3: Generating documentation with Gemini LLM...")
        generated_readme = ""
        flowcharts = []
        
        gemini = get_gemini_module()
        if gemini:
            try:
                generated_readme, flowcharts = gemini['generate_complete'](features, similar_readmes)
                print(f"✅ Generated README ({len(generated_readme)} chars)")
                print(f"✅ Generated {len(flowcharts)} flowchart(s)")
            except Exception as e:
                print(f"⚠️  Gemini generation failed: {e}")
                generated_readme = f"# {repo_name}\n\nDocumentation generation failed. Please check your GEMINI_API_KEY."
                flowcharts = []
        else:
            print("⚠️  Gemini module not available")
            generated_readme = f"# {repo_name}\n\nGemini LLM not configured. Please set GEMINI_API_KEY."
        
        # Prepare similar READMEs for response (already formatted from RAG)
        similar_readmes_response = []
        for readme in similar_readmes:
            similar_readmes_response.append({
                'title': readme.get('title', readme.get('source', 'Unknown')),
                'source': readme.get('source', ''),
                'repo_url': readme.get('repo_url', ''),
                'similarity_score': readme.get('similarity_score', 0),
                'content_preview': readme.get('content_preview', '')
            })
        
        print(f"\n{'='*60}")
        print(f"✅ Pipeline Complete!")
        print(f"{'='*60}\n")
        
        return jsonify({
            'success': True,
            'message': 'Documentation generated successfully',
            'output_file': output_filename,
            'data': {
                'extracted_features': features,
                'similar_readmes': similar_readmes_response,
                'generated_readme': generated_readme,
                'flowcharts': flowcharts
            }
        }), 200
        
    except Exception as e:
        print(f"❌ Pipeline error: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'error': f'Documentation generation failed: {str(e)}'
        }), 500


@app.route('/api/search-readmes', methods=['POST'])
def search_readmes():
    """
    Search for similar README templates using RAG.
    
    Expects JSON: {"query": "search query"} or {"features": {...extracted features...}}
    
    Returns: List of similar README documents with similarity scores
    """
    try:
        data = request.get_json()
        if not data:
            return jsonify({
                'error': 'Missing request body'
            }), 400
        
        rag = get_rag_module()
        if not rag:
            return jsonify({
                'error': 'RAG search engine not available'
            }), 503
        
        top_k = data.get('top_k', 5)
        
        if 'query' in data:
            # Direct query search
            engine = rag['engine']()
            results = engine.search(data['query'], top_k=top_k)
        elif 'features' in data:
            # Feature-based search
            results = rag['search'](data['features'], top_k=top_k)
        else:
            return jsonify({
                'error': 'Missing query or features in request body'
            }), 400
        
        # Format results for response
        formatted_results = []
        for result in results:
            formatted_results.append({
                'title': result.get('title', result.get('source', 'Unknown')),
                'source': result.get('source', ''),
                'repo_url': result.get('repo_url', ''),
                'similarity_score': result.get('similarity_score', 0),
                'content': result.get('content', '')
            })
        
        return jsonify({
            'success': True,
            'results': formatted_results,
            'count': len(formatted_results)
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': f'Search failed: {str(e)}'
        }), 500


@app.route('/api/generate-readme', methods=['POST'])
def generate_readme_only():
    """
    Generate README only from pre-extracted features.
    
    Expects JSON: {"features": {...}, "similar_readmes": [...] (optional)}
    """
    try:
        data = request.get_json()
        if not data or 'features' not in data:
            return jsonify({
                'error': 'Missing features in request body'
            }), 400
        
        gemini = get_gemini_module()
        if not gemini:
            return jsonify({
                'error': 'Gemini LLM not available. Check GEMINI_API_KEY.'
            }), 503
        
        features = data['features']
        similar_readmes = data.get('similar_readmes', [])
        
        readme = gemini['generate_readme'](features, similar_readmes)
        
        return jsonify({
            'success': True,
            'readme': readme
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': f'README generation failed: {str(e)}'
        }), 500


@app.route('/api/generate-flowcharts', methods=['POST'])
def generate_flowcharts_only():
    """
    Generate flowcharts only from pre-extracted features.
    
    Expects JSON: {"features": {...}}
    """
    try:
        data = request.get_json()
        if not data or 'features' not in data:
            return jsonify({
                'error': 'Missing features in request body'
            }), 400
        
        gemini = get_gemini_module()
        if not gemini:
            return jsonify({
                'error': 'Gemini LLM not available. Check GEMINI_API_KEY.'
            }), 503
        
        features = data['features']
        flowcharts = gemini['generate_flowcharts'](features)
        
        return jsonify({
            'success': True,
            'flowcharts': flowcharts
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': f'Flowchart generation failed: {str(e)}'
        }), 500

# ──────────────────────────────────────────────
# A2A (Agent-to-Agent) Endpoints
# ──────────────────────────────────────────────

@app.route('/api/a2a/start', methods=['POST'])
def a2a_start():
    """
    A2A Step 1: Agent 1 (Gemini) — Extract repo and generate initial README.
    
    This is an MCP-compatible tool endpoint. It triggers the Generator agent
    to analyze a GitHub repository and produce the first draft README.
    
    Expects JSON: {"repo_url": "https://github.com/user/repo"}
    Returns: {features, readme, agent1_message, output_file}
    """
    try:
        data = request.get_json()
        if not data or 'repo_url' not in data:
            return jsonify({'error': 'Missing repo_url'}), 400

        repo_url = data['repo_url'].strip()
        if not repo_url:
            return jsonify({'error': 'repo_url cannot be empty'}), 400

        print(f"\n{'='*60}")
        print(f"[A2A] START - Agent 1 (Gemini) generating README")
        print(f"[A2A] Repository: {repo_url}")
        print(f"{'='*60}\n")

        from agent_loop import generate_initial_readme
        result = generate_initial_readme(repo_url, str(OUTPUT_DIR))

        return jsonify({
            'success': True,
            **result
        }), 200

    except Exception as e:
        print(f"[ERROR] A2A start error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': f'Agent 1 failed: {str(e)}'}), 500


@app.route('/api/a2a/review', methods=['POST'])
def a2a_review():
    """
    A2A Step 2: Agent 2 (Groq) — Review the README against strict rubric.
    
    This is an MCP-compatible tool endpoint. It triggers the Reviewer agent
    to evaluate a README using ACM/IEEE-inspired documentation standards.
    
    Expects JSON: {"readme": "...markdown content..."}
    Returns: {total_score, breakdown, issues, suggestions, status, agent2_message}
    """
    try:
        data = request.get_json()
        if not data or 'readme' not in data:
            return jsonify({'error': 'Missing readme content'}), 400

        readme = data['readme']
        if not readme.strip():
            return jsonify({'error': 'readme cannot be empty'}), 400

        print(f"\n{'='*60}")
        print(f"[A2A] REVIEW - Agent 2 (Groq) evaluating README")
        print(f"[A2A] README length: {len(readme)} chars")
        print(f"{'='*60}\n")

        from evaluator_agent import evaluate_readme
        result = evaluate_readme(groq_client, readme)

        print(f"[A2A] Score: {result['total_score']}/10 | Status: {result['status']}")

        return jsonify({
            'success': True,
            **result
        }), 200

    except Exception as e:
        print(f"[ERROR] A2A review error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': f'Agent 2 failed: {str(e)}'}), 500


@app.route('/api/a2a/revise', methods=['POST'])
def a2a_revise():
    """
    A2A Step 3: Agent 1 (Gemini) — Revise README based on Agent 2 feedback.
    
    This is an MCP-compatible tool endpoint. It triggers the Generator agent
    to fix issues identified by the Reviewer agent.
    
    Expects JSON: {"features": {...}, "readme": "...", "issues": [...], "suggestions": [...]}
    Returns: {readme, agent1_message}
    """
    try:
        data = request.get_json()
        required = ['features', 'readme', 'issues', 'suggestions']
        for field in required:
            if field not in data:
                return jsonify({'error': f'Missing field: {field}'}), 400

        print(f"\n{'='*60}")
        print(f"[A2A] REVISE - Agent 1 (Gemini) fixing README")
        print(f"[A2A] Issues to fix: {len(data['issues'])}")
        print(f"{'='*60}\n")

        from agent_loop import revise_readme
        result = revise_readme(
            features=data['features'],
            old_readme=data['readme'],
            issues=data['issues'],
            suggestions=data['suggestions'],
            smart_cuts=data.get('smart_cuts', [])
        )

        return jsonify({
            'success': True,
            **result
        }), 200

    except Exception as e:
        print(f"[ERROR] A2A revise error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': f'Agent 1 revision failed: {str(e)}'}), 500


@app.route('/api/a2a/validate-repo', methods=['POST'])
def a2a_validate_repo():
    """
    A2A Agent 3 (Forge) — Validate a GitHub repository is accessible.
    
    Forge checks if the repo exists, confirms permissions, and reports
    back to the team with a conversational message.
    
    Expects JSON: {"owner": "...", "repo": "..."}
    Returns: {valid, chat_message, ...repo details}
    """
    try:
        data = request.get_json()
        if not data or 'owner' not in data or 'repo' not in data:
            return jsonify({'error': 'Missing owner and/or repo'}), 400

        owner = data['owner'].strip()
        repo = data['repo'].strip()

        print(f"\n{'='*60}")
        print(f"[A2A] VALIDATE - Agent 3 (Forge) checking {owner}/{repo}")
        print(f"{'='*60}\n")

        from github_agent import validate_repo, generate_chat_message

        # Forge validates the repo
        validation = validate_repo(owner, repo)
        
        # Forge generates a conversational message about what he found
        chat_msg = generate_chat_message(groq_client, "validate", {
            "repo": f"{owner}/{repo}"
        })

        return jsonify({
            'success': True,
            'chat_message': chat_msg,
            **validation
        }), 200

    except Exception as e:
        print(f"[ERROR] A2A validate error: {e}")
        return jsonify({'error': f'Agent 3 validation failed: {str(e)}'}), 500


@app.route('/api/a2a/push', methods=['POST'])
def a2a_push():
    """
    A2A Agent 3 (Forge) — Full push pipeline.
    
    Forge orchestrates: validate → prepare commit → push to GitHub → report.
    Each step produces a conversational chat message so the frontend can
    show Forge "working" in real-time.
    
    Expects JSON: {"owner": "...", "repo": "...", "readme": "...", "rounds": 1, "score": 8}
    Returns: {success, steps[], commit_message, html_url}
    """
    try:
        data = request.get_json()
        required = ['owner', 'repo', 'readme']
        for field in required:
            if field not in data:
                return jsonify({'error': f'Missing field: {field}'}), 400

        owner = data['owner'].strip()
        repo = data['repo'].strip()
        readme = data['readme']
        rounds = data.get('rounds', 1)
        score = data.get('score', 8)

        print(f"\n{'='*60}")
        print(f"[A2A] PUSH - Agent 3 (Forge) deploying to {owner}/{repo}")
        print(f"{'='*60}\n")

        from github_agent import full_push_flow

        result = full_push_flow(
            groq_client=groq_client,
            owner=owner,
            repo=repo,
            readme_content=readme,
            round_count=rounds,
            score=score
        )

        if result['success']:
            print(f"[A2A] Push successful: {result.get('html_url', 'unknown')}")
        else:
            print(f"[A2A] Push failed: {result.get('error', 'unknown')}")

        return jsonify(result), 200 if result['success'] else 500

    except Exception as e:
        print(f"[ERROR] A2A push error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': f'Agent 3 push failed: {str(e)}'}), 500


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080, debug=True)

