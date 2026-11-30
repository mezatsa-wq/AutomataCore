from pathlib import Path
import ast

ROOT = Path(".")

IGNORED = {
    ".git",
    "__pycache__",
    ".venv",
    "venv",
    "env",
    "node_modules",
}

print("\n========== STRUCTURE DU PROJET ==========\n")

for path in sorted(ROOT.rglob("*")):
    if any(part in IGNORED for part in path.parts):
        continue

    if path.is_file() and path.suffix == ".py":
        print(path)

print("\n========== CLASSES ET FONCTIONS ==========\n")

for path in sorted(ROOT.rglob("*.py")):
    if any(part in IGNORED for part in path.parts):
        continue

    try:
        source = path.read_text(encoding="utf-8")
        tree = ast.parse(source)

        definitions = []

        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                args = [arg.arg for arg in node.args.args]
                definitions.append(
                    f"    Fonction : {node.name}({', '.join(args)})"
                )

            elif isinstance(node, ast.ClassDef):
                definitions.append(
                    f"    Classe : {node.name}"
                )

        if definitions:
            print(f"\n--- {path} ---")
            for definition in definitions:
                print(definition)

    except Exception as error:
        print(f"\nImpossible de lire {path} : {error}")