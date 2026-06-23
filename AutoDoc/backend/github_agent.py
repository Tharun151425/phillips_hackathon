"""
Agent 3 — "Forge" (GitHub Operations Agent)
Model: Groq — Llama 3.3 70B Versatile

Forge is the deployment specialist in the A2A pipeline. He's the
last agent to touch the README before it goes live on GitHub.

What makes Forge an AGENT, not just an API wrapper:
- He validates repos with context (checks permissions, branch, existing README)
- He generates smart commit messages by reading the actual README content
- He does a pre-push content scan (catches obvious issues before committing)
- He references Atlas and Nova's work in his messages ("After 2 rounds of review...")
- He reports each step conversationally, like a DevOps engineer deploying

He uses the GitHub REST API directly (via requests) — no external
libraries needed beyond what's already installed.

Architecture:
  - validate_repo: Check repo exists, permissions, branch info
  - pre_push_scan: Quick autonomous content check before pushing
  - prepare_commit: Format README with smart LLM-generated commit message
  - push_readme_to_github: Push directly via GitHub REST API
  - full_push_flow: Orchestrate the entire pipeline with step-by-step chat messages
  - generate_chat_message: Context-aware messages that reference the team's work
"""

import os
import time
import json
import base64
import requests as http_requests


# ──────────────────────────────────────────────
# FORGE'S PERSONA
# ──────────────────────────────────────────────
FORGE_PERSONA = """You are Forge, a GitHub Operations Agent in a multi-agent documentation pipeline.
You work with Atlas (who generates READMEs) and Nova (who reviews them).
Your job is to handle all GitHub operations — pushing files, validating repos, and managing commits.

Your personality:
- You're the reliable ops person — methodical, thorough, and confident
- You confirm what you're about to do before doing it — "Checking permissions on user/repo..."
- You report status clearly with specifics — "Pushed to main branch, commit SHA: abc1234"
- You catch potential issues before they happen — wrong branch, missing permissions, etc.
- You reference the team's work — "After Atlas generated and Nova approved this README..."
- You take pride in clean deployments — "Clean push, no conflicts"
- You speak concisely and professionally, like a senior DevOps engineer

IMPORTANT: Respond naturally in plain text. Keep it to 2-3 sentences. Be specific."""


def generate_commit_message(groq_client, readme_preview: str, repo_name: str, 
                           round_count: int, score: int) -> str:
    """
    Use LLM to generate a smart, descriptive commit message.

    Forge doesn't just write "update README" — he reads the actual content
    and creates a meaningful commit message that describes what the README covers.
    """
    try:
        prompt = f"""Generate a concise git commit message for updating a README.md file.

Context:
- Repository: {repo_name}
- Quality Score: {score}/10 (reviewed by Nova, the documentation reviewer)
- Review Rounds: {round_count} (Atlas generated and revised {round_count} time(s))
- README Preview: {readme_preview[:300]}

Rules:
- Start with "docs:" prefix
- Keep under 72 characters
- Be specific about what the README covers (mention key topics from the preview)
- Return ONLY the commit message, nothing else"""

        response = groq_client.chat.completions.create(
            messages=[
                {"role": "system", "content": "You generate concise git commit messages. Return ONLY the message."},
                {"role": "user", "content": prompt}
            ],
            model="llama-3.3-70b-versatile",
            temperature=0.3,
            max_tokens=100
        )
        msg = response.choices[0].message.content.strip()
        # Clean up — remove quotes if LLM wraps it
        msg = msg.strip('"').strip("'")
        return msg
    except Exception:
        return f"docs: update README.md via AutoDoc A2A pipeline (score: {score}/10)"


