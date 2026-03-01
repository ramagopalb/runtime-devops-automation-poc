"""Pipeline implementation for Rust runtime projects.

Stages:
  lint          — runs clippy for Rust linting
  build         — runs cargo build
  test          — runs cargo test
  security_scan — runs cargo-audit for known vulnerabilities
  package       — runs cargo package
  release       — runs cargo publish (or dry-run log)
"""
from __future__ import annotations

import logging
import shutil
import subprocess

from .base import BasePipeline, StageResult, StageStatus

logger = logging.getLogger(__name__)


class RustPipeline(BasePipeline):
    def __init__(self, project_dir: str = ".", dry_run: bool = False):
        super().__init__(runtime="rust", dry_run=dry_run)
        self.project_dir = project_dir

    def _run_cmd(self, cmd: list[str], stage: str) -> StageResult:
        if self.dry_run:
            logger.info("[DRY-RUN] %s: %s", stage, " ".join(cmd))
            return StageResult(stage=stage, status=StageStatus.SUCCESS,
                               output=f"dry-run: {' '.join(cmd)}")
        try:
            proc = subprocess.run(
                cmd, capture_output=True, text=True, timeout=300, cwd=self.project_dir,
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
                               error=f"{stage} timed out after 300s")

    def lint(self) -> StageResult:
        if not shutil.which("cargo"):
            return StageResult(stage="lint", status=StageStatus.SKIPPED,
                               output="cargo not found")
        return self._run_cmd(["cargo", "clippy", "--", "-D", "warnings"], "lint")

    def build(self) -> StageResult:
        if not shutil.which("cargo"):
            return StageResult(stage="build", status=StageStatus.SKIPPED,
                               output="cargo not found")
        return self._run_cmd(["cargo", "build", "--release"], "build")

    def test(self) -> StageResult:
        if not shutil.which("cargo"):
            return StageResult(stage="test", status=StageStatus.SKIPPED,
                               output="cargo not found")
        return self._run_cmd(["cargo", "test"], "test")

    def security_scan(self) -> StageResult:
        if shutil.which("cargo-audit"):
            return self._run_cmd(["cargo", "audit"], "security_scan")
        return StageResult(stage="security_scan", status=StageStatus.SKIPPED,
                           output="cargo-audit not found")

    def package(self) -> StageResult:
        if not shutil.which("cargo"):
            return StageResult(stage="package", status=StageStatus.SKIPPED,
                               output="cargo not found")
        return self._run_cmd(["cargo", "package", "--allow-dirty"], "package")
