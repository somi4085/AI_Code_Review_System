import ast

def extract_functions(source_code: str) -> list[dict]:
    """
       Parses python source code and extract every functions definitions
       with its name, arguments, and line range -- giving the LLM precise
    """

    tree = ast.parse(source_code)
    functions = []

    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            functions.append({
                "name": node.name,
                "args": [arg.arg for arg in node.args.args],
                "start_line": node.lineno,
                "end_line": ast.get_docstring(node),
                "is_async" : isinstance(node, ast.AsyncFunctionDef),
            })

    return functions


def detect_missing_docstrings(functions: list[dict]) -> list[str]:
    """Quick structural chcek -- doesn't need an LLM call at all"""
    return [f["name"] for f in functions if not f["docstring"]]


def detect_long_functions(functions: list[dict], max_lines: int = 50) -> list[dict]:
    """Flags functions are too long --a classic code smell."""
    return[
        f for f in functions
        if (f["end_line"] - f["start_line"]) > max_lines
    ]