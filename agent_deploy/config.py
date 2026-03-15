"""Configuration loader — read deploy.yaml / deploy.json and validate."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field

try:
    import yaml

    _HAS_YAML = True
except ImportError:  # pragma: no cover
    _HAS_YAML = False


class StaticConfig(BaseModel):
    source_dir: str = "./dist"
    platform: str = "github_pages"
    repo: str | None = None
    branch: str = "gh-pages"


class BackendConfig(BaseModel):
    framework: str = "generic"
    port: int = 5000
    include_db: bool = False


class DatabaseConfig(BaseModel):
    engine: str = "sqlite"
    path: str = "./data/app.db"
    migrations_dir: str | None = None


class DomainConfig(BaseModel):
    name: str = "example.com"
    ssl: bool = True
    github_user: str = "user"
    netlify_site: str = "my-site"


class DeployConfig(BaseModel):
    """Top-level deployment configuration."""

    project_name: str = "my-app"
    deploy_type: str = Field(
        default="static",
        description="One of: static, backend, full_stack",
    )
    static: StaticConfig | None = None
    backend: BackendConfig | None = None
    database: DatabaseConfig | None = None
    domain: DomainConfig | None = None

    # -- loaders --------------------------------------------------------------

    @classmethod
    def load(cls, path: str | Path) -> DeployConfig:
        """Load config from a YAML or JSON file."""
        p = Path(path)
        text = p.read_text()

        if p.suffix in (".yaml", ".yml"):
            if not _HAS_YAML:
                raise ImportError(
                    "PyYAML is required to load YAML configs: pip install pyyaml"
                )
            data = yaml.safe_load(text)
        elif p.suffix == ".json":
            data = json.loads(text)
        else:
            # try YAML first, fall back to JSON
            try:
                if _HAS_YAML:
                    data = yaml.safe_load(text)
                else:
                    data = json.loads(text)
            except Exception:
                data = json.loads(text)

        return cls.model_validate(data)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> DeployConfig:
        """Create config from a plain dictionary."""
        return cls.model_validate(data)
