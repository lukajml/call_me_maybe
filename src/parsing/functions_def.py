import json
from typing import Dict, List
from pydantic import BaseModel, model_validator, Field

class FunctionDefError(Exception):
	""" Function definition error. """
	pass

class FunctionDefinition(BaseModel):
	""" Function definition exemple with pyantic. """
	name: str = Field(min_lenght=1)
	description: str
	parameters: Dict[str, Dict[str, str]]
	returns: Dict[str, str]
	full_defintion: str

	@model_validator(mode='after')
	def validation(self) -> FunctionDefinition:
		""" Validate data after first verifications. """
		for key in self.parameters.keys():
			if 'type' not in self.parameters[key].keys():
				raise FunctionDefError('Unsupported argument type '
									   f'for parameter {key} in '
									   f'function {self.name}')
		return self

def get_functions_definition(
		function_definition_path: str) -> List[FunctionDefinition]:
	""" Load the functions definition file as a list of dicts. """
	try:
		with open(function_definition_path, 'r') as file:
			data = json.load(file)
		if (len(data) == 0):
			raise FunctionDefError('No fucntion found in functions definition file.')

		function_list = []
		for function in data:
			function_list.append(FunctionDefinition(
				name=function['name'],
				description=function['description'],
				parameters=function['parameters'],
				returns=function['returns'],
				full_defintion=str(function)
			))
		return function_list
	except FileNotFoundError:
		raise FunctionDefError('Function definition file not found.')
	except json.JSONDecodeError:
		raise FunctionDefError('Function definition file contains invalid JSON.')
	except PermissionError:
		raise FunctionDefError('No permission to access the function definition file.')
	except Exception:
		raise FunctionDefError('Unable to use function definition file.')