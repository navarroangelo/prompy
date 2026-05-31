#!/usr/bin/env python3
"""
Schema and structural tests for the Prompy plugin.

Verifies:
- plugin.json, marketplace.json, hooks/hooks.json are valid JSON
- Required fields are present
- Version consistency across manifests
- SKILL.md frontmatter parses and has all required fields
- All reference files cited by SKILL.md exist
- LICENSE is MIT with the expected copyright holder
"""
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).parent.parent


def load_json(path):
    """Load JSON from a file path relative to repo root."""
    return json.loads((REPO / path).read_text())


def parse_frontmatter(skill_md_path):
    """Extract and parse YAML frontmatter from a SKILL.md file."""
    content = (REPO / skill_md_path).read_text()
    match = re.match(r"^---\n(.*?)\n---", content, re.DOTALL)
    if not match:
        raise ValueError(f"No frontmatter found in {skill_md_path}")
    try:
        import yaml
        return yaml.safe_load(match.group(1))
    except ImportError:
        # Fallback: minimal parser for the fields we care about
        fm = {}
        for line in match.group(1).split("\n"):
            if ":" not in line:
                continue
            k, _, v = line.partition(":")
            fm[k.strip()] = v.strip()
        return fm


# ------------ plugin.json tests ------------

def test_plugin_json_valid():
    """plugin.json is valid JSON."""
    p = load_json(".claude-plugin/plugin.json")
    assert isinstance(p, dict)


def test_plugin_json_required_fields():
    """plugin.json has all required fields."""
    p = load_json(".claude-plugin/plugin.json")
    for field in ("name", "version", "description", "author"):
        assert field in p, f"plugin.json missing required field: {field}"


def test_plugin_json_no_legacy_fields():
    """plugin.json does not contain non-standard 'skills' or 'hooks' string fields."""
    p = load_json(".claude-plugin/plugin.json")
    # Auto-discovery handles these; explicit fields were a v0.1 mistake
    assert "skills" not in p, "plugin.json should not have a 'skills' field (use auto-discovery)"
    assert "hooks" not in p, "plugin.json should not have a 'hooks' field (use auto-discovery)"


def test_plugin_json_name():
    """plugin.json name is 'prompy'."""
    p = load_json(".claude-plugin/plugin.json")
    assert p["name"] == "prompy"


def test_plugin_json_license_mit():
    """License is MIT."""
    p = load_json(".claude-plugin/plugin.json")
    assert p.get("license") == "MIT"


# ------------ marketplace.json tests ------------

def test_marketplace_json_valid():
    """marketplace.json is valid JSON."""
    m = load_json(".claude-plugin/marketplace.json")
    assert isinstance(m, dict)


def test_marketplace_json_required_fields():
    """marketplace.json has name, description, owner, plugins[]."""
    m = load_json(".claude-plugin/marketplace.json")
    for field in ("name", "description", "owner", "plugins"):
        assert field in m, f"marketplace.json missing: {field}"
    assert len(m["plugins"]) >= 1, "marketplace.json has no plugin entries"


def test_marketplace_plugin_entry_has_version():
    """The plugin entry inside marketplace.json has a version."""
    m = load_json(".claude-plugin/marketplace.json")
    plugin = m["plugins"][0]
    assert "version" in plugin, "marketplace plugin entry missing version"


# ------------ Cross-manifest consistency ------------

def test_versions_match_across_manifests():
    """plugin.json and marketplace.json's plugin entry agree on version."""
    p = load_json(".claude-plugin/plugin.json")
    m = load_json(".claude-plugin/marketplace.json")
    assert p["version"] == m["plugins"][0]["version"], \
        f"Version mismatch: plugin.json={p['version']}, marketplace.json={m['plugins'][0]['version']}"


def test_names_match_across_manifests():
    """Plugin name is consistent."""
    p = load_json(".claude-plugin/plugin.json")
    m = load_json(".claude-plugin/marketplace.json")
    assert p["name"] == m["plugins"][0]["name"] == "prompy"


def test_repositories_match():
    """Repository URL is consistent."""
    p = load_json(".claude-plugin/plugin.json")
    m = load_json(".claude-plugin/marketplace.json")
    assert p["repository"] == m["plugins"][0]["repository"]


# ------------ hooks.json tests ------------

def test_hooks_json_valid():
    """hooks/hooks.json is valid JSON."""
    h = load_json("hooks/hooks.json")
    assert isinstance(h, dict)


def test_hooks_json_session_start_registered():
    """SessionStart hook is registered."""
    h = load_json("hooks/hooks.json")
    assert "hooks" in h
    assert "SessionStart" in h["hooks"], "SessionStart hook event not registered"
    sess = h["hooks"]["SessionStart"]
    assert len(sess) >= 1
    assert "hooks" in sess[0]
    assert sess[0]["hooks"][0]["type"] == "command"


