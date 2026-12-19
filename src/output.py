
import json
from pathlib import Path
from typing import Any


class OutputFileError(Exception):
    """ Output file error. """


def generate_output(results: list[Any], output_path: str) -> None:
    # any for now but later pydantic basemodel with {prompt, name, parameters}
    try:
        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, 'w') as file:
            json.dump(results, file, indent=2)
    except OSError as error:
        raise OutputFileError(f'Unable to write output file: {error}.')
