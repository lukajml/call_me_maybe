
from argparse import ArgumentParser, Namespace


def args_parser() -> Namespace:
    """ Initialize the arguments for the program and return them. """
    parser = ArgumentParser(prog='python -m src',
                            description='A 42 project made by lulauren.')

    parser.add_argument('-d', '--functions_definition',
                        help='Path of the functions definitions file.',
                        default='data/input/functions_definition.json',
                        required=False)

    parser.add_argument('-i', '--input',
                        help='Path of the prompt (input) file.',
                        default='data/input/function_calling_tests.json',
                        required=False)

    parser.add_argument('-o', '--output',
                        help='Path of the output file.',
                        default='data/output/function_calling_results.json',
                        required=False)

    return parser.parse_args()
