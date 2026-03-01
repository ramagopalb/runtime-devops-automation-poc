# Runtime DevOps Automation POC

A Python-based CI/CD automation framework that manages build, test, and release pipelines across multiple language runtimes (Python, Rust). Demonstrates cross-runtime pipeline orchestration, Linux infrastructure provisioning, and automated quality gates.

## Architecture

```
runtime-devops-automation-poc/
├── pipelines/            # Runtime-specific pipeline definitions
│   ├── base.py           # Base pipeline class with shared logic
│   ├── python_pipeline.py    # Python runtime build/test/release
│   ├── rust_pipeline.py      # Rust runtime build/test/release
│   └── orchestrator.py       # Multi-runtime pipeline orchestrator
├── infra/                # Infrastructure automation
│   ├── ansible/
│   │   └── setup_ci_runner.yml   # Ansible playbook for CI runner setup
│   └── terraform/
│       └── ci_infrastructure.tf  # Terraform config for CI infra
├── tests/                # Unit and integration tests
│   ├── test_pipelines.py
│   └── test_orchestrator.py
├── .github/workflows/
│   └── ci.yml            # GitHub Actions CI workflow
├── Dockerfile            # Container for pipeline runner
├── requirements.txt
└── main.py               # CLI entry point
```

## Features

- **Multi-Runtime Pipeline Orchestration**: Unified pipeline framework supporting Python and Rust build/test/release workflows
- **Python Automation**: All pipeline logic written in Python with clean abstractions for extensibility
- **Linux Infrastructure Provisioning**: Ansible playbooks for CI runner setup on Ubuntu/RHEL
- **Terraform IaC**: Cloud infrastructure definitions for CI compute resources
- **Docker Containerization**: Containerized pipeline runner for consistent execution environments
- **Quality Gates**: Automated linting, testing, and security scanning stages
- **GitHub Actions Integration**: CI workflow for automated validation on every push

## Quick Start

### Prerequisites

- Python 3.10+
- Docker (optional, for containerized execution)

### Installation

```bash
pip install -r requirements.txt
```

### Usage

```bash
# Run all runtime pipelines
python main.py --all

# Run a specific runtime pipeline
python main.py --runtime python
python main.py --runtime rust

# Dry run (show pipeline stages without executing)
python main.py --all --dry-run

# Run with verbose logging
python main.py --all --verbose
```

### Running Tests

```bash
pytest tests/ -v
```

### Docker

```bash
docker build -t runtime-devops-poc .
docker run runtime-devops-poc --all --dry-run
```

## Design Decisions

1. **Base Pipeline Pattern**: Abstract base class enforces consistent stage ordering (lint → build → test → security-scan → package → release) across all runtimes
2. **Plugin Architecture**: New runtimes can be added by subclassing `BasePipeline` and registering with the orchestrator
3. **Idempotent Infrastructure**: Ansible and Terraform configs are designed for safe re-runs
4. **Fail-Fast with Rollback**: Pipeline stages fail fast on errors, with configurable rollback hooks

## Technology Stack

- **Automation**: Python 3.10+, Bash
- **CI/CD**: GitHub Actions, Jenkins (pipeline definitions)
- **IaC**: Terraform, Ansible
- **Containers**: Docker
- **Testing**: pytest
- **Linux**: Ubuntu/RHEL provisioning scripts
