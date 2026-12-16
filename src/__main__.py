
from llm_sdk import Small_LLM_Model

from .parsing import args_parser, get_functions_definition, get_prompts


def main():
	try:
		args = args_parser()
		functions_definition = get_functions_definition(args.functions_definition)
		prompt_file = get_prompts(args.input)
		output_path = args.output
		output: list[str] = []

		model = Small_LLM_Model()

		print(f'output generated, check file at {output_path}')

	except Exception as error:
		print(error)

if __name__ == "__main__":
	main()