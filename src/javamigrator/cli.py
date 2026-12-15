import argparse
import json
from pathlib import Path

from .orchestrator import MigrationOrchestrator


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Migrate Java sources to Rust using specialized agents")
    parser.add_argument("--input", default="input/java", help="Java source root")
    parser.add_argument("--output", default="output/rust", help="Generated Rust root")
    parser.add_argument("--json", action="store_true", help="Print the migration report as JSON")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    report = MigrationOrchestrator().migrate(args.input, args.output)

    if args.json:
        payload = {
            "completed": report.completed,
            "failed": report.failed,
            "tasks": [
                {"source": str(task.source), "status": task.status,
                 "evaluation": task.evaluation, "qa": task.qa, "review": task.review}
                for task in report.tasks
            ],
        }
        print(json.dumps(payload, indent=2))
    else:
        print(f"Completed: {report.completed}")
        print(f"Failed: {report.failed}")
        for task in report.tasks:
            print(f"- {task.source}: {task.status}")


if __name__ == "__main__":
    main()
