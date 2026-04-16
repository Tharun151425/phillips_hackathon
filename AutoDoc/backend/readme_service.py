from groq import Groq
import os


def edit_readme_section(groq_client, full_readme, highlighted_text, start_index, instruction):
    """
    Surgically edit a section of a README using Groq LLM.
    
    Args:
        groq_client: Initialized Groq client
        full_readme: The complete README content
        highlighted_text: The text section to be edited
        start_index: The starting index of highlighted_text in full_readme
        instruction: User instruction for how to modify the text
    
    Returns:
        The full README with the edited section spliced in
    
    Raises:
        ValueError: If the highlighted_text doesn't match at the given start_index
    """
    # Debug logging
    print(f"DEBUG: start_index received: {start_index}")
    print(f"DEBUG: highlighted_text length: {len(highlighted_text)}")
    print(f"DEBUG: highlighted_text first 50 chars: '{highlighted_text[:50]}'")
    
    # Validate the selection matches at the given index
    end_index = start_index + len(highlighted_text)
    actual_text = full_readme[start_index:end_index]
    
    print(f"DEBUG: actual_text at index first 50 chars: '{actual_text[:50] if len(actual_text) >= 50 else actual_text}'")
    
    # If there's a mismatch, try to find the correct index
    if actual_text != highlighted_text:
        # Try to find the highlighted_text in the full_readme
        correct_index = full_readme.find(highlighted_text)
        print(f"DEBUG: Mismatch detected. Correct index found at: {correct_index}")
        
        if correct_index != -1:
            # Use the correct index instead
            print(f"DEBUG: Using corrected index: {correct_index}")
            start_index = correct_index
            end_index = start_index + len(highlighted_text)
        else:
            raise ValueError(
                f"Index mismatch: The text at position {start_index} does not match the highlighted text. "
                f"Expected: '{highlighted_text[:50]}...' but found: '{actual_text[:50]}...'"
            )
    
    # Build the prompt for Groq
    system_message = f"""You are a technical writer editing a README file. 
Here is the full README for context to maintain consistent tone and style:

---
{full_readme}
---

Your task is to edit ONLY the specific section provided by the user according to their instruction.
Return ONLY the updated text that should replace the highlighted section.
Do not include any preamble, explanation, or conversational filler.
Do not wrap the response in quotes or code blocks unless the original text had them.
Maintain the same formatting style (markdown, indentation, etc.) as the original."""

    user_message = f"""Edit the following highlighted text according to the instruction below.

HIGHLIGHTED TEXT TO EDIT:
{highlighted_text}

INSTRUCTION:
{instruction}

Return ONLY the replacement text, nothing else."""

    # Call Groq API
    chat_completion = groq_client.chat.completions.create(
        messages=[
            {"role": "system", "content": system_message},
            {"role": "user", "content": user_message}
        ],
        model="llama-3.3-70b-versatile",
        temperature=0.3,
        max_tokens=2048
    )
    
    # Extract the edited text
    edited_text = chat_completion.choices[0].message.content
    
    # Stitch the edited text back into the original README
    updated_readme = full_readme[:start_index] + edited_text + full_readme[end_index:]
    
    return updated_readme
