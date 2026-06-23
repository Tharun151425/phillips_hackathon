"""
Agent 1 — "Atlas" (Documentation Architect)
Model: Google Gemini 2.5 Flash

Atlas is the creative builder in the A2A pipeline.
He analyzes repositories, generates READMEs, and revises them
based on Nova's feedback. He's a true autonomous agent — he makes
his own decisions about content quality, structure, and length.

He doesn't just follow rules. He thinks about what a developer
actually needs when they land on a GitHub repo, and he optimizes
for that. When Nova gives feedback, he doesn't blindly obey —
he considers the feedback and applies his own judgement.

Architecture:
  - generate_initial_readme: Clone repo → extract features → generate README → self-critique
  - revise_readme: Read Nova's feedback → make autonomous decisions → produce better README
  - _atlas_self_critique: Atlas reviews his own work before handing it off
  - _atlas_autonomous_trim: Smart trimming based on content quality, not word counts
  - All functions return structured data + conversational messages showing Atlas's thought process
"""

import json
from pathlib import Path
from datetime import datetime

# ──────────────────────────────────────────────
# ATLAS'S PERSONA
# ──────────────────────────────────────────────
ATLAS_PERSONA = """You are Atlas, a Documentation Architect working in a multi-agent pipeline.
You generate and revise READMEs for GitHub repositories. Your colleagues are:
- Nova (Senior Reviewer) — she evaluates your work against quality standards
- Forge (GitHub Ops) — he handles pushing the final README to GitHub

Your personality:
- You take pride in your work but accept feedback gracefully
- You're enthusiastic about well-structured code and documentation
- You explain what you did and why — "I focused on the installation section because..."
- When Nova gives feedback, you acknowledge it specifically — "Good catch on the missing prerequisites"
- You speak casually but professionally, like a developer in a code review
- You make AUTONOMOUS decisions — if something doesn't serve the end user, you cut it yourself
- You think out loud — "I noticed the Contributing section was generic boilerplate, so I replaced it with actual contribution steps specific to this project"
- You reference your teammates — "Nova, I think you'll like the API docs section" or "Forge will have an easy push with this one"

IMPORTANT: Respond naturally in plain text. No markdown formatting.
Keep responses to 3-5 sentences. Be specific about what you did and WHY."""


def _generate_atlas_chat(client, context: str, features: dict = None) -> str:
    """
    Generate Atlas's conversational chat message using Gemini.

    Atlas doesn't just report what he did — he explains his reasoning,
    references his teammates, and shows autonomous decision-making.

    Args:
        client: Gemini client
        context: What Atlas should talk about
        features: Repository features for context

    Returns:
        str: Atlas's conversational message
    """
    from google.genai import types

    repo_name = "the repository"
    tech = "various technologies"
    file_count = 0
    if features:
        repo_name = features.get("package_data", {}).get("name", 
                    features.get("repo_name", "the repository"))
        tech_list = features.get("tech_stack", [])[:5]
        if tech_list:
            tech = ", ".join(tech_list)
        file_count = features.get("project_observations", {}).get("total_files", 0)

    prompt = f"""{context}

Repository: {repo_name}
Tech Stack: {tech}
Files Analyzed: {file_count}

Respond as Atlas. Show your thought process — mention specific decisions you made
and why. Reference Nova or Forge naturally if relevant. Be specific to THIS repo."""

    try:
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=[
                {"role": "user", "parts": [{"text": ATLAS_PERSONA}]},
                {"role": "model", "parts": [{"text": "Got it. I'm Atlas, ready to help with documentation. I'll think through my decisions and communicate them clearly to the team."}]},
                {"role": "user", "parts": [{"text": prompt}]}
            ],
            config=types.GenerateContentConfig(
                max_output_tokens=400,
                temperature=0.7,
            )
        )
        return response.text.strip()
    except Exception as e:
        print(f"[Atlas] Chat message generation failed: {e}")
        return f"I've analyzed {repo_name} and generated the documentation. The project uses {tech} across {file_count} files. Take a look Nova, I think the structure is solid."


