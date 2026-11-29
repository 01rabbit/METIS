import ast

for source in ["{a:=open}", "open（\"x\"）", "{a:=1}"]:
    print(repr(source))
    try:
        print(ast.dump(ast.parse(source, mode="eval")))
    except Exception as exc:
        print(type(exc).__name__, exc)
