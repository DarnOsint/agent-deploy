# Installation Guide

## Prerequisites

- Python 3.9 or higher
- pip (Python package manager)
- Git (for GitHub Pages deployment)
- Docker (optional, for backend deployment)

## Quick Install

```bash
git clone https://github.com/DarnOsint/agent-deploy.git
cd agent-deploy
pip install -r requirements.txt
```

## Verify Installation

```bash
python -m agent_deploy.cli --help
```

You should see the available commands: `deploy`, `status`, `rollback`, and `logs`.

## Optional Dependencies

- **Docker & Docker Compose** — Required for backend deployment via `BackendDeployer`.
- **GitHub CLI (`gh`)** — Useful for automating GitHub Pages setup.
- **SQLite3** — Bundled with Python; needed for `DatabaseProvisioner`.

## Usage with AI Agents

Import directly into your agent's Python environment:

```python
from agent_deploy.config import DeployConfig
from agent_deploy.static import StaticDeployer

config = DeployConfig.load("deploy.yaml")
deployer = StaticDeployer(source_dir=config.static["source_dir"])
deployer.deploy()
```

## Troubleshooting

- **`ModuleNotFoundError`** — Make sure you installed dependencies: `pip install -r requirements.txt`
- **Docker errors** — Ensure Docker daemon is running: `docker info`
- **Git push failures** — Verify your GitHub credentials and repository access.
