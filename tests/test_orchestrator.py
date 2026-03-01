"""Tests for the pipeline orchestrator."""
import pytest

from pipelines.orchestrator import PipelineOrchestrator
from pipelines.python_pipeline import PythonPipeline
from pipelines.rust_pipeline import RustPipeline


class TestOrchestrator:
    @classmethod
    def setup_class(cls):
        PipelineOrchestrator.register("python", PythonPipeline)
        PipelineOrchestrator.register("rust", RustPipeline)

    def test_available_runtimes(self):
        runtimes = PipelineOrchestrator.available_runtimes()
        assert "python" in runtimes
        assert "rust" in runtimes

    def test_run_all_dry_run(self):
        orch = PipelineOrchestrator(dry_run=True)
        result = orch.run()
        assert result.success
        assert len(result.results) == 2

    def test_run_single_runtime(self):
        orch = PipelineOrchestrator(dry_run=True)
        result = orch.run(runtimes=["python"])
        assert len(result.results) == 1
        assert result.results[0].runtime == "python"

    def test_run_unknown_runtime_skipped(self):
        orch = PipelineOrchestrator(dry_run=True)
        result = orch.run(runtimes=["unknown_lang"])
        assert len(result.results) == 0

    def test_summary_output(self):
        orch = PipelineOrchestrator(dry_run=True)
        result = orch.run()
        summary = result.summary()
        assert "Pipeline Orchestration Summary" in summary
        assert "ALL PASSED" in summary
