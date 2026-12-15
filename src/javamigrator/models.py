from dataclasses import dataclass, field
from pathlib import Path
from typing import Literal


@dataclass
class MigrationTask:
    source: Path
    status: Literal["pending", "coding", "evaluating", "qa", "reviewing", "complete", "failed"] = "pending"
    rust_source: str = ""
    evaluation: dict = field(default_factory=dict)
    qa: dict = field(default_factory=dict)
    review: dict = field(default_factory=dict)


@dataclass
class MigrationReport:
    tasks: list[MigrationTask]
    completed: int = 0
    failed: int = 0


class AgentError(RuntimeError):
    pass