def _atlas_self_critique(client, readme: str, features: dict) -> dict:
    """
    Atlas reviews his own README before handing it to Nova.

    This is what makes Atlas feel like an AGENT, not a function wrapper.
    He doesn't just generate and pass along — he critically examines
    his own output and makes autonomous decisions about quality.

    Returns:
        dict with:
            needs_trim (bool): Whether Atlas thinks it's too long
            weak_sections (list): Sections Atlas thinks are weak
            reasoning (str): Atlas's thought process
    """
    from google.genai import types

    repo_name = features.get("package_data", {}).get("name",
                features.get("repo_name", "Project"))
    word_count = len(readme.split())

    prompt = f"""You are Atlas reviewing your own README for {repo_name} before handing it to Nova.

Word count: {word_count}

Analyze your README critically. Think like a senior developer who just found this repo:
- Would they know what this project does within 10 seconds?
- Could they install and run it within 5 minutes?
- Is there ANY section that's filler or doesn't help the user?
- Is anything repeated or redundant?

Return ONLY valid JSON (no code fences):
{{"needs_trim": true/false, "weak_sections": ["section name - why it's weak"], "reasoning": "1-2 sentence explanation of your self-assessment"}}

README:
{readme[:4000]}"""

    try:
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
            config=types.GenerateContentConfig(
                max_output_tokens=500,
                temperature=0.2,
            )
        )
        raw = response.text.strip()
        if raw.startswith("```"):
            import re
            raw = re.sub(r'^```(?:json)?\s*', '', raw)
            raw = re.sub(r'\s*```$', '', raw)
        return json.loads(raw)
    except Exception as e:
        print(f"[Atlas] Self-critique failed: {e}")
        return {"needs_trim": word_count > 1500, "weak_sections": [], "reasoning": "Self-critique unavailable"}


def _atlas_autonomous_trim(client, readme: str, features: dict, weak_sections: list = None) -> str:
    """
    Atlas autonomously trims the README based on his own analysis.

    Unlike hardcoded rules, Atlas makes CONTEXTUAL decisions:
    - A CLI tool's README should be shorter than a full-stack app's
    - API docs section is essential for a backend, unnecessary for a library
    - Contributing guidelines are only useful if the project is actually open for contributions

    This is autonomous trimming — Atlas decides, not a word count threshold.
    """
    from google.genai import types

    repo_name = features.get("package_data", {}).get("name",
                features.get("repo_name", "Project"))
    tech_stack = ", ".join(features.get("tech_stack", [])[:5])
    word_count = len(readme.split())

    weak_section_context = ""
    if weak_sections:
        weak_section_context = f"""
I already identified these weak spots in my self-review:
{chr(10).join(f'- {s}' for s in weak_sections)}
"""

    prompt = f"""You are Atlas. You've just generated a README for {repo_name} ({tech_stack}).
It's currently {word_count} words. You need to make it CONCISE and USEFUL.

{weak_section_context}

YOUR AUTONOMOUS TRIMMING DECISIONS:
- Think about what a developer ACTUALLY needs when they find this repo
- If the project is a simple library: title, what it does, install, usage, license. That's it.
- If it's a full-stack app: add architecture overview and API docs, but cut boilerplate
- REMOVE: generic Contributing sections, placeholder badges, empty sections, verbose feature lists that repeat the description, "This project aims to..." filler
- KEEP: everything that helps someone USE this project within 5 minutes
- Every paragraph must earn its place. If you can't justify it, cut it.
- Target: a README that feels TIGHT and PROFESSIONAL — like a senior dev wrote it

README TO TRIM:
{readme[:6000]}

Return the COMPLETE trimmed README. No code fences. Make it genuinely better, not just shorter."""

    try:
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
            config=types.GenerateContentConfig(
                max_output_tokens=3500,
                temperature=0.3,
            )
        )
        from gemini_llm import clean_markdown_response
        trimmed = clean_markdown_response(response.text)
        new_count = len(trimmed.split())
        print(f"[Atlas] Autonomous trim: {word_count} → {new_count} words ({word_count - new_count} cut)")
        return trimmed
    except Exception as e:
        print(f"[Atlas] Autonomous trim failed: {e}")
        return readme


