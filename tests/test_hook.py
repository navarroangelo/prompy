#!/usr/bin/env python3
"""
Tests for the Prompy SessionStart hook.

Verifies:
- Mode resolution precedence (env > file > default)
- Mode validation and fallback
- "off" mode produces no output
- JSON output schema
- Template token substitution
- Bypass list completeness in the injected context
- Graceful handling of missing template / unset plugin root
- Hook completes quickly (<500ms)
"""
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

REPO = Path(__file__).parent.parent
HOOK = REPO / "hooks" / "prompy-context.sh"


def run_hook(mode_env=None, mode_file=None, plugin_root=None, home=None):
    """Run the hook script with a controlled environment.

    mode_env:    if set, exports PROMPY_MODE=<value>; if None, PROMPY_MODE is unset
    mode_file:   if set, writes <value> to $HOME/.claude/prompy-mode before running
    plugin_root: defaults to the repo root; pass empty string to unset
    home:        defaults to a fresh tempdir to isolate file-based mode tests

    Returns: subprocess.CompletedProcess with stdout/stderr/returncode.
    """
    env = {
        "PATH": os.environ["PATH"],
        # Inherit the python interpreter resolution path
    }

    if plugin_root is None:
        env["CLAUDE_PLUGIN_ROOT"] = str(REPO)
    elif plugin_root != "":
        env["CLAUDE_PLUGIN_ROOT"] = plugin_root
    # If plugin_root == "", omit CLAUDE_PLUGIN_ROOT entirely

    if mode_env is not None:
        env["PROMPY_MODE"] = mode_env

    # Always use an isolated HOME so tests don't read the developer's real
    # ~/.claude/prompy-mode file
    if home is None:
        home = tempfile.mkdtemp(prefix="prompy-test-home-")
    env["HOME"] = home

    if mode_file is not None:
        claude_dir = Path(home) / ".claude"
        claude_dir.mkdir(parents=True, exist_ok=True)
        (claude_dir / "prompy-mode").write_text(mode_file)

    result = subprocess.run(
        ["bash", str(HOOK)],
        env=env,
        capture_output=True,
        text=True,
        timeout=5,
    )
    return result


def parse_output(result):
    """Parse hook stdout as JSON. Returns None if empty."""
    if not result.stdout.strip():
        return None
    return json.loads(result.stdout)


# ------------ Mode resolution tests ------------

def test_default_mode_is_co_pilot():
    """With no env var and no file, default mode is co-pilot."""
    r = run_hook()
    assert r.returncode == 0
    data = parse_output(r)
    assert data is not None
    ctx = data["hookSpecificOutput"]["additionalContext"]
    assert "session is in: **co-pilot**" in ctx, "Expected co-pilot default"


def test_env_var_sets_mode():
    """PROMPY_MODE=auto-pilot is honored."""
    r = run_hook(mode_env="auto-pilot")
    assert r.returncode == 0
    data = parse_output(r)
    assert "session is in: **auto-pilot**" in data["hookSpecificOutput"]["additionalContext"]


def test_file_sets_mode():
    """~/.claude/prompy-mode = auto-pilot is honored when env unset."""
    r = run_hook(mode_file="auto-pilot")
    assert r.returncode == 0
    data = parse_output(r)
    assert "session is in: **auto-pilot**" in data["hookSpecificOutput"]["additionalContext"]


def test_env_overrides_file():
    """PROMPY_MODE env var takes precedence over the file."""
    r = run_hook(mode_env="co-pilot", mode_file="auto-pilot")
    assert r.returncode == 0
    data = parse_output(r)
    assert "session is in: **co-pilot**" in data["hookSpecificOutput"]["additionalContext"]


def test_off_produces_no_output():
    """PROMPY_MODE=off makes the hook silent (no JSON emitted)."""
    r = run_hook(mode_env="off")
    assert r.returncode == 0
    assert r.stdout.strip() == "", f"Expected empty stdout, got: {r.stdout!r}"


