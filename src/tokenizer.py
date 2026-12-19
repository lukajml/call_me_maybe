
from llm_sdk import Small_LLM_Model


def encode_context_prompt(model: Small_LLM_Model,
                          context_prompt: str) -> list[int]:
    encoded_prompt: list[int] = model.encode(context_prompt)[0].tolist()
    return encoded_prompt
