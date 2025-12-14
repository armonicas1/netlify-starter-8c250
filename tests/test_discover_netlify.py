"""Test the Copilot instructions generator."""

import pytest
import pathlib
import json
from tools.gen_copilot_instructions import Discovery, render_md


def test_discover_netlify(tmp_path):
    """Test discovery of Netlify configuration."""
    # Create mock files
    (tmp_path / "README.md").write_text("# Test Repo")
    (tmp_path / "package.json").write_text('{"scripts": {"build": "echo build", "test": "echo test"}}')

    # Create netlify.toml
    netlify_content = """
[build]
publish = "."
command = "echo 'No build step required for static site'"
"""
    (tmp_path / "netlify.toml").write_text(netlify_content)

    # Create workflows
    workflows_dir = tmp_path / ".github" / "workflows"
    workflows_dir.mkdir(parents=True)
    (workflows_dir / "test.yml").write_text("name: Test")

    # Discover
    discovery = Discovery()
    discovery.discover(tmp_path)

    # Assertions
    assert discovery.has_readme is True
    assert "build" in discovery.package_json_scripts
    assert "test" in discovery.package_json_scripts
    assert "test.yml" in discovery.workflows
    assert discovery.netlify_config is not None
    assert discovery.netlify_config.get("publish") == "."


def test_render_md():
    """Test Markdown rendering."""
    discovery = Discovery()
    discovery.has_readme = True
    discovery.package_json_scripts = ["build", "test"]
    discovery.workflows = ["ci.yml"]
    discovery.netlify_config = {"exists": True, "publish": "."}

    md = render_md(discovery)

    assert "# Copilot Chat instructions" in md
    assert "README.md" in md
    assert "Netlify / static SPA notes" in md