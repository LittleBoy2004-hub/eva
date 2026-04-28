"""Code assistance — writing, debugging, and explaining code."""

from __future__ import annotations

import logging
import subprocess
import sys
from pathlib import Path

logger = logging.getLogger(__name__)


def run_python_code(code: str) -> str:
    """Execute Python code and return the output."""
    try:
        result = subprocess.run(
            [sys.executable, "-c", code],
            capture_output=True,
            text=True,
            timeout=30,
        )
        output = result.stdout
        if result.stderr:
            output += f"\nSTDERR:\n{result.stderr}"
        if result.returncode != 0:
            output += f"\n(Exit code: {result.returncode})"
        return output.strip() or "(No output)"
    except subprocess.TimeoutExpired:
        return "Code execution timed out (30s limit)."
    except Exception as e:
        return f"Execution error: {e}"


def run_shell_command(command: str) -> str:
    """Run a shell command and return the output."""
    try:
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=30,
        )
        output = result.stdout
        if result.stderr:
            output += f"\nSTDERR:\n{result.stderr}"
        return output.strip() or "(No output)"
    except subprocess.TimeoutExpired:
        return "Command timed out (30s limit)."
    except Exception as e:
        return f"Command error: {e}"


def save_code_to_file(
    filename: str,
    code: str,
    output_dir: str = "~/Documents/code",
) -> str:
    """Save code to a file."""
    output_path = Path(output_dir).expanduser() / filename
    output_path.parent.mkdir(parents=True, exist_ok=True)

    try:
        with open(output_path, "w") as f:
            f.write(code)
        return f"Code saved to: {output_path}"
    except Exception as e:
        return f"Failed to save code: {e}"


def analyze_python_file(file_path: str) -> str:
    """Perform basic static analysis on a Python file."""
    path = Path(file_path).expanduser()
    if not path.exists():
        return f"File not found: {file_path}"

    try:
        with open(path) as f:
            code = f.read()

        lines = code.split("\n")
        total_lines = len(lines)
        blank_lines = sum(1 for line in lines if not line.strip())
        comment_lines = sum(1 for line in lines if line.strip().startswith("#"))

        imports = [line.strip() for line in lines if line.strip().startswith(("import ", "from "))]

        functions = [
            line.strip()
            for line in lines
            if line.strip().startswith("def ")
        ]
        classes = [
            line.strip()
            for line in lines
            if line.strip().startswith("class ")
        ]

        report = [
            f"Analysis of {path.name}:",
            f"  Total lines: {total_lines}",
            f"  Blank lines: {blank_lines}",
            f"  Comment lines: {comment_lines}",
            f"  Imports: {len(imports)}",
            f"  Functions: {len(functions)}",
            f"  Classes: {len(classes)}",
        ]

        if functions:
            report.append("\n  Functions:")
            for func in functions[:20]:
                report.append(f"    {func}")

        if classes:
            report.append("\n  Classes:")
            for cls in classes[:10]:
                report.append(f"    {cls}")

        return "\n".join(report)
    except Exception as e:
        return f"Analysis error: {e}"
