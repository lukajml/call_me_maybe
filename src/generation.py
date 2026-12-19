
import numpy as np

from llm_sdk import Small_LLM_Model
from src.parsing import FunctionDefinition


def generate_ai_response(model: Small_LLM_Model,
                         encoded_context: list[int],
                         vocab_file: dict[str, int],
                         functions_definition: list[FunctionDefinition]
                         ) -> str:

    context = list(encoded_context)
    for _ in range(200):
        logits = model.get_logits_from_input_ids(context)
        best_id = np.argmax(logits).item()
        context.append(best_id)
        generated_text = model.decode(context[len(encoded_context):])
        opens = generated_text.count("{")
        closes = generated_text.count("}")
        if "{" in generated_text and opens == closes:
            break
    return model.decode(context[len(encoded_context):])