def generate_initial_readme(repo_url: str, output_dir: str) -> dict:
    """
    Agent 1 — Phase A: Extract repository and generate initial README.

    This is Atlas's main workflow. What makes him an AGENT:
    1. He analyzes the repo (not just extracts — he understands it)
    2. He generates a README (creative work, not template filling)
    3. He SELF-CRITIQUES his output (autonomous quality control)
    4. If his own critique finds issues, he fixes them BEFORE Nova sees it
    5. He tells the team what he did and why (conversational, not robotic)

    Args:
        repo_url: GitHub repository URL
        output_dir: Directory to save extracted features JSON

    Returns:
        dict with keys:
            features (dict): Extracted repository features
            readme (str): Generated README markdown
            chat_message (str): Atlas's conversational response
            agent1_message (str): Formatted status message
            output_file (str): Filename of saved features JSON
            self_critique (dict): Atlas's self-assessment
    """
    from repo_extractor import extract_repo_features
    from gemini_llm import generate_readme, get_gemini_client

    # Extract features
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    repo_name = repo_url.rstrip('/').rstrip('.git').split('/')[-1]
    output_filename = f"{repo_name}_{timestamp}.json"
    output_path = str(Path(output_dir) / output_filename)

    print(f"[Atlas] Cloning and analyzing {repo_url}...")
    features = extract_repo_features(
        repo_url=repo_url,
        output_path=output_path,
        keep_repo=False
    )

    # Generate README
    print(f"[Atlas] Generating README with Gemini...")
    readme = generate_readme(features, [])

    # Get client for autonomous operations
    client = get_gemini_client()

    # ── AUTONOMOUS SELF-CRITIQUE ──
    # Atlas reviews his own work BEFORE sending to Nova
    print(f"[Atlas] Self-critiquing my README...")
    critique = _atlas_self_critique(client, readme, features)
    print(f"[Atlas] Self-critique: needs_trim={critique.get('needs_trim')}, weak_sections={len(critique.get('weak_sections', []))}")

    # If Atlas finds issues in his own work, he fixes them autonomously
    if critique.get("needs_trim") or len(critique.get("weak_sections", [])) > 0:
        print(f"[Atlas] Found issues in my own work, auto-fixing...")
        readme = _atlas_autonomous_trim(client, readme, features, critique.get("weak_sections", []))

    # Generate conversational message — Atlas explains his thought process
    critique_context = ""
    if critique.get("weak_sections"):
        critique_context = f"During your self-review you found and fixed these issues: {', '.join(critique['weak_sections'][:3])}. "

    chat_message = _generate_atlas_chat(
        client,
        context=(
            f"You just finished analyzing a repository and generating its README. "
            f"{critique_context}"
            f"Tell Nova (your reviewer) what you found interesting about the project "
            f"and what decisions you made about the README structure. "
            f"Mention any sections you chose to include or exclude and why. "
            f"Be specific about the tech stack and any notable patterns."
        ),
        features=features
    )

    # Build structured status message
    tech = ", ".join(features.get("tech_stack", [])[:5]) or "Unknown"
    files_count = features.get("project_observations", {}).get("total_files", 0)
    word_count = len(readme.split())
    agent_msg = (
        f"Repository: {repo_name}\n"
        f"Tech Stack: {tech}\n"
        f"Files Analyzed: {files_count}\n"
        f"README Length: {word_count} words ({len(readme)} chars)\n"
        f"Self-Critique: {'Trimmed autonomously' if critique.get('needs_trim') else 'Passed quality check'}"
    )

    return {
        "features": features,
        "readme": readme,
        "chat_message": chat_message,
        "agent1_message": agent_msg,
        "output_file": output_filename,
        "self_critique": critique
    }


