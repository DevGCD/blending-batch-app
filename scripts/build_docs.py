from pathlib import Path
import argparse
import re
import sys


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "docs" / "_src" / "master_en.md"
DIAGRAMS = ROOT / "docs" / "diagrams"
OUTPUT = ROOT / "docs" / "Master_Document.md"

MARKER = re.compile(
    r"^[ \t]*<!--\s*diagram:\s*([A-Za-z0-9_-]+\.mmd)\s*-->[ \t]*$",
    re.MULTILINE,
)

HEADER = (
    "<!-- GENERATED FILE: edit docs/_src/master_en.md "
    "and docs/diagrams/*.mmd, then run "
    "python scripts/build_docs.py. -->\n\n"
)


def read_text(path: Path) -> str:
    # Acepta archivos UTF-8 con o sin BOM.
    # Python normaliza los saltos de línea al leer.
    return path.read_text(encoding="utf-8-sig")


def render_document() -> tuple[str, int]:
    source = read_text(SOURCE)

    if source.lstrip().startswith("<!-- GENERATED FILE:"):
        raise ValueError(
            "Elimina el encabezado GENERATED FILE de master_en.md."
        )

    diagram_count = 0

    def insert_diagram(match: re.Match) -> str:
        nonlocal diagram_count

        filename = match.group(1)
        path = DIAGRAMS / filename

        if not path.is_file():
            raise ValueError(f"No existe el diagrama: {path}")

        content = read_text(path).strip()

        if not content:
            raise ValueError(f"El diagrama está vacío: {filename}")

        if "```" in content:
            raise ValueError(
                f"{filename}: guarda solo código Mermaid, "
                "sin delimitadores ```."
            )

        diagram_count += 1

        return (
            f"```mermaid\n{content}\n```\n\n"
            f"*Source: `docs/diagrams/{filename}`*"
        )

    # Comprueba marcadores mal escritos antes de sustituirlos.
    for number, line in enumerate(source.splitlines(), start=1):
        if "<!-- diagram:" in line and not MARKER.fullmatch(line):
            raise ValueError(
                f"Marcador de diagrama inválido en la línea {number}: "
                f"{line}"
            )

    body = MARKER.sub(insert_diagram, source)

    return HEADER + body.rstrip() + "\n", diagram_count


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Genera el documento maestro con sus diagramas."
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Comprueba que el documento generado está actualizado.",
    )
    args = parser.parse_args()

    try:
        rendered, count = render_document()

        if args.check:
            if not OUTPUT.exists() or read_text(OUTPUT) != rendered:
                print(
                    "ERROR: Master_Document.md está desactualizado. "
                    "Ejecuta python scripts/build_docs.py.",
                    file=sys.stderr,
                )
                return 1

            print(f"OK: documento actualizado; {count} diagramas incluidos.")
            return 0

        # Se genera todo antes de escribir, para evitar una salida
        # incompleta si falta algún diagrama.
        OUTPUT.parent.mkdir(parents=True, exist_ok=True)
        temporary = OUTPUT.with_suffix(".md.tmp")

        try:
            with temporary.open(
                "w", encoding="utf-8", newline="\n"
            ) as file:
                file.write(rendered)

            temporary.replace(OUTPUT)
        finally:
            if temporary.exists():
                temporary.unlink()

        print(f"Generado: {OUTPUT}")
        print(f"Diagramas incluidos: {count}")
        return 0

    except (OSError, UnicodeError, ValueError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())