
import json

from pydantic import BaseModel, Field, ValidationError, field_validator


class FunctionDefError(Exception):
    """ Function definition error. """


class FunctionDefinition(BaseModel):
    """ Function definition exemple with pyantic. """
    name: str = Field(min_length=1)
    description: str
    parameters: dict[str, dict[str, str]]
    returns: dict[str, str]
    full_definition: str

    @field_validator('parameters', mode='before')
    @staticmethod
    def validation(params: dict[str, dict[str, str]]
                   ) -> dict[str, dict[str, str]]:
        """ Validate data after first verifications. """
        for key in params.keys():
            if list(params[key].keys()) != ['type']:
                raise FunctionDefError(
                    f'Unsupported argument type for parameter {key}')
        return params
        # make the dict a tuple, to iterate on it to loop right, have a
        # current_param, mode=before, when current_param == len(param)
        # we looped successfully


def get_functions_definition(
        function_definition_path: str) -> list[FunctionDefinition]:
    """ Load the functions definition file as a list of dicts. """
    try:
        with open(function_definition_path, 'r') as file:
            data = json.load(file)
        if (len(data) == 0):
            raise FunctionDefError('No function found in '
                                   'functions definition file.')

        function_list = []
        for function in data:
            function_list.append(FunctionDefinition(
                name=function['name'],
                description=function['description'],
                parameters=function['parameters'],
                returns=function['returns'],
                full_definition=str(function)
            ))
        return function_list
    except FunctionDefError:
        raise
    except FileNotFoundError:
        raise FunctionDefError('Function definition file not found.')
    except ValidationError:
        raise FunctionDefError('Unsupported argument type for parameter.')
    except json.JSONDecodeError:
        raise FunctionDefError('Function definition file contains '
                               'invalid JSON.')
    except PermissionError:
        raise FunctionDefError('No permission to access the function '
                               'definition file.')
    except Exception:
        raise FunctionDefError('Unable to use function definition file.')
