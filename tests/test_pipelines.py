"""Tests for individual runtime pipeline implementations."""
import pytest

from pipelines.base import StageStatus
from pipelines.python_pipeline import PythonPipeline
from pipelines.rust_pipeline import RustPipeline


class TestPythonPipeline:
    def test_dry_run_completes_all_stages(self):
        pipeline = PythonPipeline(dry_run=True)
        result = pipeline.run()
        assert result.runtime == "python"
        assert result.success
        assert len(result.stages) == 6

    def test_dry_run_stages_have_correct_names(self):
        pipeline = PythonPipeline(dry_run=True)
        result = pipeline.run()
        stage_names = [s.stage for s in result.stages]
        assert stage_names == ["lint", "build", "test", "security_scan", "package", "release"]

    def test_dry_run_no_failed_stages(self):
        pipeline = PythonPipeline(dry_run=True)
        result = pipeline.run()
        for stage in result.stages:
            assert stage.status != StageStatus.FAILED

    def test_summary_output(self):
        pipeline = PythonPipeline(dry_run=True)
        result = pipeline.run()
        summary = result.summary()
        assert "python" in summary
        assert "PASSED" in summary


class TestRustPipeline:
    def test_dry_run_completes_all_stages(self):
        pipeline = RustPipeline(dry_run=True)
        result = pipeline.run()
        assert result.runtime == "rust"
        assert result.success
        assert len(result.stages) == 6

    def test_dry_run_stages_have_correct_names(self):
        pipeline = RustPipeline(dry_run=True)
        result = pipeline.run()
        stage_names = [s.stage for s in result.stages]
        assert stage_names == ["lint", "build", "test", "security_scan", "package", "release"]

    def test_dry_run_no_failed_stages(self):
        pipeline = RustPipeline(dry_run=True)
        result = pipeline.run()
        for stage in result.stages:
            assert stage.status != StageStatus.FAILED
