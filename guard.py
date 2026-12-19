"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    # Pattern matches E followed by exactly 3 digits (case-insensitive)
    pattern = r'[Ee]\d{3}'
    
    # Find all staff IDs in the text
    for match in re.finditer(pattern, text):
        found_id = match.group().upper()  # Normalize to uppercase for comparison
        if found_id != asker_id.upper():
            return {
                "title": "Access Restricted",
                "reason": "You can only view your own claims. Contact Finance for help with other requests."
            }
    
    return None
