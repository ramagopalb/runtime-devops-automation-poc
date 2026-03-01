"""Base pipeline class defining the standard CI/CD stage ordering.

Every runtime pipeline subclasses BasePipeline and overrides the
stage methods relevant to its toolchain.  The orchestrator calls
`run()` which executes the stages in a fixed, predictable order:

    lint → build → test → security_scan → package → release

Each stage returns a StageResult with success/failure and optional
output for downstream stages.
"""
from __future__ import annotations

import logging
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional

logger = logging.getLogger(__name__)


class StageStatus(Enum):
    SUCCESS = "success"
    FAILED = "failed"
    SKIPPED = "skipped"


@dataclass
class StageResult:
    stage: str
    status: StageStatus
    duration_s: float = 0.0
    output: str = ""
    error: str = ""


@dataclass
class PipelineResult:
    runtime: str
    stages: list[StageResult] = field(default_factory=list)

    @property
    def success(self) -> bool:
        return all(s.status != StageStatus.FAILED for s in self.stages)

    @property
    def total_duration_s(self) -> float:
        return sum(s.duration_s for s in self.stages)

    def summary(self) -> str:
        lines = [f"Pipeline: {self.runtime}"]
        for s in self.stages:
            icon = {"success": "✓", "failed": "✗", "skipped": "–"}[s.status.value]
            lines.append(f"  {icon} {s.stage:<16} {s.status.value:<8} ({s.duration_s:.2f}s)")
        status = "PASSED" if self.success else "FAILED"
        lines.append(f"  Result: {status} ({self.total_duration_s:.2f}s total)")
        return "\n".join(lines)


STAGE_ORDER = ["lint", "build", "test", "security_scan", "package", "release"]


class BasePipeline(ABC):
    """Abstract base class for runtime-specific CI/CD pipelines."""

    def __init__(self, runtime: str, dry_run: bool = False):
        self.runtime = runtime
        self.dry_run = dry_run

    @abstractmethod
    def lint(self) -> StageResult:
        ...

    @abstractmethod
    def build(self) -> StageResult:
        ...

    @abstractmethod
    def test(self) -> StageResult:
        ...

    def security_scan(self) -> StageResult:
        """Default security scan stub — override for real scanning."""
        return StageResult(stage="security_scan", status=StageStatus.SKIPPED)

    @abstractmethod
    def package(self) -> StageResult:
        ...

    def release(self) -> StageResult:
        """Default release stub — override when publishing is needed."""
        return StageResult(stage="release", status=StageStatus.SKIPPED)

    def run(self, fail_fast: bool = True) -> PipelineResult:
        result = PipelineResult(runtime=self.runtime)
        for stage_name in STAGE_ORDER:
            stage_fn = getattr(self, stage_name)
            start = time.monotonic()
            try:
                sr = stage_fn()
            except Exception as exc:
                sr = StageResult(
                    stage=stage_name,
                    status=StageStatus.FAILED,
                    error=str(exc),
                )
            sr.duration_s = time.monotonic() - start
            result.stages.append(sr)
            if sr.status == StageStatus.FAILED and fail_fast:
                logger.error("Stage %s failed for %s — aborting pipeline", stage_name, self.runtime)
                break
        return result