def test_off_via_file_produces_no_output():
    """~/.claude/prompy-mode = off also makes the hook silent."""
    r = run_hook(mode_file="off")
    assert r.returncode == 0
    assert r.stdout.strip() == "", f"Expected empty stdout, got: {r.stdout!r}"


def test_invalid_mode_falls_back_to_co_pilot():
    """An unknown PROMPY_MODE value falls back to co-pilot, not failure."""
    r = run_hook(mode_env="not-a-real-mode")
    assert r.returncode == 0
    data = parse_output(r)
    assert "session is in: **co-pilot**" in data["hookSpecificOutput"]["additionalContext"]


def test_file_with_whitespace_is_tolerated():
    """Mode file with trailing newline / spaces is still honored."""
    r = run_hook(mode_file="auto-pilot\n")
    assert r.returncode == 0
    data = parse_output(r)
    assert "session is in: **auto-pilot**" in data["hookSpecificOutput"]["additionalContext"]


# ------------ Defensive / failure-mode tests ------------

def test_unset_plugin_root_produces_no_output():
    """If CLAUDE_PLUGIN_ROOT is not set, hook exits silently."""
    r = run_hook(plugin_root="")
    assert r.returncode == 0
    assert r.stdout.strip() == "", "Hook should be silent when CLAUDE_PLUGIN_ROOT is unset"


def test_bad_plugin_root_produces_no_output():
    """If CLAUDE_PLUGIN_ROOT points somewhere with no template, hook exits silently."""
    r = run_hook(plugin_root="/nonexistent/path/that/cannot/exist")
    assert r.returncode == 0
    assert r.stdout.strip() == "", "Hook should be silent when template is missing"


def test_unset_home_still_produces_valid_output():
    """With HOME unset (e.g., daemon contexts), hook still produces valid output using the default mode."""
    env = {
        "PATH": os.environ["PATH"],
        "CLAUDE_PLUGIN_ROOT": str(REPO),
    }
    # Explicitly omit HOME and PROMPY_MODE
    result = subprocess.run(
        ["bash", str(HOOK)],
        env=env,
        capture_output=True,
        text=True,
        timeout=5,
    )
    assert result.returncode == 0, f"Hook should not fail with unset HOME (stderr: {result.stderr})"
    # Should still produce valid JSON output (file lookup skipped, falls to default)
    data = json.loads(result.stdout)
    ctx = data["hookSpecificOutput"]["additionalContext"]
    assert "session is in: **co-pilot**" in ctx, "Expected default co-pilot when HOME unset"


# ------------ Output schema tests ------------

def test_output_is_valid_json():
    """Hook output is parseable JSON."""
    r = run_hook()
    data = parse_output(r)
    assert isinstance(data, dict)


def test_output_has_correct_schema():
    """Hook output matches Claude Code's SessionStart hook schema."""
    r = run_hook()
    data = parse_output(r)
    assert "hookSpecificOutput" in data
    hso = data["hookSpecificOutput"]
    assert hso["hookEventName"] == "SessionStart"
    assert "additionalContext" in hso
    assert isinstance(hso["additionalContext"], str)
    assert len(hso["additionalContext"]) > 100  # non-trivial content


# ------------ Template substitution tests ------------

def test_template_mode_token_replaced():
    """{MODE} placeholder is replaced with the active mode."""
    r = run_hook(mode_env="auto-pilot")
    ctx = parse_output(r)["hookSpecificOutput"]["additionalContext"]
    assert "{MODE}" not in ctx, "Found unreplaced {MODE} token in injected context"


def test_template_plugin_root_token_replaced():
    """{CLAUDE_PLUGIN_ROOT} placeholder is replaced with the actual path."""
    r = run_hook()
    ctx = parse_output(r)["hookSpecificOutput"]["additionalContext"]
    assert "{CLAUDE_PLUGIN_ROOT}" not in ctx, "Found unreplaced {CLAUDE_PLUGIN_ROOT} token"
    assert str(REPO) in ctx, "Plugin root path not substituted into context"


