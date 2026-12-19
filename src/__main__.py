
from typing import Any

from llm_sdk import Small_LLM_Model
from src.generation import generate_ai_response
from src.parsing.functions_definition import FunctionDefError
from src.parsing.prompt_file import PromptFileError
from src.prompt import get_context_prompt
from src.tokenizer import encode_context_prompt
from src.vocab import get_vocab_file

from .output import OutputFileError, generate_output
from .parsing import (
    args_parser,
    get_function_call,
    get_functions_definition,
    get_prompts,
)


def main() -> None:
    try:
        args = args_parser()
        functions_definition = get_functions_definition(
            args.functions_definition)
        prompt_file = get_prompts(args.input)
        output_path = args.output
        output: list[Any] = []

        model = Small_LLM_Model()

        vocab_file = get_vocab_file(model)
        for user_prompt in prompt_file:
            context_prompt = get_context_prompt(
                user_prompt.prompt, functions_definition)

            encoded_context = encode_context_prompt(model, context_prompt)

            ai_response = generate_ai_response(model, encoded_context,
                                               vocab_file,
                                               functions_definition)
            result = get_function_call(ai_response, user_prompt.prompt)
            if result is not None:
                output.append(result)
            else:
                print(f'Invalid generation for: {user_prompt.prompt}')
        generate_output(output, output_path)
        print(f'output generated, check file at {output_path}')

    except (PromptFileError, FunctionDefError, OutputFileError) as error:
        print(error)


if __name__ == "__main__":
    main()
