"""Test the Netlify static validator."""

import pytest
import pathlib
from scripts.validate_netlify_static import validate_netlify_static, NETLIFY_EXPECT_PUBLISH


def test_validate_netlify_static_success(tmp_path, monkeypatch):
    """Test successful validation."""
    # Change to tmp_path
    monkeypatch.chdir(tmp_path)

    # Create required files
    (tmp_path / "index.html").write_text("<html></html>")

    netlify_content = f"""
[build]
publish = "{NETLIFY_EXPECT_PUBLISH}"
command = "echo 'No build step required'"
"""
    (tmp_path / "netlify.toml").write_text(netlify_content)

    # Should succeed
    assert validate_netlify_static() is True


def test_validate_netlify_static_missing_index(tmp_path, monkeypatch, capsys):
    """Test validation fails when index.html is missing."""
    monkeypatch.chdir(tmp_path)

    # Create netlify.toml but no index.html
    netlify_content = f"""
[build]
publish = "{NETLIFY_EXPECT_PUBLISH}"
"""
    (tmp_path / "netlify.toml").write_text(netlify_content)

    # Should fail
    assert validate_netlify_static() is False
    captured = capsys.readouterr()
    assert "Missing required file" in captured.out
    assert "index.html" in captured.out


def test_validate_netlify_static_wrong_publish(tmp_path, monkeypatch, capsys):
    """Test validation fails when publish directory is wrong."""
    monkeypatch.chdir(tmp_path)

    # Create files
    (tmp_path / "index.html").write_text("<html></html>")

    netlify_content = """
[build]
publish = "dist"
command = "echo 'build command'"
"""
    (tmp_path / "netlify.toml").write_text(netlify_content)

    # Should fail
    assert validate_netlify_static() is False
    captured = capsys.readouterr()
    assert "publish directory is 'dist'" in captured.out