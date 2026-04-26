"""
Claude Code SDK Example
========================
The SDK lets you control Claude Code programmatically from your own scripts —
useful for CI/CD pipelines, automated quality checks, and batch processing.

HOW TO RUN:
  pip install anthropic
  python sdk_example.py

NOTE: The Claude Code SDK API may vary — check the latest docs at:
  https://docs.anthropic.com/en/docs/claude-code/sdk
"""

# ─── STEP 1: What the SDK Is For ──────────────────────────────────────────────
# Instead of typing tasks into the Claude Code terminal, your code sends tasks
# programmatically. Claude Code runs as a subprocess and returns the results.

# Use cases:
# - Run automated code review on every PR in CI/CD
# - Batch process many files (e.g., add docstrings to 100 functions)
# - Build a custom web UI on top of Claude Code
# - Quality gates that block merges if issues are found

# ─── STEP 2: Single Task Run ──────────────────────────────────────────────────

import subprocess
import sys
import os


def run_claude_task(prompt: str, cwd: str = None) -> str:
    """
    Run a single Claude Code task and return the output.

    In production, use the official SDK:
        import anthropic
        sdk = anthropic.ClaudeCode()
        result = sdk.run(prompt=prompt)
        return result.output

    This example uses subprocess as a fallback.
    """
    result = subprocess.run(
        ["claude", "-p", prompt],   # -p flag runs a single task non-interactively
        capture_output=True,
        text=True,
        cwd=cwd or os.getcwd()
    )
    return result.stdout.strip()


# ─── STEP 3: Example — Analyze a File ────────────────────────────────────────

def analyze_file(file_path: str) -> str:
    """Ask Claude Code to analyze a specific file."""
    prompt = f"Analyze @{file_path} and list: 1) what it does, 2) any issues, 3) improvements."
    print(f"Analyzing: {file_path}")
    return run_claude_task(prompt)


# ─── STEP 4: Example — Automated Code Review ─────────────────────────────────

def automated_pr_review(repo_path: str) -> dict:
    """
    Run an automated code review on staged changes.
    Returns a dict with severity categories.
    """
    review = run_claude_task(
        "Review all staged changes (git diff --staged). "
        "Return JSON: {\"critical\": [...], \"important\": [...], \"minor\": [...]}",
        cwd=repo_path
    )

    import json
    try:
        return json.loads(review)
    except json.JSONDecodeError:
        return {"raw": review}


# ─── STEP 5: Example — Batch File Processing ─────────────────────────────────

def add_docstrings_to_files(file_paths: list) -> None:
    """
    Add docstrings to multiple Python files using Claude Code.
    Each file is processed independently.
    """
    for file_path in file_paths:
        print(f"Adding docstrings to: {file_path}")
        result = run_claude_task(
            f"Add Google-style docstrings to all functions and classes in @{file_path} "
            f"that don't already have them. Edit the file directly."
        )
        print(f"  Done: {result[:80]}...")


# ─── STEP 6: Example — CI Quality Gate ───────────────────────────────────────

def ci_quality_check(repo_path: str) -> bool:
    """
    Run a quality check and return True if the code passes, False if it fails.
    Use this in CI/CD to block merges with critical issues.
    """
    result = run_claude_task(
        "Check staged changes for: hardcoded secrets, SQL injection, "
        "missing error handling. Reply with exactly 'PASS' or 'FAIL: <reason>'.",
        cwd=repo_path
    )

    passed = result.strip().startswith("PASS")
    print(f"Quality gate: {'PASSED' if passed else 'FAILED'}")
    if not passed:
        print(f"Reason: {result}")
    return passed


# ─── STEP 7: Run Examples ─────────────────────────────────────────────────────

if __name__ == "__main__":
    print("Claude Code SDK Examples")
    print("=" * 50)
    print()
    print("These examples show patterns for using Claude Code programmatically.")
    print("To run them for real, ensure Claude Code is installed: npm install -g @anthropic-ai/claude-code")
    print()
    print("Example usage:")
    print()
    print("  # Analyze a file")
    print("  result = analyze_file('src/services/auth.py')")
    print()
    print("  # Automated PR review")
    print("  issues = automated_pr_review('/path/to/repo')")
    print()
    print("  # Batch add docstrings")
    print("  add_docstrings_to_files(['service.py', 'utils.py', 'models.py'])")
    print()
    print("  # CI quality gate")
    print("  if not ci_quality_check('/path/to/repo'):")
    print("      sys.exit(1)  # Block the merge")