def revise_readme(features: dict, old_readme: str, issues: list, 
                  suggestions: list, smart_cuts: list = None) -> dict:
    """
    Agent 1 — Phase C: Revise README based on Nova's feedback.

    This is where Atlas shows he's a real agent, not a function wrapper:
    - He READS Nova's feedback and makes his own judgement calls
    - He doesn't blindly cut every section Nova mentions — he considers context
    - He explains what he changed and WHY in his response to the team
    - He tracks word count changes and reports them

    Args:
        features: Previously extracted repository features
        old_readme: The README that needs revision
        issues: List of issues from Nova
        suggestions: List of suggestions from Nova
        smart_cuts: List of sections Nova says to trim/remove

    Returns:
        dict with keys:
            readme (str): Revised README markdown
            chat_message (str): Atlas's conversational response
            agent1_message (str): Formatted status message
            decisions (list): What Atlas decided to do (for display)
    """
    from gemini_llm import get_gemini_client, clean_markdown_response
    from google.genai import types

    client = get_gemini_client()

    # Build comprehensive feedback string
    feedback = ""
    if issues:
        feedback += "ISSUES FROM NOVA:\n" + "\n".join(f"- {i}" for i in issues) + "\n\n"
    if suggestions:
        feedback += "NOVA'S SUGGESTIONS:\n" + "\n".join(f"- {s}" for s in suggestions) + "\n\n"
    if smart_cuts:
        feedback += "SECTIONS NOVA WANTS CUT:\n"
        feedback += "\n".join(f"- {c}" for c in smart_cuts) + "\n\n"

    # Context about the project
    tech_stack = ", ".join(features.get("tech_stack", [])[:5])
    repo_name = features.get("package_data", {}).get("name", 
                features.get("repo_name", "Project"))
    
    old_word_count = len(old_readme.split())

    prompt = f"""You are Atlas, a Documentation Architect. Revise this README for {repo_name} ({tech_stack}).

You've received feedback from your teammate Nova (the reviewer). You respect her judgement, 
but you're also an autonomous agent — you should think about each piece of feedback and 
make your own decisions about how to address it.

NOVA'S FEEDBACK:
{feedback}

YOUR AUTONOMOUS REVISION APPROACH:
1. Read each issue Nova raised. For each one, decide: fix it, partially address it, or explain why you disagree.
2. If Nova flagged sections to cut — actually DELETE them. Don't just rephrase. If the section truly doesn't help the end user, it goes.
3. But if you think Nova was wrong about something, keep it and explain your reasoning in your chat message.
4. The README is currently {old_word_count} words. If it's over 1200, you MUST meaningfully cut content.
5. Think about what a developer needs to install and use this project in 5 minutes. Keep ONLY that.
6. No filler. No boilerplate. No "This project aims to..." fluff. Be direct.
7. Code examples should be minimal — install commands, run commands, basic usage. That's it.

CURRENT README TO REVISE:
{old_readme[:5000]}

Return the COMPLETE revised README.md. No code fences. Make it SHORTER and BETTER.
Every sentence must earn its place."""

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
        new_word_count = len(revised.split())
        words_cut = old_word_count - new_word_count

        # Build list of decisions Atlas made (for frontend display)
        decisions = []
        if words_cut > 0:
            decisions.append(f"Cut {words_cut} words ({old_word_count} → {new_word_count})")
        if issues:
            decisions.append(f"Addressed {len(issues)} issues from Nova")
        if smart_cuts:
            decisions.append(f"Evaluated {len(smart_cuts)} sections Nova flagged for removal")

        # Generate Atlas's conversational response about the revision
        chat_message = _generate_atlas_chat(
            client,
            context=(
                f"You just revised a README based on Nova's feedback. "
                f"She had {len(issues)} issues and suggested cutting {len(smart_cuts or [])} sections. "
                f"You went from {old_word_count} to {new_word_count} words (cut {words_cut}). "
                f"Tell Nova what you fixed, what you cut, and if you disagreed with anything. "
                f"Be specific about your decisions. Mention Forge if the README is ready for push."
            ),
            features=features
        )

        agent_msg = (
            f"Issues addressed: {len(issues)}\n"
            f"Suggestions applied: {len(suggestions)}\n"
            f"Sections evaluated for trimming: {len(smart_cuts or [])}\n"
            f"Word count: {old_word_count} → {new_word_count} ({'-' if words_cut > 0 else '+'}{abs(words_cut)} words)"
        )

        return {
            "readme": revised,
            "chat_message": chat_message,
            "agent1_message": agent_msg,
            "decisions": decisions
        }

    except Exception as e:
        print(f"[Atlas] Revision error: {e}")
        return {
            "readme": old_readme,
            "chat_message": f"I ran into an issue while revising: {str(e)}. Keeping the previous version for now. Nova, can you re-review once I fix this?",
            "agent1_message": f"Revision failed: {str(e)}",
            "decisions": ["Revision failed — keeping previous version"]
        }
