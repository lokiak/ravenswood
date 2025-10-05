#!/usr/bin/env python3
"""
Check for missing docstrings in Python files.

Usage:
    python scripts/check_docstrings.py [files...]

If no files specified, checks all .py files in toolkit/ravenswood/
"""

import ast
import sys
from pathlib import Path
from typing import List, Tuple


def has_docstring(node) -> bool:
    """Check if AST node has a docstring."""
    return ast.get_docstring(node) is not None


def check_file(filepath: Path) -> List[Tuple[int, str, str]]:
    """
    Check a single Python file for missing docstrings.

    Args:
        filepath: Path to Python file

    Returns:
        List of (line_number, name, node_type) tuples for missing docstrings
    """
    try:
        with open(filepath) as f:
            tree = ast.parse(f.read(), filename=str(filepath))
    except SyntaxError as e:
        print(f"Syntax error in {filepath}: {e}", file=sys.stderr)
        return []

    issues = []

    for node in ast.walk(tree):
        # Check module-level docstring
        if isinstance(node, ast.Module):
            if not has_docstring(node):
                issues.append((1, str(filepath), "module"))

        # Check functions (skip private functions starting with _)
        elif isinstance(node, ast.FunctionDef):
            if not node.name.startswith('_') and not has_docstring(node):
                issues.append((node.lineno, node.name, "function"))

        # Check classes
        elif isinstance(node, ast.ClassDef):
            if not has_docstring(node):
                issues.append((node.lineno, node.name, "class"))

    return issues


def main(files: List[str] = None):
    """
    Main function to check docstrings.

    Args:
        files: List of files to check, or None to check all
    """
    project_root = Path(__file__).parent.parent

    if files:
        file_paths = [Path(f) for f in files]
    else:
        # Check all .py files in toolkit
        toolkit_path = project_root / "toolkit" / "ravenswood"
        file_paths = list(toolkit_path.rglob("*.py"))

    all_issues = []

    for filepath in file_paths:
        if not filepath.exists():
            print(f"File not found: {filepath}", file=sys.stderr)
            continue

        issues = check_file(filepath)
        all_issues.extend([
            (filepath, line, name, node_type)
            for line, name, node_type in issues
        ])

    if all_issues:
        print("\nMissing docstrings found:\n")

        for filepath, line, name, node_type in all_issues:
            rel_path = filepath.relative_to(project_root) if filepath.is_absolute() else filepath
            print(f"  {rel_path}:{line} - {node_type} '{name}' missing docstring")

        print(f"\nTotal: {len(all_issues)} missing docstrings")
        return 1
    else:
        print("✓ All checked files have proper docstrings")
        return 0


if __name__ == "__main__":
    files = sys.argv[1:] if len(sys.argv) > 1 else None
    sys.exit(main(files))
