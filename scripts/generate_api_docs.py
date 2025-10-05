#!/usr/bin/env python3
"""
Generate API documentation from code docstrings.

Usage:
    python scripts/generate_api_docs.py
"""

import subprocess
import sys
from pathlib import Path


def generate_docs():
    """Generate API documentation using pdoc3."""

    # Ensure we're in the project root
    project_root = Path(__file__).parent.parent
    docs_dir = project_root / "docs" / "api"

    # Create docs directories
    toolkit_docs = docs_dir / "toolkit"
    pricing_docs = docs_dir / "pricing"

    toolkit_docs.mkdir(parents=True, exist_ok=True)
    pricing_docs.mkdir(parents=True, exist_ok=True)

    print("Generating API documentation...")

    # Generate toolkit docs
    print("\n📘 Generating toolkit API docs...")
    try:
        subprocess.run([
            "pdoc3",
            "--html",
            "--output-dir", str(toolkit_docs),
            "--force",
            "--template-dir", str(project_root / "docs" / ".templates" / "pdoc"),
            "ravenswood"
        ], cwd=str(project_root / "toolkit"), check=True)
        print("   ✓ Toolkit API docs generated")
    except subprocess.CalledProcessError as e:
        print(f"   ✗ Failed to generate toolkit docs: {e}", file=sys.stderr)
        return False
    except FileNotFoundError:
        print("   ⚠ pdoc3 not installed. Run: pip install pdoc3")
        print("   Skipping API doc generation...")

    # Generate pricing docs
    print("\n📗 Generating pricing API docs...")
    try:
        subprocess.run([
            "pdoc3",
            "--html",
            "--output-dir", str(pricing_docs),
            "--force",
            "pricing"
        ], cwd=str(project_root), check=True)
        print("   ✓ Pricing API docs generated")
    except subprocess.CalledProcessError as e:
        print(f"   ✗ Failed to generate pricing docs: {e}", file=sys.stderr)
        return False
    except FileNotFoundError:
        print("   ⚠ pdoc3 not installed. Run: pip install pdoc3")
        print("   Skipping API doc generation...")

    print("\n✓ API documentation generation complete")
    print(f"  View at: {docs_dir}")

    return True


if __name__ == "__main__":
    success = generate_docs()
    sys.exit(0 if success else 1)
