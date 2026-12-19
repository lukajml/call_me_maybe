
from json import load
from string import printable

import numpy as np

from llm_sdk import Small_LLM_Model

from .parsing import FunctionDefinition


def get_vocab_file(model: Small_LLM_Model) -> dict[str, int]:
	vocab_file: dict[str, int] = {}
	try:
		with open(model.get_path_to_vocab_file(), 'r') as file:
			vocab_file = load(file)

	except (FileNotFoundError, PermissionError) as error:
		print(error)

	return {key.replace("Ġ", " "): value for key, value in vocab_file.items()
		if key and all(char in printable + "Ġ" for char in key)}

def get_context_prompt(user_prompt: str, definitions_file: list[
		FunctionDefinition]) -> str:
	"""return the complete context prompt with the current user prompt"""
	return (
		"### Context:\n You are a coding assistant. You must analyze a "
		"prompt to determine which of the available functions should be "
		"used and find the correct values from the prompt.\n"
		"Your output must be a 100% valid JSON dict with the following "
		"entries: \"name: \" followed by an existing function name from "
		"the list, and \"parameters\" containing entries for each"
		"parameter declared with the associated function, with the values"
		"of the correct types from the prompt, do NOT include anything about "
		"the return, I don't need the return type, nor a return value. Stop "
		"when you have the function name, and the parameter(s) values.\n"
		f"### Functions:\n {"".join(func.model_dump_json() for func in definitions_file)}\n"
		f"### Prompt: {user_prompt}\n\n"
		"### Assistant output: \n")

def encode_context_prompt(model: Small_LLM_Model, context_prompt: str) -> list[int]:
	encoded_prompt: list[int] = model.encode(context_prompt)[0].tolist()
	return encoded_prompt

def get_ai_context(model: Small_LLM_Model, encoded_context: str, vocab_file, functions_definition):
	context = list(encoded_context)
	for _ in range(200):
		logits = model.get_logits_from_input_ids(context)
		best_id = np.argmax(logits).item()
		context.append(best_id)
		generated_text = model.decode(context[len(encoded_context):])
		if "{" in generated_text and generated_text.count("{") == generated_text.count("}"):
			break
	return model.decode(context[len(encoded_context):])