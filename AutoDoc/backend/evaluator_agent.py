"""
Evaluator Agent (Agent 2) — Strict README Reviewer using Groq LLM.

This module implements the second agent in the A2A (Agent-to-Agent) loop.
It evaluates generated READMEs against a rubric inspired by ACM/IEEE
documentation standards, adapted for GitHub-level project documentation.

Architecture:
  - This is an MCP-compatible tool function
  - Called via the /api/a2a/review endpoint
  - Uses Groq (Llama 3.3 70B) as the LLM backbone
  - Returns strict JSON: {total_score, breakdown, issues, suggestions, status}
"""

import json
import re

# ──────────────────────────────────────────────
# RUBRIC CONSTANT — The evaluation standard
# ──────────────────────────────────────────────
EVALUATION_RUBRIC = """
RUBRIC (Total: 10)

1. Overview (0-2): Clear project purpose and scope. Deduct if vague.
2. Installation (0-2) [CRITICAL]: Prerequisites, dependency install commands, step-by-step setup.
3. Usage (0-2) [CRITICAL]: How to run/use, example commands or input/output shown.
4. Structure (0-2) [CRITICAL]: Proper Markdown headings (#, ##), logical sections, not cluttered.
5. Extras (0-2): Features list, and at least ONE of: License, Contributing guidelines, Author/contact.

SECURITY RULES:
- README MUST NOT contain API keys, tokens, passwords, private URLs, or hardcoded secrets.
- If sensitive data found → status = "REJECTED"
- Examples requiring keys MUST use placeholders like YOUR_API_KEY_HERE.

CRITICAL RULES:
- If ANY missing: Installation section, Usage section, Proper Markdown structure → status = "REJECTED"

INSTRUCTIONS:
- Do not assume missing content exists
- Penalize incomplete or unclear sections
- Suggestions must be specific and actionable
""".strip()


def evaluate_readme(groq_client, readme_content: str) -> dict:
    """
    Evaluate a README against the documentation rubric using Groq LLM.

    This is the core function of Agent 2. It sends the README to Groq
    with strict instructions to return a JSON evaluation.

    Args:
        groq_client: Initialized Groq client instance
        readme_content: The full README markdown string to evaluate

    Returns:
        dict with keys:
            total_score (int): 0-10
            breakdown (dict): {overview, installation, usage, structure, extras}
            issues (list[str]): Problems found
            suggestions (list[str]): Specific improvements
            status (str): "APPROVED" or "REJECTED"
            agent2_message (str): Human-readable summary of the review

    Raises:
        ValueError: If Groq returns invalid/unparseable JSON
    """
    prompt = f"""You are a strict Documentation Reviewer. Evaluate this README.

{EVALUATION_RUBRIC}

OUTPUT FORMAT — Return ONLY valid JSON, no markdown fences:
{{"total_score":int,"breakdown":{{"overview":int,"installation":int,"usage":int,"structure":int,"extras":int}},"issues":["..."],"suggestions":["..."],"status":"APPROVED"|"REJECTED"}}

README TO EVALUATE:
{readme_content[:6000]}"""

    try:
        response = groq_client.chat.completions.create(
            messages=[
                {"role": "system", "content": "You are a documentation quality reviewer. Return ONLY valid JSON."},
                {"role": "user", "content": prompt}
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

        # Build human-readable agent message
        status_emoji = "✅" if result["status"] == "APPROVED" else "❌"
        breakdown = result["breakdown"]
        agent_msg = (
            f"{status_emoji} **Review Complete** — Score: **{result['total_score']}/10** | Status: **{result['status']}**\n\n"
            f"📊 **Breakdown:** Overview: {breakdown.get('overview',0)}/2 | "
            f"Installation: {breakdown.get('installation',0)}/2 | "
            f"Usage: {breakdown.get('usage',0)}/2 | "
            f"Structure: {breakdown.get('structure',0)}/2 | "
            f"Extras: {breakdown.get('extras',0)}/2\n\n"
        )

        if result["issues"]:
            agent_msg += "🚨 **Issues Found:**\n" + "\n".join(f"  • {i}" for i in result["issues"]) + "\n\n"

        if result["suggestions"]:
            agent_msg += "💡 **Suggestions:**\n" + "\n".join(f"  • {s}" for s in result["suggestions"])

        result["agent2_message"] = agent_msg
        return result

    except json.JSONDecodeError as e:
        print(f"[ERROR] Groq returned invalid JSON: {e}")
        print(f"Raw response: {raw[:500]}")
        # Return a fallback rejection
        return {
            "total_score": 0,
            "breakdown": {"overview": 0, "installation": 0, "usage": 0, "structure": 0, "extras": 0},
            "issues": ["Evaluator could not parse the README properly. Needs structural fixes."],
            "suggestions": ["Ensure the README has clear ## headings for Installation, Usage, and an Overview section."],
            "status": "REJECTED",
            "agent2_message": "❌ **Review Failed** — Could not evaluate. The README likely needs major structural improvements."
        }
    except Exception as e:
        print(f"[ERROR] Evaluator error: {e}")
        raise
