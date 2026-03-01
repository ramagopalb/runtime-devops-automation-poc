#!/usr/bin/env python3
"""CLI entry point for the Runtime DevOps Automation framework.

Usage:
    python main.py --all                    Run all registered pipelines
    python main.py --runtime python         Run Python pipeline only
    python main.py --runtime rust           Run Rust pipeline only
    python main.py --all --dry-run          Show stages without executing
    python main.py --all --verbose          Run with debug logging
"""
from __future__ import annotations

import argparse
import logging
import sys

from pipelines import PipelineOrchestrator, PythonPipeline, RustPipeline

# Register available runtime pipelines
PipelineOrchestrator.register("python", PythonPipeline)
PipelineOrchestrator.register("rust", RustPipeline)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Runtime DevOps Automation — multi-runtime CI/CD pipeline orchestrator",
    )
    parser.add_argument("--all", action="store_true", help="Run all registered pipelines")
    parser.add_argument("--runtime", type=str, help="Run a specific runtime pipeline")
    parser.add_argument("--dry-run", action="store_true", help="Show pipeline stages without executing")
    parser.add_argument("--verbose", action="store_true", help="Enable debug logging")
    parser.add_argument("--list", action="store_true", help="List available runtimes")
    args = parser.parse_args()

    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(asctime)s %(levelname)-8s %(name)s: %(message)s",
    )

    if args.list:
        print("Available runtimes:")
        for rt in PipelineOrchestrator.available_runtimes():
            print(f"  - {rt}")
        return 0

    if not args.all and not args.runtime:
        parser.print_help()
        return 1

    orchestrator = PipelineOrchestrator(dry_run=args.dry_run)

    runtimes = None if args.all else [args.runtime]
    result = orchestrator.run(runtimes=runtimes)

    print(result.summary())
    return 0 if result.success else 1


if __name__ == "__main__":
    sys.exit(main())
