# PromptGuard AI

PromptGuard AI is a production-oriented system for detecting regressions in
large language model prompts, outputs, and evaluation results over time.

This repository currently contains only the initial project structure. Prompt
definitions, datasets, evaluation workflows, automation scripts, and generated
reports will be added in later development phases.

## Project structure

- `prompts/` — versioned prompt definitions and test cases.
- `datasets/` — evaluation inputs and supporting data.
- `evaluations/` — evaluation configuration and result processing.
- `scripts/` — command-line utilities and automation.
- `reports/` — generated regression and evaluation reports.
- `.github/workflows/` — future CI/CD workflow definitions.

## Development environment

The project uses a local Python virtual environment in `.venv/`. No runtime
dependencies are installed yet.
