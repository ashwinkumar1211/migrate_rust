# Java-to-Rust Multi-Agent Workspace

- This is a Python CLI and package project for coordinating Java-to-Rust migrations.
- Use dedicated agents: Orchestrator, Coder, Evaluator, QA, and Reviewer.
- Keep model access behind a provider-neutral LLM adapter.
- Support offline/dry-run migration output that requires no credentials.
- Preserve source and generated artifacts under `input/java/` and `output/rust/`.
- Use standard library modules before external dependencies.
- Add focused tests for orchestration, parsing, evaluation, and CLI behavior.
