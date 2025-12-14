#!/usr/bin/env python3
"""
Generate Copilot instructions for the workspace.
Scans the repository for common files and generates guidance.
"""

import argparse
import json
import pathlib
import re
from typing import Dict, List, Optional


class Discovery:
    def __init__(self):
        self.package_json_scripts: List[str] = []
        self.workflows: List[str] = []
        self.tooling_files: List[str] = []
        self.netlify_config: Optional[Dict] = None
        self.has_readme = False
        self.has_contributing = False

    def discover(self, repo_root: pathlib.Path) -> None:
        """Discover repository structure and configuration."""
        # Check for README and CONTRIBUTING
        self.has_readme = (repo_root / "README.md").exists()
        self.has_contributing = (repo_root / "CONTRIBUTING.md").exists()

        # Check for package.json
        package_json = repo_root / "package.json"
        if package_json.exists():
            try:
                with open(package_json, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.package_json_scripts = list(data.get("scripts", {}).keys())
            except (json.JSONDecodeError, IOError):
                pass

        # Check for workflows
        workflows_dir = repo_root / ".github" / "workflows"
        if workflows_dir.exists():
            self.workflows = [f.name for f in workflows_dir.glob("*.yml")]

        # Check for tooling files
        tooling_patterns = [
            "pyproject.toml", "tsconfig.json", "ruff.toml", "mypy.ini",
            "Makefile", "Taskfile.yml", ".eslintrc*", ".prettierrc*"
        ]
        for pattern in tooling_patterns:
            if list(repo_root.glob(pattern)):
                self.tooling_files.append(pattern)

        # Check for Netlify config
        netlify_toml = repo_root / "netlify.toml"
        if netlify_toml.exists():
            self.netlify_config = {"exists": True}
            try:
                import tomllib
                with open(netlify_toml, 'rb') as f:
                    data = tomllib.load(f)
                    build_config = data.get("build", {})
                    self.netlify_config.update({
                        "publish": build_config.get("publish"),
                        "command": build_config.get("command")
                    })
            except ImportError:
                # tomllib not available in older Python
                pass
            except Exception:
                pass


def render_md(discovery: Discovery) -> str:
    """Render the discovery results as Markdown."""
    lines = []

    # Header
    lines.append("# Copilot Chat instructions (workspace-wide)")
    lines.append("")

    # TL;DR
    lines.append("## TL;DR — read these first")
    read_items = []
    if discovery.has_readme:
        read_items.append("`README.md`")
    read_items.extend(["`docs/**`", "`CONTRIBUTING.md`", "`.github/workflows/**`"])
    lines.append(f"- Read (in order): {', '.join(read_items)}. Mirror CI commands for builds/tests.")
    lines.append("- Also search for and obey existing agent guidance files:")
    lines.append("  - glob: **/{.github/copilot-instructions.md,AGENT*.md,CLAUDE.md,.cursorrules,.windsurfrules,.clinerules,.cursor/rules/**,.windsurf/rules/**,README.md}")
    lines.append("")

    # Scope
    lines.append("## Scope & what to change")
    lines.append("- Make minimal, local changes. Prefer small, incremental PRs scoped to the owning package/service.")
    lines.append("- Preserve public contracts (HTTP routes, RPC schemas, events). If you must change them, update dependents and call out breaking changes in the PR.")
    lines.append("")

    # Where things live
    lines.append("## Where things live (quick map)")
    lines.append("- CI: `.github/workflows/**` (use the same run/steps as CI)")
    if discovery.package_json_scripts:
        lines.append("- Build scripts: `package.json` scripts, `Makefile`, `Taskfile.yml`")
    if discovery.tooling_files:
        lines.append(f"- Tooling: {', '.join(discovery.tooling_files)}")
    lines.append("- Config & integrations: `config/**`, `helm/**`, `terraform/**`, `.env.example`, `clients/**` or `adapters/**`.")
    lines.append("")

    # Critical workflows
    lines.append("## Critical workflows to replicate locally")
    lines.append("- Prefer the exact CI command when possible. If multiple candidates exist, list them in your PR description and state which you executed locally.")
    lines.append("- Always run: build → unit tests → lint/format before proposing refactors.")
    lines.append("")

    # Project conventions
    lines.append("## Project-specific conventions")
    lines.append("- Follow the nearest module's patterns (naming, error handling, logging, DI). Copy style from recent, accepted PRs in the same module.")
    lines.append("- Keep diffs minimal: avoid drive-by formatting or dependency bumps unless required and justified.")
    lines.append("- New/changed tests should use the repository's test harness and appear adjacent to the code changed.")
    lines.append("")

    # Integration
    lines.append("## Integration & external services")
    lines.append("- When changing integration code: update mocks/recordings and the README section describing required env vars.")
    lines.append("- Document any new secrets, permissions, or required cloud resources in `.github/README` or the affected service README.")
    lines.append("")

    # Netlify notes
    if discovery.netlify_config:
        lines.append("## Netlify / static SPA notes")
        lines.append("- This repo uses Netlify static hosting. Check `netlify.toml` for `[build].publish` and follow the deployment command(s) in `.github/workflows/**`.")
        lines.append("- Use Netlify CLI when needed: `npx netlify sites:create`, `npx netlify deploy --dir=build --prod`.")
        lines.append("- There's a CI invariant check: `scripts/validate_netlify_static.py` (CI workflow: `.github/workflows/validate-netlify-static.yml`). Run it locally or ensure `index.html` and `netlify.toml` are correct before merging.")
        lines.append("- If Netlify CLI warns about Node engine versions, prefer Node >=20.12.2 for CLI compatibility.")
        lines.append("")

    # Merging guidance
    lines.append("## When merging / conflicting guidance")
    lines.append("- If multiple instruction files conflict, prefer the more specific (folder-scoped or newer) file. If in doubt, choose the one that mirrors CI and add a short note in the PR.")
    lines.append("")

    # When unsure
    lines.append("## When you're unsure")
    lines.append("- Ask in the PR description what commands you ran and why you chose them. Tag a relevant owner or area reviewer.")
    lines.append("")

    # Footer
    lines.append("---")
    lines.append("")
    lines.append("Generated with `tools/gen_copilot_instructions.py` (run locally to refresh discovery results).")

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Generate Copilot instructions")
    parser.add_argument("--output", "-o", type=pathlib.Path, default=pathlib.Path(".github/copilot-instructions.md"),
                       help="Output file path")
    args = parser.parse_args()

    repo_root = pathlib.Path.cwd()
    discovery = Discovery()
    discovery.discover(repo_root)

    output_content = render_md(discovery)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(output_content, encoding='utf-8')

    print(f"Generated Copilot instructions at {args.output}")


if __name__ == "__main__":
    main()