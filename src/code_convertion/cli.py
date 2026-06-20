"""Command-line entry point for code-convertion.

Sprint 1 exposes ``version`` and a working ``validate-ir`` command (which exercises
the IR schema plumbing). ``convert`` is a placeholder until the pipeline lands in
Sprint 3.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Annotated

import typer

from code_convertion import __version__
from code_convertion.ir import IR_SCHEMA_VERSION, iter_ir_errors

app = typer.Typer(
    add_completion=False,
    no_args_is_help=True,
    help="Java -> Python code converter (Git-native, AST + IR, LLM-assisted).",
)


@app.command()
def version() -> None:
    """Print the tool and IR schema versions."""
    typer.echo(f"code-convertion {__version__} (IR schema v{IR_SCHEMA_VERSION})")


@app.command("validate-ir")
def validate_ir_cmd(
    path: Annotated[
        Path,
        typer.Argument(exists=True, readable=True, help="Path to an IR JSON document."),
    ],
) -> None:
    """Validate an IR document against the IR JSON Schema."""
    try:
        document = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        typer.echo(f"INVALID: not valid JSON ({exc})")
        raise typer.Exit(code=1) from exc
    errors = iter_ir_errors(document)
    if errors:
        typer.echo(f"INVALID: {len(errors)} error(s)")
        for message in errors:
            typer.echo(f"  - {message}")
        raise typer.Exit(code=1)
    typer.echo(f"VALID: document conforms to IR schema v{IR_SCHEMA_VERSION}")


@app.command()
def convert(
    repo: Annotated[Path, typer.Argument(help="Path to the Java repository.")],
    branch: Annotated[str, typer.Option("--branch", "-b", help="Source branch.")] = "main",
    target: Annotated[
        str,
        typer.Option("--target", "-t", help="Target stack: auto|recommend|fastapi|flask."),
    ] = "auto",
) -> None:
    """Convert a Java repository to Python (implemented from Sprint 3 / M1 onward)."""
    typer.echo(
        f"'convert' is not yet implemented (repo={repo}, branch={branch}, target={target}). "
        "The end-to-end pipeline lands in Sprint 3 (M1)."
    )
    raise typer.Exit(code=3)


def main() -> None:
    """Console-script entry point."""
    app()


if __name__ == "__main__":
    main()
