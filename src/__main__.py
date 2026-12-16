
from llm_sdk import Small_LLM_Model

from .parsing import args_parser, get_functions_definition


def main():

	try:
		args = args_parser()
		func_definition = get_functions_definition(args.functions_def)

		model = Small_LLM_Model()

	except Exception as error:
		print(error)