def test_hook_command_uses_plugin_root_var():
    """Hook command uses ${CLAUDE_PLUGIN_ROOT} for portability."""
    h = load_json("hooks/hooks.json")
    cmd = h["hooks"]["SessionStart"][0]["hooks"][0]["command"]
    assert "${CLAUDE_PLUGIN_ROOT}" in cmd


# ------------ SKILL.md tests (prompy deep-dive) ------------

def test_prompy_skill_frontmatter_required_fields():
    """skills/prompy/SKILL.md frontmatter has all required fields."""
    fm = parse_frontmatter("skills/prompy/SKILL.md")
    for field in ("name", "description", "version", "argument-hint", "allowed-tools"):
        assert field in fm, f"skills/prompy/SKILL.md frontmatter missing: {field}"


def test_prompy_skill_name():
    """skills/prompy/SKILL.md has name 'prompy'."""
    fm = parse_frontmatter("skills/prompy/SKILL.md")
    assert fm["name"] == "prompy"


def test_prompy_skill_description_has_trigger_phrases():
    """Description includes specific trigger phrases for activation."""
    fm = parse_frontmatter("skills/prompy/SKILL.md")
    desc = fm["description"]
    assert "/prompy" in desc
    assert "deep" in desc.lower() or "report card" in desc.lower()


# ------------ SKILL.md tests (mode toggle) ------------

def test_mode_skill_frontmatter_required_fields():
    """skills/mode/SKILL.md frontmatter has all required fields."""
    fm = parse_frontmatter("skills/mode/SKILL.md")
    for field in ("name", "description", "version", "argument-hint", "allowed-tools"):
        assert field in fm, f"skills/mode/SKILL.md frontmatter missing: {field}"


def test_mode_skill_name():
    """skills/mode/SKILL.md has name 'mode'."""
    fm = parse_frontmatter("skills/mode/SKILL.md")
    assert fm["name"] == "mode"


def test_mode_skill_description_mentions_three_modes():
    """Mode skill description mentions all three modes."""
    fm = parse_frontmatter("skills/mode/SKILL.md")
    desc = fm["description"]
    assert "auto-pilot" in desc
    assert "co-pilot" in desc
    assert "off" in desc


# ------------ Reference file integrity ------------

REQUIRED_REFERENCES = [
    "claude-prompting-principles.md",
    "scoring-rubric.md",
    "mode-matrix.md",
    "output-templates.md",
    "prompt-patterns.md",
]


def test_all_reference_files_exist():
    """All 5 reference files exist at skills/prompy/references/."""
    for ref in REQUIRED_REFERENCES:
        path = REPO / "skills" / "prompy" / "references" / ref
        assert path.is_file(), f"Missing reference file: {path}"


def test_skill_references_resolve():
    """Every 'references/X.md' citation in SKILL.md points to an existing file."""
    skill = (REPO / "skills" / "prompy" / "SKILL.md").read_text()
    cited = set(re.findall(r"references/([a-zA-Z_-]+\.md)", skill))
    for ref in cited:
        path = REPO / "skills" / "prompy" / "references" / ref
        assert path.is_file(), f"SKILL.md cites missing reference: {ref}"


def test_hook_template_references_resolve():
    """Every '{CLAUDE_PLUGIN_ROOT}/skills/.../X.md' citation in the hook template resolves."""
    template = (REPO / "hooks" / "prompy-context.md").read_text()
    cited = re.findall(r"\{CLAUDE_PLUGIN_ROOT\}/(\S+\.md)", template)
    for rel_path in cited:
        path = REPO / rel_path
        assert path.is_file(), f"Hook template cites missing file: {rel_path}"


# ------------ Hook script tests ------------

def test_hook_script_executable():
    """hooks/prompy-context.sh is executable."""
    script = REPO / "hooks" / "prompy-context.sh"
    assert script.is_file()
    import os
    assert os.access(script, os.X_OK), "Hook script is not executable"


def test_hook_script_has_python_fallback():
    """Hook script tries python3 then python (Windows compat)."""
    script = (REPO / "hooks" / "prompy-context.sh").read_text()
    assert "command -v python3" in script
    assert "command -v python" in script
    assert "PYTHON=python3" in script
    assert "PYTHON=python" in script


# ------------ LICENSE tests ------------

def test_license_is_mit():
    """LICENSE file declares MIT and names the copyright holder."""
    lic = (REPO / "LICENSE").read_text()
    assert "MIT License" in lic
    assert "Marcel Angelo Navarro" in lic


# ------------ Test runner ------------

def run_all_tests():
    tests = [t for name, t in globals().items() if name.startswith("test_") and callable(t)]
    print(f"Running {len(tests)} schema tests...\n")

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
        print(f"FAILED: {len(failed)}/{len(tests)} schema tests failed")
        for name, error in failed:
            print(f"  - {name}: {error}")
        return 1
    print(f"PASSED: all {len(tests)} schema tests")
    return 0


if __name__ == "__main__":
    sys.exit(run_all_tests())
