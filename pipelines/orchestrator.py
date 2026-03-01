"""Multi-runtime pipeline orchestrator.

Discovers registered pipelines and runs them sequentially or in
parallel, collecting results and producing a unified summary.
"""
from __future__ import annotations

import logging
from dataclasses import dataclass, field

from .base import BasePipeline, PipelineResult

logger = logging.getLogger(__name__)


@dataclass
class OrchestrationResult:
    results: list[PipelineResult] = field(default_factory=list)

    @property
    def success(self) -> bool:
        return all(r.success for r in self.results)

    def summary(self) -> str:
        lines = ["=" * 50, "Pipeline Orchestration Summary", "=" * 50]
        for r in self.results:
            lines.append(r.summary())
            lines.append("-" * 50)
        status = "ALL PASSED" if self.success else "SOME FAILED"
        lines.append(f"Overall: {status}")
        return "\n".join(lines)


class PipelineOrchestrator:
    """Registers and runs runtime-specific pipelines."""

    _registry: dict[str, type[BasePipeline]] = {}

    @classmethod
    def register(cls, runtime: str, pipeline_cls: type[BasePipeline]) -> None:
        cls._registry[runtime] = pipeline_cls
        logger.info("Registered pipeline for runtime: %s", runtime)

    @classmethod
    def available_runtimes(cls) -> list[str]:
        return list(cls._registry.keys())

    def __init__(self, dry_run: bool = False, project_dir: str = "."):
        self.dry_run = dry_run
        self.project_dir = project_dir

    def run(self, runtimes: list[str] | None = None) -> OrchestrationResult:
        if runtimes is None:
            runtimes = self.available_runtimes()

        result = OrchestrationResult()
        for runtime in runtimes:
            if runtime not in self._registry:
                logger.warning("No pipeline registered for runtime: %s", runtime)
                continue
            pipeline_cls = self._registry[runtime]
            pipeline = pipeline_cls(project_dir=self.project_dir, dry_run=self.dry_run)
            logger.info("Running pipeline for: %s", runtime)
            pr = pipeline.run()
            result.results.append(pr)
            logger.info("Pipeline %s: %s", runtime, "PASSED" if pr.success else "FAILED")

        return result
