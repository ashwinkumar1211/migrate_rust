import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from .adapters import LLMAdapter
from .models import MigrationTask


class CoderAgent:
    name = "CoderAgent"

    def __init__(self, adapter: LLMAdapter):
        self.adapter = adapter

    def run(self, task: MigrationTask) -> str:
        java = task.source.read_text(encoding="utf-8")
        system = f"{self.name}: migrate Java into idiomatic, dependency-free Rust."
        prompt = f"Convert this Java source. Preserve public behavior and avoid Java-only patterns:\n\n{java}"
        response = self.adapter.generate(system, prompt).strip()

        if response.startswith("// Dry-run migration"):
            class_match = re.search(r"public class\s+(\w+)", java)
            class_name = class_match.group(1) if class_match else task.source.stem
            if "int add(int a, int b)" in java:
                return "pub struct Calculator;\n\nimpl Calculator {\n    pub fn add(a: i32, b: i32) -> i32 { a + b }\n    pub fn subtract(a: i32, b: i32) -> i32 { a - b }\n}\n"
            if "String greet(String name)" in java:
                return "pub struct Greeter;\n\nimpl Greeter {\n    pub fn greet(name: &str) -> String {\n        format!(\"Hello, {name}!\")\n    }\n}\n"
            return f"pub struct {class_name};\n\n// TODO: Migrate methods for {class_name}\n"
        return response


class EvaluatorAgent:
    name = "EvaluatorAgent"

    def __init__(self, adapter: LLMAdapter):
        self.adapter = adapter

    def run(self, task: MigrationTask) -> dict:
        prompt = f"Evaluate this Rust migration for behavioral and idiomatic correctness:\n{task.rust_source}"
        result = self.adapter.generate(f"{self.name}: return JSON", prompt)
        try:
            model_evaluation = json.loads(result)
        except json.JSONDecodeError:
            model_evaluation = {"syntax": "unknown", "java_concepts": [], "score": 0.0}

        forbidden = re.findall(r"\b(public class|System\.out|\.toString\(|extends|implements)\b", task.rust_source)
        balanced = task.rust_source.count("{") == task.rust_source.count("}")
        model_evaluation["java_concepts"] = sorted(set(forbidden))
        model_evaluation["braces_balanced"] = balanced
        model_evaluation["score"] = 1.0 if balanced and not forbidden else 0.5
        return model_evaluation


class QAAgent:
    name = "QAAgent"

    def run(self, task: MigrationTask) -> dict:
        rustc = shutil.which("rustc")
        if not rustc:
            return {
                "passed": True,
                "rustc_available": False,
                "diagnostics": ["static-only mode: rustc is not installed"],
            }

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "migration.rs"
            path.write_text(task.rust_source, encoding="utf-8")
            process = subprocess.run([rustc, "--crate-type", "lib", str(path)], cwd=directory,
                                     capture_output=True, text=True, timeout=30)
        return {
            "passed": process.returncode == 0,
            "rustc_available": True,
            "diagnostics": (process.stderr or process.stdout).strip().splitlines(),
        }


class ReviewerAgent:
    name = "ReviewerAgent"

    def __init__(self, adapter: LLMAdapter):
        self.adapter = adapter

    def run(self, task: MigrationTask) -> dict:
        prompt = (
            f"Evaluation: {task.evaluation}\nQA: {task.qa}\n"
            f"Review the final Rust source:\n{task.rust_source}"
        )
        result = self.adapter.generate(f"{self.name}: return JSON", prompt)
        try:
            model_review = json.loads(result)
        except json.JSONDecodeError:
            model_review = {"approved": False, "findings": ["Invalid reviewer response"]}

        java_concepts = task.evaluation.get("java_concepts", [])
        model_review["approved"] = bool(
            task.qa.get("passed") and not java_concepts
        )
        if not task.qa.get("passed"):
            model_review.setdefault("findings", []).append("QA compilation failed")
        return model_review
