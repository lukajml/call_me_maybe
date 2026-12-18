
from typing import Any

from llm_sdk import Small_LLM_Model
from src.parsing.functions_def import FunctionDefError
from src.parsing.prompts import PromptFileError
from src.vocab import encode_context_prompt, get_context_prompt, get_vocab_file

from .output import OutputFileError, generate_output
from .parsing import args_parser, get_functions_definition, get_prompts


def main():
	try:
		args = args_parser()
		functions_definition = get_functions_definition(args.functions_definition)
		prompt_file = get_prompts(args.input)
		output_path = args.output
		output: list[Any] = []

		model = Small_LLM_Model()

		vocab_file = get_vocab_file(model)
		for user_prompt in prompt_file:
			context_prompt = get_context_prompt(
				user_prompt, functions_definition)

			encoded_context = encode_context_prompt(model, context_prompt)

			# output.append(model.decode(get_ai_gen_context(model, encoded_context, vocab_file,
			#	functions_definition)).replace("{", f"{{\"prompt\": {dumps(user_prompt)}, ", 1))
		generate_output(output, output_path)
		print(f'output generated, check file at {output_path}')


	except (PromptFileError, FunctionDefError, OutputFileError) as error:
		print(error)

if __name__ == "__main__":
	main()