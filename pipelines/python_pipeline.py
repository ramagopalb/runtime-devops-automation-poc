"""Pipeline implementation for Python runtime projects.

Stages:
  lint          — runs ruff/flake8 linting
  build         — verifies dependencies install cleanly
  test          — runs pytest suite
  security_scan — runs pip-audit for known vulnerabilities
  package       — builds wheel/sdist via build module
  release       — publishes to PyPI (or dry-run log)
"""
from __future__ import annotations

import logging
import shutil
import subprocess

from .base import BasePipeline, StageResult, StageStatus

logger = logging.getLogger(__name__)


class PythonPipeline(BasePipeline):
    def __init__(self, project_dir: str = ".", dry_run: bool = False):
        super().__init__(runtime="python", dry_run=dry_run)
        self.project_dir = project_dir

    def _run_cmd(self, cmd: list[str], stage: str) -> StageResult:
        if self.dry_run:
            logger.info("[DRY-RUN] %s: %s", stage, " ".join(cmd))
            return StageResult(stage=stage, status=StageStatus.SUCCESS,
                               output=f"dry-run: {' '.join(cmd)}")
        try:
            proc = subprocess.run(
                cmd, capture_output=True, text=True, timeout=120, cwd=self.project_dir,
            )
            if proc.returncode == 0:
                return StageResult(stage=stage, status=StageStatus.SUCCESS, output=proc.stdout)
            return StageResult(stage=stage, status=StageStatus.FAILED,
                               output=proc.stdout, error=proc.stderr)
        except FileNotFoundError:
            return StageResult(stage=stage, status=StageStatus.SKIPPED,
                               output=f"{cmd[0]} not found on PATH")
        except subprocess.TimeoutExpired:
            return StageResult(stage=stage, status=StageStatus.FAILED,
                               error=f"{stage} timed out after 120s")

    def lint(self) -> StageResult:
        if shutil.which("ruff"):
            return self._run_cmd(["ruff", "check", "."], "lint")
        if shutil.which("flake8"):
            return self._run_cmd(["flake8", "."], "lint")
        return StageResult(stage="lint", status=StageStatus.SKIPPED,
                           output="No linter (ruff/flake8) found")

    def build(self) -> StageResult:
        return self._run_cmd(["pip", "install", "-r", "requirements.txt", "--dry-run"], "build")

    def test(self) -> StageResult:
        return self._run_cmd(["pytest", "tests/", "-v", "--tb=short"], "test")

    def security_scan(self) -> StageResult:
        if shutil.which("pip-audit"):
            return self._run_cmd(["pip-audit"], "security_scan")
        return StageResult(stage="security_scan", status=StageStatus.SKIPPED,
                           output="pip-audit not found")

    def package(self) -> StageResult:
        if shutil.which("python"):
            return self._run_cmd(["python", "-m", "build", "--sdist", "--wheel"], "package")
        return StageResult(stage="package", status=StageStatus.SKIPPED,
                           output="python not found")
