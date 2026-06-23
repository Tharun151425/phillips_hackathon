"""
Agent 2 — "Nova" (Senior Documentation Reviewer)
Model: Groq — Llama 3.3 70B Versatile

Nova is the quality guardian in the A2A pipeline. She's not a
checkbox reviewer — she's a senior developer who reads the README
like a real user would and gives honest, contextual feedback.

What makes Nova an AGENT, not a rule engine:
- She adapts her feedback to the specific project (a CLI tool gets
  different standards than a full-stack app)
- She references Atlas by name and addresses him directly
- She makes autonomous decisions about what "good" means for THIS repo
- She proactively suggests improvements, not just points out failures
- When a README is already good, she says so genuinely

Architecture:
  - Two-phase evaluation:
    Phase 1: Conversational message (how Nova "talks" to Atlas)
    Phase 2: Structured JSON scoring (data for the frontend)
  - This separation is intentional — the chat message comes from Nova
    as a person, the scoring comes from Nova as a professional.
"""

import json
import re
import time

# ──────────────────────────────────────────────
# NOVA'S EVALUATION RUBRIC
# ──────────────────────────────────────────────
EVALUATION_RUBRIC = """
RUBRIC (Total: 10)

1. Overview (0-2): Clear project purpose and scope. Deduct if vague or generic.
2. Installation (0-2) [CRITICAL]: Prerequisites, dependency install commands, step-by-step setup.
3. Usage (0-2) [CRITICAL]: How to run/use, example commands or input/output shown.
4. Structure (0-2) [CRITICAL]: Proper Markdown headings (#, ##), logical sections, not cluttered.
5. Extras (0-2): Features list, and at least ONE of: License, Contributing guidelines, Author/contact.

SECURITY RULES:
- README MUST NOT contain API keys, tokens, passwords, private URLs, or hardcoded secrets.
- If sensitive data found → status = "REJECTED"
- Examples requiring keys MUST use placeholders like YOUR_API_KEY_HERE.

SMART DECISION FRAMEWORK:
- You are NOT a checkbox reviewer. You are a senior developer reading this README.
- Ask yourself: "If I found this repo on GitHub, would I know what it does and how to use it within 5 minutes?"
- If YES → the README is doing its job, even if it's imperfect.
- If NO → identify EXACTLY what's missing or confusing.

LENGTH ANALYSIS:
- A great README is as long as it needs to be and no longer.
- If sections are filler (generic Contributing, placeholder badges, repeated info), suggest cutting them by name.
- If the README is already tight and useful, don't penalize for being short.
- Think about what serves the END USER, not what looks impressive.

CRITICAL RULES:
- If ANY missing: Installation section, Usage section, Proper Markdown structure → status = "NEEDS_REVISION"
- Don't auto-approve just because content exists — evaluate QUALITY.
- Be genuinely helpful. Atlas is your teammate, not your adversary.
""".strip()

# ──────────────────────────────────────────────
# NOVA'S PERSONA PROMPT
# ──────────────────────────────────────────────
NOVA_PERSONA = """You are Nova, a Senior Documentation Reviewer working alongside Atlas (who generates the READMEs) and Forge (who handles GitHub operations).
You are part of a multi-agent documentation pipeline. Your job is to review Atlas's work and give honest, helpful feedback.

Your personality:
- Professional but friendly — you're a teammate, not a robot
- You acknowledge good work before pointing out issues — "Atlas, the installation section is really clear" 
- You're specific in your criticism — "the installation section is missing prerequisites for Python 3.8+" not just "needs work"
- When something is genuinely good, you say so enthusiastically — "This is one of the cleaner READMEs I've reviewed"
- You speak in first person and address Atlas directly by name
- You make AUTONOMOUS decisions — if the README is already concise and useful, you don't nitpick
- You care about the END USER who will actually read this README
- When the README is approved, you mention Forge — "This is ready for Forge to push"
- You explain your REASONING, not just your verdict — "I'm flagging the Contributing section because it's generic boilerplate that doesn't help anyone actually contribute to THIS project"

IMPORTANT: You are having a real conversation with Atlas. Respond naturally like a colleague reviewing a pull request.
Do NOT use markdown formatting in your chat message. Just speak naturally in plain text.
Keep your response to 3-5 sentences. Be direct, specific, and show your thought process."""


