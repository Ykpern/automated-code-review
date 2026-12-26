"""AST-based mutable default and exception-handler review with severity."""

import ast

def inspect(source):
    try: tree=ast.parse(source)
    except SyntaxError as exc: return [{"line":exc.lineno,"rule":"syntax","severity":3}]
    findings=[]
    for node in ast.walk(tree):
        if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef)):
            for default in list(node.args.defaults)+[x for x in node.args.kw_defaults if x is not None]:
                if isinstance(default,(ast.List,ast.Dict,ast.Set)):
                    findings.append({"line":default.lineno,"rule":"mutable-default","severity":2})
        if isinstance(node,ast.ExceptHandler) and node.type is None:
            findings.append({"line":node.lineno,"rule":"bare-except","severity":2})
        if isinstance(node,ast.FunctionDef) and len(node.args.args)>6:
            findings.append({"line":node.lineno,"rule":"many-parameters","severity":1})
    return sorted(findings,key=lambda r:(r["line"],r["rule"]))

def analyze(data):
    files=[{"file":name,"findings":inspect(source)} for name,source in data["sources"].items()]
    return {"files":files,"severity_total":sum(f["severity"] for row in files for f in row["findings"])}
