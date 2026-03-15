"""Backend deployer — generate Dockerfiles and docker-compose configs."""

from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Any

from agent_deploy.deployer import Deployer


_DOCKERFILE_TEMPLATES: dict[str, str] = {
    "flask": """\
FROM python:3.12-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .

EXPOSE {port}
CMD ["python", "-m", "flask", "run", "--host=0.0.0.0", "--port={port}"]
""",
    "fastapi": """\
FROM python:3.12-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .

EXPOSE {port}
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "{port}"]
""",
    "node": """\
FROM node:20-alpine

WORKDIR /app
COPY package*.json ./
RUN npm ci --production
COPY . .

EXPOSE {port}
CMD ["node", "index.js"]
""",
    "generic": """\
FROM python:3.12-slim

WORKDIR /app
COPY . .
RUN pip install --no-cache-dir -r requirements.txt 2>/dev/null || true

EXPOSE {port}
CMD ["python", "main.py"]
""",
}


_COMPOSE_TEMPLATE = """\
version: "3.9"

services:
  app:
    build:
      context: {context}
      dockerfile: Dockerfile
    ports:
      - "{host_port}:{container_port}"
    environment:
      - APP_ENV=production
    restart: unless-stopped
{extra_services}
"""

_COMPOSE_DB_SERVICE = """\
  db:
    image: postgres:16-alpine
    environment:
      POSTGRES_DB: app
      POSTGRES_USER: app
      POSTGRES_PASSWORD: changeme
    volumes:
      - db_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"

volumes:
  db_data:
"""


class BackendDeployer(Deployer):
    """Generate Docker artifacts and optionally run ``docker compose up``.

    Parameters
    ----------
    project_dir:
        Root of the backend project.
    framework:
        One of ``flask``, ``fastapi``, ``node``, ``generic``.
    port:
        Port the application listens on inside the container.
    include_db:
        If *True*, add a Postgres service to docker-compose.
    """

    def __init__(
        self,
        project_dir: str = ".",
        framework: str = "generic",
        port: int = 5000,
        include_db: bool = False,
        name: str = "backend",
    ) -> None:
        super().__init__(name=name)
        self.project_dir = Path(project_dir).resolve()
        self.framework = framework
        self.port = port
        self.include_db = include_db

    # -- public ---------------------------------------------------------------

    def deploy(self) -> dict[str, Any]:
        self._log("Starting backend deployment")

        dockerfile_path = self.generate_dockerfile()
        compose_path = self.generate_compose()

        self._log("Generated Dockerfile and docker-compose.yml")

        # attempt docker compose up
        try:
            self._compose_up()
            running = True
        except (RuntimeError, FileNotFoundError):
            self._log("docker compose not available — files generated but not started")
            running = False

        state = {
            "status": "running" if running else "generated",
            "framework": self.framework,
            "port": self.port,
            "project_dir": str(self.project_dir),
            "dockerfile": str(dockerfile_path),
            "compose_file": str(compose_path),
        }
        self._save_state(state)
        self._log("Backend deployment complete")
        return state

    def status(self) -> dict[str, Any]:
        state = self._load_state()
        if state is None:
            return {"status": "not_deployed"}
        return state

    def rollback(self) -> dict[str, Any]:
        self._log("Stopping containers")
        try:
            subprocess.run(
                ["docker", "compose", "down"],
                cwd=self.project_dir,
                capture_output=True,
                text=True,
            )
        except FileNotFoundError:
            pass

        history = self._load_history()
        if not history:
            return {"status": "no_history"}

        previous = history[-1]
        self._save_state(previous)
        self._log("Rolled back to previous backend state")
        return previous

    # -- generators -----------------------------------------------------------

    def generate_dockerfile(self, output: Path | None = None) -> Path:
        """Write a Dockerfile for the configured framework and return its path."""
        template = _DOCKERFILE_TEMPLATES.get(self.framework, _DOCKERFILE_TEMPLATES["generic"])
        content = template.format(port=self.port)

        dest = output or (self.project_dir / "Dockerfile")
        dest.write_text(content)
        self._log(f"Wrote {dest}")
        return dest

    def generate_compose(self, output: Path | None = None) -> Path:
        """Write a docker-compose.yml and return its path."""
        extra = _COMPOSE_DB_SERVICE if self.include_db else ""
        content = _COMPOSE_TEMPLATE.format(
            context=".",
            host_port=self.port,
            container_port=self.port,
            extra_services=extra,
        )

        dest = output or (self.project_dir / "docker-compose.yml")
        dest.write_text(content)
        self._log(f"Wrote {dest}")
        return dest

    # -- internals ------------------------------------------------------------

    def _compose_up(self) -> None:
        result = subprocess.run(
            ["docker", "compose", "up", "-d", "--build"],
            cwd=self.project_dir,
            capture_output=True,
            text=True,
        )
        if result.returncode != 0:
            raise RuntimeError(f"docker compose up failed:\n{result.stderr}")
        self._log("Containers started successfully")
