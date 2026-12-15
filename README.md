# Java-to-Rust Multi-Agent Migration System

A provider-neutral Python workflow that coordinates specialized agents to migrate Java sources to Rust.

## Agents

- **Orchestrator** — discovers Java files and sequences the migration pipeline.
- **Coder** — converts Java source into Rust and provides model prompts.
- **Evaluator** — checks Java-only constructs and structural balance.
- **QA** — optionally compiles generated Rust with `rustc` and records diagnostics.
- **Reviewer** — combines evaluation and QA evidence and approves or rejects the result.

## Sample layout

```text
input/java/
  com/example/Calculator.java
  com/example/Greeter.java
```

## Run

```powershell
python -m pip install -e ".[dev]"
java-rust-migrate --json
pytest -q
```

The default adapter is credential-free and deterministic. Configure a custom `LLMAdapter` implementation in Python for real model-backed coding and review:

```python
from javamigrator.orchestrator import MigrationOrchestrator
report = MigrationOrchestrator(adapter=my_adapter).migrate("input/java", "output/rust")
```
