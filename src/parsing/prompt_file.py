
import json

from pydantic import BaseModel


class PromptFileError(Exception):
    """ Prompt file error. """


class Prompt(BaseModel):
    prompt: str


def get_prompts(prompt_file_path: str) -> list[Prompt]:
    try:
        with open(prompt_file_path, 'r') as file:
            data = json.load(file)

        if (len(data) == 0):
            raise PromptFileError('No prompt found.')

        prompts_list = []
        for prompt in data:
            prompts_list.append(Prompt(prompt=prompt['prompt']))
        return prompts_list

    except FileNotFoundError:
        raise PromptFileError('Prompt file not found.')
    except json.JSONDecodeError:
        raise PromptFileError('Prompt file contains inavalid JSON.')
    except PermissionError:
        raise PromptFileError('No permission to access the prompt file.')
    except Exception:
        raise PromptFileError('Unable to use prompt file.')
