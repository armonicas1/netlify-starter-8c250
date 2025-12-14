#!/usr/bin/env python3
"""
Validate Netlify static site invariants.
Ensures required files and configurations are present.
"""

import pathlib
import sys

# Expected publish directory from netlify.toml
NETLIFY_EXPECT_PUBLISH = "."


def validate_netlify_static():
    """Validate Netlify static site requirements."""
    repo_root = pathlib.Path.cwd()
    errors = []

    # Check for index.html
    index_html = repo_root / "index.html"
    if not index_html.is_file():
        errors.append(f"Missing required file: {index_html}")

    # Check for netlify.toml
    netlify_toml = repo_root / "netlify.toml"
    if not netlify_toml.is_file():
        errors.append(f"Missing required file: {netlify_toml}")
    else:
        # Validate netlify.toml content
        try:
            if sys.version_info >= (3, 11):
                import tomllib
                with open(netlify_toml, 'rb') as f:
                    config = tomllib.load(f)
            else:
                import tomli
                with open(netlify_toml, 'rb') as f:
                    config = tomli.load(f)

            build_config = config.get("build", {})
            publish_dir = build_config.get("publish")

            if publish_dir != NETLIFY_EXPECT_PUBLISH:
                errors.append(f"netlify.toml publish directory is '{publish_dir}', expected '{NETLIFY_EXPECT_PUBLISH}'")

        except ImportError:
            errors.append("tomli/tomllib not available for TOML parsing")
        except Exception as e:
            errors.append(f"Error parsing netlify.toml: {e}")

    if errors:
        print("❌ Validation failed:")
        for error in errors:
            print(f"  - {error}")
        return False
    else:
        print("✅ All Netlify static site invariants validated successfully")
        return True


if __name__ == "__main__":
    success = validate_netlify_static()
    sys.exit(0 if success else 1)