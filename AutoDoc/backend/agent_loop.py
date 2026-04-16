"""
Agent Loop — Orchestration helpers for the A2A README pipeline.

This module provides the Generator (Agent 1) functions:
  - generate_initial_readme: Extract repo + generate first README via Gemini
  - revise_readme: Take feedback from Agent 2 and regenerate via Gemini

Architecture:
  - These are MCP-compatible tool functions
  - They reuse existing repo_extractor.py and gemini_llm.py
  - Called via /api/a2a/start and /api/a2a/revise endpoints
"""

import json
from pathlib import Path
from datetime import datetime


def generate_initial_readme(repo_url: str, output_dir: str) -> dict:
    """
    Agent 1 — Phase A: Extract repository and generate initial README.

    This function:
    1. Clones and analyzes the repo using repo_extractor
    2. Generates a README using Gemini LLM
    3. Returns features + README + a human-readable agent message

    Args:
        repo_url: GitHub repository URL
        output_dir: Directory to save extracted features JSON

    Returns:
        dict with keys:
            features (dict): Extracted repository features
            readme (str): Generated README markdown
            agent1_message (str): Human-readable status message
            output_file (str): Filename of saved features JSON
    """
    from repo_extractor import extract_repo_features
    from gemini_llm import generate_readme

    # Extract features
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    repo_name = repo_url.rstrip('/').rstrip('.git').split('/')[-1]
    output_filename = f"{repo_name}_{timestamp}.json"
    output_path = str(Path(output_dir) / output_filename)

    print(f"[Agent 1] Extracting features from {repo_url}...")
    features = extract_repo_features(
        repo_url=repo_url,
        output_path=output_path,
        keep_repo=False
    )

    # Generate README using Gemini
    print(f"[Agent 1] Generating README with Gemini...")
    readme = generate_readme(features, [])  # No RAG examples for A2A mode

    # Build agent message
    tech = ", ".join(features.get("tech_stack", [])[:5]) or "Unknown"
    files_count = features.get("project_observations", {}).get("total_files", 0)

    agent_msg = (
        f"🔍 **Repository analyzed:** `{repo_name}`\n\n"
        f"📦 **Tech Stack:** {tech}\n"
        f"📁 **Files:** {files_count}\n\n"
        f"📝 I've generated the initial README based on the repository structure. "
        f"Scroll down to see the generated documentation."
    )

    return {
        "features": features,
        "readme": readme,
        "agent1_message": agent_msg,
        "output_file": output_filename
    }


def revise_readme(features: dict, old_readme: str, issues: list, suggestions: list) -> dict:
    """
    Agent 1 — Phase C: Revise README based on Agent 2's feedback.

    This function:
    1. Takes the previous README and the reviewer's feedback
    2. Asks Gemini to fix specific issues
    3. Returns the revised README + agent message

    Args:
        features: Previously extracted repository features
        old_readme: The README that was rejected
        issues: List of issues from Agent 2
        suggestions: List of suggestions from Agent 2

    Returns:
        dict with keys:
            readme (str): Revised README markdown
            agent1_message (str): Human-readable status message
    """
    from gemini_llm import get_gemini_client, clean_markdown_response
    from google.genai import types

    client = get_gemini_client()

    # Build compact feedback string
    feedback = ""
    if issues:
        feedback += "ISSUES:\n" + "\n".join(f"- {i}" for i in issues) + "\n"
    if suggestions:
        feedback += "SUGGESTIONS:\n" + "\n".join(f"- {s}" for s in suggestions)

    # Token-optimized revision prompt
    tech_stack = ", ".join(features.get("tech_stack", [])[:5])
    repo_name = features.get("package_data", {}).get("name", "Project")

    prompt = f"""Fix this README for {repo_name} ({tech_stack}). Address ALL feedback below.

FEEDBACK FROM REVIEWER:
{feedback}

CURRENT README:
{old_readme[:5000]}

Return the COMPLETE fixed README.md. Do not wrap in code fences."""

    try:
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
            config=types.GenerateContentConfig(
                max_output_tokens=4000,
                temperature=0.5,
            )
        )

        revised = clean_markdown_response(response.text)

        agent_msg = (
            f"🔧 **README Revised** — I've addressed the reviewer's feedback:\n\n"
            + "\n".join(f"  ✔ Fixed: {i}" for i in issues[:3])
            + ("\n  ..." if len(issues) > 3 else "")
            + "\n\n📝 Scroll down to see the updated README."
        )

        return {
            "readme": revised,
            "agent1_message": agent_msg
        }

    except Exception as e:
        print(f"[ERROR] Agent 1 revision error: {e}")
        return {
            "readme": old_readme,
            "agent1_message": f"⚠️ **Revision failed:** {str(e)}. Keeping previous version."
        }
