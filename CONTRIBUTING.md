# Contributing to DOME Agent Skill

Thank you for your interest in contributing. This project is a Claude Agent Skill for the bioinformatics and machine learning communities. Contributions of all kinds are welcome.

## Ways to Contribute

- **Bug reports** — open an issue describing the problem, expected behaviour, and steps to reproduce
- **Feature requests** — open an issue labelled `enhancement` with a clear use-case
- **Improvements to the DOME assessment logic** — better extraction, scoring, or reasoning against the DOME schema
- **Documentation** — corrections, clarifications, examples

---

## Reporting Bugs

Before reporting a bug, please:
1. Check existing [issues](https://github.com/gavinf97/dome-agent-skill/issues) to avoid duplicates
2. Include the paper URL/DOI used (if not sensitive), the expected vs. actual output, and any relevant error output

---

## Branch and Commit Conventions

- Branch from `main`, name your branch `feat/<topic>` or `fix/<topic>`
- Commits should follow [Conventional Commits](https://www.conventionalcommits.org/):
  - `feat: ...` for new features
  - `fix: ...` for bug fixes
  - `docs: ...` for documentation only
  - `refactor: ...` for code changes that neither fix a bug nor add a feature
  - `chore: ...` for tooling, dependencies, CI
- Keep commits focused — one logical change per commit

---

## Why No Docker

The helper scripts in `scripts/` are lightweight `requests`/`PyMuPDF`/`PyYAML`
calls with no ML models or heavy dependencies, run directly by Claude via
its Bash tool inside Claude Code's own sandbox — which is already
consistent across systems. A Dockerfile would add image-build and
volume-mount friction without solving a portability problem that doesn't
exist here. If a future change introduces a genuinely heavy dependency,
raise that trade-off in an issue before adding a Dockerfile.

---

## Schema Alignment

Any change to how the skill maps extracted content onto DOME fields must be justified against the [dome-schema](https://github.com/BioComputingUP/dome-schema) definitions and the underlying [DOME Recommendations](https://doi.org/10.1038/s41592-021-01205-4). If a proposed change implies the schema itself is incomplete or incorrect, raise that separately against dome-schema rather than working around it here.

---

## Pull Requests

1. Fork the repository and create a branch from `main`
2. Make your changes, following the conventions above
3. Open a PR against `main` with a clear description of the change and motivation
4. Reference any related issues (`Closes #123`)

---

## Security

Please **do not** open public issues for security or data-handling vulnerabilities (e.g. related to how paper content or API credentials are handled). Email **contact@dome-ml.org** directly instead.

---

## Licence

By contributing you agree that your contributions will be licensed under the [CC BY 4.0 licence](./LICENSE.md) that covers this project.