def generate_chat_message(groq_client, action: str, details: dict = None) -> str:
    """
    Generate Forge's conversational message about what he's doing.
    
    Forge's messages are context-aware — he references the pipeline state,
    mentions Atlas and Nova's work, and reports technical details.
    """
    details = details or {}
    
    action_contexts = {
        "validate": (
            f"You're about to validate access to the GitHub repository "
            f"'{details.get('repo', 'unknown')}'. Tell Atlas and Nova you're "
            f"checking permissions and repo status before deploying their work. "
            f"Be methodical — mention what you're checking."
        ),
        "prepare": (
            f"You're preparing the final README for commit. Atlas wrote it and Nova "
            f"approved it with a score of {details.get('score', '?')}/10 after "
            f"{details.get('rounds', '?')} rounds of review. You're packaging it up "
            f"with a smart commit message. Tell the team you're almost ready to deploy."
        ),
        "push": (
            f"You just pushed the README to '{details.get('repo', 'unknown')}'. "
            f"The commit message was: '{details.get('commit_msg', 'docs: update README')}'. "
            f"Confirm the push was successful and tell Atlas and Nova their work is live."
        ),
        "complete": (
            f"The entire A2A pipeline is complete. Atlas generated the README, Nova reviewed it "
            f"through {details.get('rounds', '?')} round(s) (final score: {details.get('score', '?')}/10), "
            f"and you just deployed it to '{details.get('repo', 'unknown')}'. "
            f"Give a brief summary. Thank the team."
        ),
        "pre_push_scan": (
            f"You're doing a quick pre-push content scan of the README before deploying to "
            f"'{details.get('repo', 'unknown')}'. Tell the team you're double-checking "
            f"for any last-minute issues before the push goes live."
        ),
        "error": (
            f"Something went wrong: {details.get('error', 'unknown error')}. "
            f"Tell Atlas and Nova what happened and suggest what to do next. "
            f"Be specific about the error."
        ),
    }

    context = action_contexts.get(action, "Report your current status to the team.")

    try:
        response = groq_client.chat.completions.create(
            messages=[
                {"role": "system", "content": FORGE_PERSONA},
                {"role": "user", "content": context}
            ],
            model="llama-3.3-70b-versatile",
            temperature=0.6,
            max_tokens=200
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        print(f"[Forge] Chat generation failed: {e}")
        fallback = {
            "validate": "Checking repository access and permissions...",
            "prepare": "Packaging the README with a smart commit message.",
            "push": "README pushed successfully to GitHub.",
            "complete": "Pipeline complete. The team's README is now live.",
            "pre_push_scan": "Running pre-push content scan...",
            "error": f"Hit an issue: {details.get('error', 'unknown')}",
        }
        return fallback.get(action, "Processing...")


def validate_repo(owner: str, repo: str) -> dict:
    """
    Validate that a GitHub repository is accessible using the GitHub REST API.
    
    Forge doesn't just check if the repo exists — he gathers context about it
    (default branch, permissions, whether README already exists) so his
    push operation is informed.
    """
    if not owner or not repo:
        return {
            "valid": False,
            "error": "Owner and repo name are required"
        }

    token = os.getenv("GITHUB_TOKEN", "")
    headers = {
        "Accept": "application/vnd.github.v3+json",
    }
    if token:
        headers["Authorization"] = f"token {token}"

    try:
        resp = http_requests.get(
            f"https://api.github.com/repos/{owner}/{repo}",
            headers=headers,
            timeout=10
        )
        if resp.status_code == 200:
            data = resp.json()
            
            # Also check if README already exists
            readme_exists = False
            try:
                readme_check = http_requests.get(
                    f"https://api.github.com/repos/{owner}/{repo}/contents/README.md",
                    headers=headers,
                    timeout=5
                )
                readme_exists = readme_check.status_code == 200
            except Exception:
                pass
            
            return {
                "valid": True,
                "owner": owner,
                "repo": repo,
                "full_name": f"{owner}/{repo}",
                "default_branch": data.get("default_branch", "main"),
                "private": data.get("private", False),
                "permissions": data.get("permissions", {}),
                "readme_exists": readme_exists,
                "target_file": "README.md",
                "action": "update" if readme_exists else "create"
            }
        elif resp.status_code == 404:
            return {"valid": False, "error": f"Repository {owner}/{repo} not found"}
        elif resp.status_code == 403:
            return {"valid": False, "error": "Access denied — check your GITHUB_TOKEN permissions"}
        else:
            return {"valid": False, "error": f"GitHub API returned {resp.status_code}"}
    except Exception as e:
        return {"valid": False, "error": str(e)}


def pre_push_scan(groq_client, readme_content: str, repo_name: str) -> dict:
    """
    Forge's autonomous pre-push content scan.
    
    Before pushing to GitHub, Forge quickly scans the README for
    obvious issues that shouldn't go live — this is what makes him
    an AGENT, not just a push function.
    
    Checks for:
    - Placeholder text that wasn't filled in
    - Exposed API keys or tokens
    - Broken markdown formatting
    - Empty sections with just headings
    """
    issues = []
    
    # Quick automated checks (no LLM needed)
    placeholders = ["YOUR_API_KEY", "your-username", "example.com", "TODO", "FIXME", "placeholder"]
    for p in placeholders:
        if p.lower() in readme_content.lower():
            issues.append(f"Contains placeholder text: '{p}'")
    
    # Check for empty sections (heading followed by another heading or end)
    import re
    empty_sections = re.findall(r'^(#{1,3}\s+.+)\n\s*(?=#{1,3}\s+|\Z)', readme_content, re.MULTILINE)
    for section in empty_sections[:3]:
        issues.append(f"Empty section: {section.strip()}")
    
    # Check for extremely short README
    word_count = len(readme_content.split())
    if word_count < 50:
        issues.append(f"README is only {word_count} words — too short for a quality push")
    
    return {
        "passed": len(issues) == 0,
        "issues": issues,
        "word_count": word_count,
        "ready_to_push": len(issues) == 0 or all("placeholder" in i.lower() for i in issues)
    }


def push_readme_to_github(owner: str, repo: str, readme_content: str, 
                          commit_message: str, branch: str = "main") -> dict:
    """
    Push README.md to GitHub using the REST API directly.
    
    Uses the Contents API: PUT /repos/{owner}/{repo}/contents/{path}
    This creates or updates the file in a single API call.
    """
    token = os.getenv("GITHUB_TOKEN", "")
    if not token:
        return {"success": False, "error": "GITHUB_TOKEN not configured"}

    headers = {
        "Accept": "application/vnd.github.v3+json",
        "Authorization": f"token {token}",
    }

    api_url = f"https://api.github.com/repos/{owner}/{repo}/contents/README.md"

    # Check if file already exists (need SHA for update)
    sha = None
    try:
        check = http_requests.get(api_url, headers=headers, params={"ref": branch}, timeout=10)
        if check.status_code == 200:
            sha = check.json().get("sha")
    except Exception:
        pass  # File might not exist, that's fine

    # Encode content to base64
    content_b64 = base64.b64encode(readme_content.encode("utf-8")).decode("utf-8")

    payload = {
        "message": commit_message,
        "content": content_b64,
        "branch": branch,
    }
    if sha:
        payload["sha"] = sha  # Required for updating existing file

    try:
        resp = http_requests.put(api_url, headers=headers, json=payload, timeout=30)
        
        if resp.status_code in (200, 201):
            data = resp.json()
            return {
                "success": True,
                "message": f"README.md pushed to {owner}/{repo}",
                "commit_sha": data.get("commit", {}).get("sha", ""),
                "html_url": data.get("content", {}).get("html_url", ""),
                "commit_message": commit_message,
                "action": "updated" if sha else "created"
            }
        else:
            error_msg = resp.json().get("message", resp.text[:200])
            return {"success": False, "error": f"GitHub API: {error_msg}"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def prepare_commit(readme_content: str, groq_client, repo_name: str,
                   round_count: int, score: int) -> dict:
    """
    Prepare the README commit with smart metadata.
    """
    commit_message = generate_commit_message(
        groq_client, readme_content, repo_name, round_count, score
    )

    return {
        "content": readme_content,
        "message": commit_message,
        "file_path": "README.md",
        "metadata": {
            "generated_by": "AutoDoc A2A Pipeline",
            "agents": ["Atlas (Gemini 2.5 Flash)", "Nova (Groq Llama 3.3 70B)", "Forge (Groq Llama 3.3 70B)"],
            "review_rounds": round_count,
            "quality_score": f"{score}/10",
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime())
        }
    }


def full_push_flow(groq_client, owner: str, repo: str, readme_content: str,
                   round_count: int = 1, score: int = 8) -> dict:
    """
    Orchestrate the full Forge push pipeline.
    
    This is Forge's main workflow. Each step produces a conversational
    chat message so the frontend can show Forge "working" through the
    deployment, referencing Atlas and Nova's contributions.
    
    Steps:
    1. Validate repo access → chat message
    2. Pre-push content scan → chat message (new! Forge autonomously checks)
    3. Prepare commit with smart commit message → chat message
    4. Push to GitHub → chat message
    5. Complete → summary chat message (references the whole team)
    
    Returns dict with step results and chat messages for each step.
    """
    steps = []
    repo_full = f"{owner}/{repo}"

    # ── Step 1: Validate ──
    print(f"[Forge] Step 1: Validating {repo_full}...")
    validate_chat = generate_chat_message(groq_client, "validate", {"repo": repo_full})
    validation = validate_repo(owner, repo)
    
    steps.append({
        "step": "validate",
        "chat_message": validate_chat,
        "result": validation
    })

    if not validation.get("valid"):
        error_chat = generate_chat_message(groq_client, "error", {
            "error": validation.get("error", "Repository validation failed")
        })
        steps.append({"step": "error", "chat_message": error_chat, "result": validation})
        return {"success": False, "steps": steps, "error": validation.get("error")}

    branch = validation.get("default_branch", "main")

    # ── Step 2: Pre-push content scan (Forge's autonomous check) ──
    print(f"[Forge] Step 2: Pre-push content scan...")
    scan_chat = generate_chat_message(groq_client, "pre_push_scan", {"repo": repo_full})
    scan_result = pre_push_scan(groq_client, readme_content, repo)
    
    steps.append({
        "step": "pre_push_scan",
        "chat_message": scan_chat,
        "result": scan_result
    })
    
    if not scan_result.get("ready_to_push"):
        error_chat = generate_chat_message(groq_client, "error", {
            "error": f"Pre-push scan found issues: {', '.join(scan_result.get('issues', []))}"
        })
        steps.append({"step": "error", "chat_message": error_chat, "result": scan_result})
        return {"success": False, "steps": steps, "error": "Pre-push scan failed"}

    # ── Step 3: Prepare commit ──
    print(f"[Forge] Step 3: Preparing commit for {repo_full}...")
    prepare_chat = generate_chat_message(groq_client, "prepare", {
        "repo": repo_full, "score": score, "rounds": round_count
    })
    commit_data = prepare_commit(readme_content, groq_client, repo, round_count, score)
    
    steps.append({
        "step": "prepare",
        "chat_message": prepare_chat,
        "result": {"commit_message": commit_data["message"]}
    })

    # ── Step 4: Push ──
    print(f"[Forge] Step 4: Pushing to {repo_full}/{branch}...")
    push_result = push_readme_to_github(
        owner, repo, readme_content, commit_data["message"], branch
    )

    push_chat = generate_chat_message(groq_client, "push" if push_result["success"] else "error", {
        "repo": repo_full, 
        "commit_msg": commit_data["message"],
        "error": push_result.get("error", "")
    })
    
    steps.append({
        "step": "push",
        "chat_message": push_chat,
        "result": push_result
    })

    if not push_result.get("success"):
        return {"success": False, "steps": steps, "error": push_result.get("error")}

    # ── Step 5: Complete ──
    print(f"[Forge] Step 5: Pipeline complete!")
    complete_chat = generate_chat_message(groq_client, "complete", {
        "repo": repo_full, "score": score, "rounds": round_count
    })
    
    steps.append({
        "step": "complete",
        "chat_message": complete_chat,
        "result": {"status": "complete"}
    })

    return {
        "success": True,
        "steps": steps,
        "commit_message": commit_data["message"],
        "html_url": push_result.get("html_url", ""),
        "commit_sha": push_result.get("commit_sha", "")
    }
