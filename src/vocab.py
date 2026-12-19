
from json import load
from string import printable

from llm_sdk import Small_LLM_Model


def get_vocab_file(model: Small_LLM_Model) -> dict[str, int]:
    vocab_file: dict[str, int] = {}
    try:
        with open(model.get_path_to_vocab_file(), 'r') as file:
            vocab_file = load(file)

    except (FileNotFoundError, PermissionError) as error:
        print(error)

    return {key.replace("Ġ", " "): value for key, value in vocab_file.items()
            if key and all(char in printable + "Ġ" for char in key)}