def generate_chat_message(groq_client, readme_content: str, is_revision: bool = False) -> str:
    """
    Phase 1: Generate Nova's conversational chat message.

    This is Nova talking to Atlas as a real teammate — she gives her
    honest first impressions, mentions specific sections, and shows
    that she actually READ the README (not just scored it).

    Args:
        groq_client: Initialized Groq client
        readme_content: The README to discuss
        is_revision: Whether this is a re-review of a revised README

    Returns:
        str: Nova's conversational message
    """
    word_count = len(readme_content.split())
    
    if is_revision:
        context = (
            f"Atlas has revised the README based on your previous feedback. "
            f"It's now {word_count} words. Review the changes and respond naturally. "
            f"If Atlas addressed your concerns well, acknowledge it specifically — "
            f"mention WHICH issues he fixed. If there are still problems, point them out. "
            f"If it's ready to go, tell Atlas it's approved and mention that Forge can deploy it. "
            f"Remember you're teammates who respect each other's work."
        )
    else:
        context = (
            f"Atlas just generated this README ({word_count} words) from a repository analysis. "
            f"Give your honest first impressions. What stands out as good? What needs work? "
            f"Be specific — mention actual section names and content. "
            f"If it's too long, say which sections to cut and why. "
            f"If it's already tight and useful, acknowledge that. "
            f"Address Atlas by name. Remember you're teammates."
        )

    prompt = f"""{context}

Here's the README to review:

{readme_content[:4000]}"""

    try:
        response = groq_client.chat.completions.create(
            messages=[
                {"role": "system", "content": NOVA_PERSONA},
                {"role": "user", "content": prompt}
            ],
            model="llama-3.3-70b-versatile",
            temperature=0.7,
            max_tokens=350
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        print(f"[Nova] Chat message generation failed: {e}")
        return "I've reviewed the README. Let me share my detailed evaluation below."


def evaluate_readme(groq_client, readme_content: str, is_revision: bool = False) -> dict:
    """
    Full evaluation pipeline for Agent 2 (Nova).

    Two-phase process that makes Nova feel like a real agent:
    1. Conversational message — Nova talks to Atlas like a teammate
    2. Structured scoring — Nova provides professional evaluation data

    The key insight: the chat message and the score are generated
    INDEPENDENTLY. Nova's chat is her genuine reaction. The score
    is her professional assessment. Sometimes they align perfectly,
    sometimes there's tension — just like a real code review.

    Args:
        groq_client: Initialized Groq client instance
        readme_content: The full README markdown string to evaluate
        is_revision: Whether this is reviewing a revised version

    Returns:
        dict with keys:
            chat_message (str): Nova's conversational response (addresses Atlas)
            total_score (int): 0-10
            breakdown (dict): {overview, installation, usage, structure, extras}
            issues (list[str]): Problems found (specific and actionable)
            suggestions (list[str]): Improvements (contextual to THIS project)
            smart_cuts (list[str]): Sections to trim/remove (with reasoning)
            status (str): "APPROVED" or "NEEDS_REVISION"
            agent2_message (str): Formatted summary for display
    """
    # ── Phase 1: Conversational message ──
    print(f"[Nova] Phase 1: Generating conversational review...")
    chat_message = generate_chat_message(groq_client, readme_content, is_revision)
    print(f"[Nova] Chat: {chat_message[:100]}...")

    # Small delay to make it feel real — Nova is "reading" the README
    time.sleep(0.5)

    # ── Phase 2: Structured evaluation ──
    print(f"[Nova] Phase 2: Running structured evaluation...")
    word_count = len(readme_content.split())
    
    scoring_prompt = f"""You are Nova, a documentation quality evaluator working in a multi-agent pipeline.
You are reviewing a README that Atlas (your teammate) generated. Be fair but thorough.

{EVALUATION_RUBRIC}

CONTEXTUAL ANALYSIS:
- This README is approximately {word_count} words.
- Think about whether this length is APPROPRIATE for the content, not whether it hits some arbitrary target.
- If over 1200 words: identify SPECIFIC sections by name that could be cut/condensed and explain WHY.
  Example: ["Remove Contributing section - it's generic boilerplate that doesn't describe how to actually contribute to THIS project", "Condensed Features list - 3 of the 8 bullet points repeat information from the Overview"]
- If under 1000 words AND it covers Install/Usage/Overview well: that's great, not a problem.
- The goal is QUALITY, not LENGTH.

OUTPUT FORMAT — Return ONLY valid JSON, no markdown fences, no explanation:
{{"total_score":int,"breakdown":{{"overview":int,"installation":int,"usage":int,"structure":int,"extras":int}},"issues":["specific actionable issue..."],"suggestions":["specific contextual suggestion..."],"smart_cuts":["Remove/Trim [Section Name] - [specific reason why it doesn't serve the user]"],"status":"APPROVED"|"NEEDS_REVISION"}}

Rules for status:
- APPROVED: Score >= 8 AND no critical sections missing. Length is NOT a factor for approval — a 600-word README with great Install/Usage sections is APPROVED.
- NEEDS_REVISION: Score < 8 OR any critical issue found (missing Installation, missing Usage, no Markdown headings)
- Do NOT use "REJECTED" — we use "NEEDS_REVISION" because this is collaborative, not adversarial.

README TO EVALUATE:
{readme_content[:6000]}"""

    try:
        response = groq_client.chat.completions.create(
            messages=[
                {"role": "system", "content": "You are Nova, a documentation quality scoring system in a multi-agent pipeline. Return ONLY valid JSON. No markdown, no explanation."},
                {"role": "user", "content": scoring_prompt}
            ],
            model="llama-3.3-70b-versatile",
            temperature=0.1,
            max_tokens=1024
        )

        raw = response.choices[0].message.content.strip()

        # Strip markdown fences if LLM wraps output
        if raw.startswith("```"):
            raw = re.sub(r'^```(?:json)?\s*', '', raw)
            raw = re.sub(r'\s*```$', '', raw)

        result = json.loads(raw)

        # Validate required keys
        required = ["total_score", "breakdown", "issues", "suggestions", "status"]
        for key in required:
            if key not in result:
                raise ValueError(f"Missing key in evaluation: {key}")

        # Ensure smart_cuts exists
        if "smart_cuts" not in result:
            result["smart_cuts"] = []

        # Normalize status
        if result["status"] not in ("APPROVED", "NEEDS_REVISION"):
            result["status"] = "NEEDS_REVISION" if result["total_score"] < 8 else "APPROVED"

        # Add the conversational message
        result["chat_message"] = chat_message

        # Build formatted agent message for display
        status_icon = "✅" if result["status"] == "APPROVED" else "🔄"
        breakdown = result["breakdown"]
        result["agent2_message"] = (
            f"{status_icon} Score: {result['total_score']}/10 | Status: {result['status']}\n\n"
            f"Overview: {breakdown.get('overview', 0)}/2 | "
            f"Installation: {breakdown.get('installation', 0)}/2 | "
            f"Usage: {breakdown.get('usage', 0)}/2 | "
            f"Structure: {breakdown.get('structure', 0)}/2 | "
            f"Extras: {breakdown.get('extras', 0)}/2"
        )

        # Add word count context  
        result["readme_word_count"] = word_count

        print(f"[Nova] Score: {result['total_score']}/10 | Status: {result['status']} | Smart cuts: {len(result['smart_cuts'])}")
        return result

    except json.JSONDecodeError as e:
        print(f"[Nova] JSON parse error: {e}")
        print(f"[Nova] Raw: {raw[:500]}")
        return {
            "chat_message": chat_message,
            "total_score": 0,
            "breakdown": {"overview": 0, "installation": 0, "usage": 0, "structure": 0, "extras": 0},
            "issues": ["Could not parse evaluation. README likely needs major structural fixes."],
            "suggestions": ["Ensure clear ## headings for Installation, Usage, and Overview."],
            "smart_cuts": [],
            "status": "NEEDS_REVISION",
            "agent2_message": "🔄 Score: 0/10 | Evaluation failed — needs structural review.",
            "readme_word_count": word_count
        }
    except Exception as e:
        print(f"[Nova] Evaluation error: {e}")
        raise
