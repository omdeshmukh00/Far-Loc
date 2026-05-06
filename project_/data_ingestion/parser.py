import subprocess
import ast
import os
import pandas as pd

def extract_functions(file_path):
    """Parses a Python file to extract top-level functions."""
    with open(file_path, 'r', encoding='utf-8') as f:
        tree = ast.parse(f.read())
        functions = []
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                functions.append({
                    'name': node.name,
                    'code': ast.get_source_segment(open(file_path, 'r', encoding='utf-8').read(), node),
                    'file': file_path,
                    'line': node.lineno
                })
        return functions

def process_logs(log_file):
    """Parses standard error logs to extract stack traces and error messages."""
    # Simplified: Read lines and hunt for 'File "..."', 'line ...', and 'Exception'
    logs = []
    with open(log_file, 'r', encoding='utf-8') as f:
        current_trace = []
        for line in f:
            if 'Traceback' in line or current_trace:
                current_trace.append(line.strip())
                if not line.startswith(' '): # End of traceback
                    logs.append("\n".join(current_trace))
                    current_trace = []
    return logs
