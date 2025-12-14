# Copilot Chat instructions (workspace-wide)

## TL;DR — read these first
- Read (in order): `README.md`, `docs/**`, `CONTRIBUTING.md`, and `.github/workflows/**`. Mirror CI commands for builds/tests.
- Also search for and obey existing agent guidance files:
  - glob: **/{.github/copilot-instructions.md,AGENT*.md,CLAUDE.md,.cursorrules,.windsurfrules,.clinerules,.cursor/rules/**,.windsurf/rules/**,README.md}

## Scope & what to change
- Make minimal, local changes. Prefer small, incremental PRs scoped to the owning package/service.
- Preserve public contracts (HTTP routes, RPC schemas, events). If you must change them, update dependents and call out breaking changes in the PR.

## Where things live (quick map)
- CI: `.github/workflows/**` (use the same run/steps as CI)
- Build scripts: `package.json` scripts, `Makefile`, `Taskfile.yml`
- Tooling: `pyproject.toml`, `package.json`, `tsconfig.json`, `ruff.toml`, `mypy.ini`, etc.
- Config & integrations: `config/**`, `helm/**`, `terraform/**`, `.env.example`, `clients/**` or `adapters/**`.

## Critical workflows to replicate locally
- Prefer the exact CI command when possible. If multiple candidates exist, list them in your PR description and state which you executed locally.
- Always run: build → unit tests → lint/format before proposing refactors.

## Project-specific conventions
- Follow the nearest module's patterns (naming, error handling, logging, DI). Copy style from recent, accepted PRs in the same module.
- Keep diffs minimal: avoid drive-by formatting or dependency bumps unless required and justified.
- New/changed tests should use the repository's test harness and appear adjacent to the code changed.

## Integration & external services
- When changing integration code: update mocks/recordings and the README section describing required env vars.
- Document any new secrets, permissions, or required cloud resources in `.github/README` or the affected service README.

## Netlify / static SPA notes
- This repo uses Netlify static hosting. Check `netlify.toml` for `[build].publish` and follow the deployment command(s) in `.github/workflows/**`.
- Use Netlify CLI when needed: `npx netlify sites:create`, `npx netlify deploy --dir=build --prod`.
- There's a CI invariant check: `scripts/validate_netlify_static.py` (CI workflow: `.github/workflows/validate-netlify-static.yml`). Run it locally or ensure `index.html` and `netlify.toml` are correct before merging.
- If Netlify CLI warns about Node engine versions, prefer Node >=20.12.2 for CLI compatibility.

## When merging / conflicting guidance
- If multiple instruction files conflict, prefer the more specific (folder-scoped or newer) file. If in doubt, choose the one that mirrors CI and add a short note in the PR.

## When you're unsure
- Ask in the PR description what commands you ran and why you chose them. Tag a relevant owner or area reviewer.

---

Generated with `tools/gen_copilot_instructions.py` (run locally to refresh discovery results).