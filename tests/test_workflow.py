from javamigrator import MigrationOrchestrator


def test_dry_run_migrates_sample_sources(tmp_path):
    output = tmp_path / "rust"
    report = MigrationOrchestrator().migrate("input/java", output)

    assert report.completed == 2
    assert (output / "com" / "example" / "Calculator.rs").exists()
    assert (output / "com" / "example" / "Greeter.rs").exists()


def test_calculator_output_is_idiomatic_rust(tmp_path):
    report = MigrationOrchestrator().migrate("input/java/com/example", tmp_path)
    calculator = next(task for task in report.tasks if task.source.name == "Calculator.java")

    assert "pub struct Calculator" in calculator.rust_source
    assert "pub fn add(a: i32, b: i32) -> i32" in calculator.rust_source
