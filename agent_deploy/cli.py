"""Click CLI — deploy, status, rollback, and logs commands."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import click

from agent_deploy.config import DeployConfig
from agent_deploy.static import StaticDeployer
from agent_deploy.backend import BackendDeployer
from agent_deploy.database import DatabaseProvisioner
from agent_deploy.domain import DomainManager


def _build_deployers(config: DeployConfig) -> list:
    """Instantiate deployers based on config."""
    deployers = []

    if config.deploy_type in ("static", "full_stack") and config.static:
        deployers.append(
            StaticDeployer(
                source_dir=config.static.source_dir,
                repo=config.static.repo,
                branch=config.static.branch,
            )
        )

    if config.deploy_type in ("backend", "full_stack") and config.backend:
        deployers.append(
            BackendDeployer(
                framework=config.backend.framework,
                port=config.backend.port,
                include_db=config.backend.include_db,
            )
        )

    if config.deploy_type == "full_stack" and config.database:
        deployers.append(
            DatabaseProvisioner(
                db_path=config.database.path,
                migrations_dir=config.database.migrations_dir,
            )
        )

    if config.deploy_type == "full_stack" and config.domain:
        deployers.append(
            DomainManager(
                domain=config.domain.name,
                github_user=config.domain.github_user,
                netlify_site=config.domain.netlify_site,
            )
        )

    return deployers


def _resolve_config(config_path: str | None, deploy_type: str, source: str | None) -> DeployConfig:
    """Build a DeployConfig from CLI args or a config file."""
    if config_path:
        return DeployConfig.load(config_path)

    data: dict = {"deploy_type": deploy_type}
    if deploy_type == "static":
        data["static"] = {"source_dir": source or "./dist"}
    elif deploy_type == "backend":
        data["backend"] = {"framework": "generic"}

    return DeployConfig.from_dict(data)


@click.group()
@click.version_option(package_name="agent-deploy")
def cli() -> None:
    """Agent Deploy — one-command full-stack deployment."""


@cli.command()
@click.option("--config", "config_path", default=None, help="Path to deploy.yaml or deploy.json")
@click.option("--type", "deploy_type", default="static", help="Deploy type: static, backend, full_stack")
@click.option("--source", default=None, help="Source directory for static deployment")
def deploy(config_path: str | None, deploy_type: str, source: str | None) -> None:
    """Deploy your project."""
    config = _resolve_config(config_path, deploy_type, source)
    deployers = _build_deployers(config)

    if not deployers:
        click.echo("Nothing to deploy. Check your config or --type flag.")
        sys.exit(1)

    for d in deployers:
        click.echo(f"--- {d.__class__.__name__} ---")
        result = d.deploy()
        click.echo(json.dumps(result, indent=2))
        click.echo()


@cli.command()
@click.option("--config", "config_path", default=None, help="Path to deploy.yaml or deploy.json")
@click.option("--type", "deploy_type", default="static", help="Deploy type: static, backend, full_stack")
def status(config_path: str | None, deploy_type: str) -> None:
    """Check deployment status."""
    config = _resolve_config(config_path, deploy_type, None)
    deployers = _build_deployers(config)

    for d in deployers:
        click.echo(f"--- {d.__class__.__name__} ---")
        click.echo(json.dumps(d.status(), indent=2))
        click.echo()


@cli.command()
@click.option("--config", "config_path", default=None, help="Path to deploy.yaml or deploy.json")
@click.option("--type", "deploy_type", default="static", help="Deploy type: static, backend, full_stack")
def rollback(config_path: str | None, deploy_type: str) -> None:
    """Roll back to the previous deployment."""
    config = _resolve_config(config_path, deploy_type, None)
    deployers = _build_deployers(config)

    for d in deployers:
        click.echo(f"--- {d.__class__.__name__} ---")
        result = d.rollback()
        click.echo(json.dumps(result, indent=2))
        click.echo()


@cli.command()
@click.option("--config", "config_path", default=None, help="Path to deploy.yaml or deploy.json")
@click.option("--type", "deploy_type", default="static", help="Deploy type: static, backend, full_stack")
@click.option("--tail", default=50, help="Number of log lines to show")
def logs(config_path: str | None, deploy_type: str, tail: int) -> None:
    """View deployment logs."""
    config = _resolve_config(config_path, deploy_type, None)
    deployers = _build_deployers(config)

    for d in deployers:
        click.echo(f"--- {d.__class__.__name__} ---")
        for line in d.logs(tail=tail):
            click.echo(line)
        click.echo()


if __name__ == "__main__":
    cli()
