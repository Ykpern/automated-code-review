import ast

def review(source):
    issues = []
    for n in ast.walk(ast.parse(source)):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for d in n.args.defaults + n.args.kw_defaults:
                if isinstance(d, (ast.List, ast.Dict, ast.Set)):
                    issues.append((n.lineno, 'Mutable default argument'))
        elif isinstance(n, ast.ExceptHandler) and n.type is None:
            issues.append((n.lineno, 'Bare except'))
    return sorted(issues)
if __name__ == '__main__':
    import sys
    from pathlib import Path
    source = Path(sys.argv[1]).read_text() if len(sys.argv) > 1 else 'def f(items=[]):\n    return items'
    print(review(source))
