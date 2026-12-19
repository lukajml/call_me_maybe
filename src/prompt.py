
from src.parsing import FunctionDefinition


def get_context_prompt(user_prompt: str, definitions_file: list[
        FunctionDefinition]) -> str:
    """return the complete context prompt with the current user prompt"""
    func_section = "".join(func.model_dump_json() for func in definitions_file)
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
        f"### Functions:\n {func_section}\n"
        f"### Prompt: {user_prompt}\n\n"
        "### Assistant output: \n")