# ------------ Behavioral spec coverage tests ------------

def test_context_documents_co_pilot_behavior():
    """Injected context has co-pilot mode instructions."""
    r = run_hook()
    ctx = parse_output(r)["hookSpecificOutput"]["additionalContext"]
    assert "Co-pilot mode behavior" in ctx


def test_context_documents_auto_pilot_behavior():
    """Injected context has auto-pilot mode instructions."""
    r = run_hook()
    ctx = parse_output(r)["hookSpecificOutput"]["additionalContext"]
    assert "Auto-pilot mode behavior" in ctx


def test_context_documents_intervention_threshold():
    """Injected context has the C-and-below intervention rule."""
    r = run_hook()
    ctx = parse_output(r)["hookSpecificOutput"]["additionalContext"]
    assert "Intervention threshold" in ctx
    # C/D/F trigger, A/B silent
    assert "C, D, or F" in ctx
    assert "silent passthrough" in ctx


def test_context_documents_all_bypass_prefixes():
    """All three bypass prefixes (*, /, #) are documented."""
    r = run_hook()
    ctx = parse_output(r)["hookSpecificOutput"]["additionalContext"]
    assert "starts with `*`" in ctx, "Missing * bypass"
    assert "starts with `#`" in ctx, "Missing # bypass (Claude Code memorize)"
    assert "starts with `/`" in ctx, "Missing / bypass (slash command)"


def test_context_documents_use_case_priorities():
    """All 5 use-cases have enrichment priority guidance."""
    r = run_hook()
    ctx = parse_output(r)["hookSpecificOutput"]["additionalContext"]
    for use_case in ["coding", "writing", "creative", "strategy", "other"]:
        assert use_case in ctx.lower(), f"Use-case '{use_case}' missing from context"


def test_context_points_to_deep_dive_skill():
    """Context references the deep-dive skill at /prompy:prompy."""
    r = run_hook()
    ctx = parse_output(r)["hookSpecificOutput"]["additionalContext"]
    assert "/prompy:prompy" in ctx
    assert "skills/prompy/SKILL.md" in ctx


def test_context_points_to_mode_toggle_skill():
    """Context references the mode toggle at /prompy:mode."""
    r = run_hook()
    ctx = parse_output(r)["hookSpecificOutput"]["additionalContext"]
    assert "/prompy:mode" in ctx
    assert "skills/mode/SKILL.md" in ctx


# ------------ Performance test ------------

def test_hook_completes_under_500ms():
    """Hook execution should be well under 500ms (target: <100ms)."""
    start = time.perf_counter()
    r = run_hook()
    elapsed = (time.perf_counter() - start) * 1000  # ms
    assert r.returncode == 0
    assert elapsed < 500, f"Hook took {elapsed:.0f}ms, expected < 500ms"


# ------------ Test runner ------------

def run_all_tests():
    tests = [t for name, t in globals().items() if name.startswith("test_") and callable(t)]
    print(f"Running {len(tests)} hook tests...\n")

    failed = []
    for test in tests:
        try:
            test()
            print(f"  ✓ {test.__name__}")
        except AssertionError as e:
            print(f"  ✗ {test.__name__}: {e}")
            failed.append((test.__name__, str(e)))
        except Exception as e:
            print(f"  ✗ {test.__name__}: unexpected {type(e).__name__}: {e}")
            failed.append((test.__name__, str(e)))

    print()
    if failed:
        print(f"FAILED: {len(failed)}/{len(tests)} tests failed")
        for name, error in failed:
            print(f"  - {name}: {error}")
        return 1
    print(f"PASSED: all {len(tests)} hook tests")
    return 0


if __name__ == "__main__":
    sys.exit(run_all_tests())
