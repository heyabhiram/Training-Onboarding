import re

OUTPUT_BLOCKLIST = [
    "password",
    "secret",
    "api_key",
    "confidential",
    "internal_only",
]


def check_output(text: str) -> tuple[bool, str]:
    """Validate model output against a blocklist of disallowed words."""
    for word in OUTPUT_BLOCKLIST:
        if re.search(rf"\b{re.escape(word)}\b", text, re.IGNORECASE):
            return (False, f"Output contains blocked word: '{word}'.")

    return (True, "ok")

