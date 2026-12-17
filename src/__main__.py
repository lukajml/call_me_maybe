
from llm_sdk import Small_LLM_Model
from typing import Any
from src.parsing.functions_def import FunctionDefError
from src.parsing.prompts import PromptFileError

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

		generate_output(output, output_path)
		print(f'output generated, check file at {output_path}')


	except (PromptFileError, FunctionDefError, OutputFileError) as error:
		print(error)

if __name__ == "__main__":
	main()