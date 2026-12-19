
import json

from typing import Any


def get_function_call(decoded_gen_text: str,
                      prompt: str) -> dict[str, Any] | None:
    """ Return the parsed function call entry for one model answer,
    with the prompt attached. Return None when the model's output is
    not a usable dict. """

    start = decoded_gen_text.find("{")
    if start == -1:
        return None
    substring = decoded_gen_text[start:]
    try:
        parsed = json.loads(substring)
    except json.JSONDecodeError:
        return None
    if not isinstance(parsed, dict):
        return None
    if "name" not in parsed or "parameters" not in parsed:
        return None
    return {
        "prompt": prompt,
        "name": parsed["name"],
        "parameters": parsed["parameters"]
    }
