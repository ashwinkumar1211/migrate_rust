from pathlib import Path

from .adapters import DryRunAdapter, LLMAdapter
from .agents import CoderAgent, EvaluatorAgent, QAAgent, ReviewerAgent
from .models import MigrationReport, MigrationTask


class MigrationOrchestrator:
    """Coordinates code migration through specialized agents."""

    def __init__(self, adapter: LLMAdapter | None = None, max_review_rounds: int = 2):
        self.adapter = adapter or DryRunAdapter()
        self.coder = CoderAgent(self.adapter)
        self.evaluator = EvaluatorAgent(self.adapter)
        self.qa = QAAgent()
        self.reviewer = ReviewerAgent(self.adapter)
        self.max_review_rounds = max_review_rounds

    def migrate(self, input_dir: str | Path, output_dir: str | Path) -> MigrationReport:
        input_path = Path(input_dir)
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        tasks = [MigrationTask(source=source) for source in sorted(input_path.rglob("*.java"))]
        completed = 0

        for task in tasks:
            task.status = "coding"
            task.rust_source = self.coder.run(task)

            for _ in range(self.max_review_rounds):
                task.status = "evaluating"
                task.evaluation = self.evaluator.run(task)

                task.status = "qa"
                task.qa = self.qa.run(task)

                task.status = "reviewing"
                task.review = self.reviewer.run(task)
                if task.review.get("approved"):
                    break

            relative = task.source.relative_to(input_path).with_suffix(".rs")
            destination = output_path / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_text(task.rust_source, encoding="utf-8")

            if task.review.get("approved"):
                task.status = "complete"
                completed += 1
            else:
                task.status = "failed"

        return MigrationReport(tasks=tasks, completed=completed, failed=len(tasks) - completed)
