"""Example: full-stack deployment with backend, database, and domain."""

from agent_deploy.config import DeployConfig
from agent_deploy.static import StaticDeployer
from agent_deploy.backend import BackendDeployer
from agent_deploy.database import DatabaseProvisioner
from agent_deploy.domain import DomainManager


def main() -> None:
    # Load config from file (or build inline)
    config = DeployConfig.from_dict(
        {
            "project_name": "my-fullstack-app",
            "deploy_type": "full_stack",
            "static": {
                "source_dir": "./frontend/dist",
                "platform": "github_pages",
            },
            "backend": {
                "framework": "flask",
                "port": 5000,
                "include_db": True,
            },
            "database": {
                "engine": "sqlite",
                "path": "./data/app.db",
            },
            "domain": {
                "name": "myapp.example.com",
                "ssl": True,
                "github_user": "myuser",
            },
        }
    )

    # 1. Static frontend
    print("=== Static Frontend ===")
    static = StaticDeployer(source_dir=config.static.source_dir)
    print(static.deploy())

    # 2. Backend
    print("\n=== Backend ===")
    backend = BackendDeployer(
        framework=config.backend.framework,
        port=config.backend.port,
        include_db=config.backend.include_db,
    )
    print(backend.deploy())

    # 3. Database
    print("\n=== Database ===")
    db = DatabaseProvisioner(db_path=config.database.path)
    print(db.deploy())

    # 4. Domain
    print("\n=== Domain ===")
    domain = DomainManager(
        domain=config.domain.name,
        github_user=config.domain.github_user,
    )
    result = domain.deploy()
    print(result["dns_guide"])
    print(result["ssl_info"])


if __name__ == "__main__":
    main()
