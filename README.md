## 💖 Support This Project — Donations Keep It Free!

Built for the developer and AI agent community. If this saved you hours of work, please consider donating:

- **Bitcoin (BTC):** `bc1pzwa89e05x3ym25729tdduc0t77ktpe2xf24mwlw6ryamx3dz6v9q478eul`
- **Solana (SOL):** `DScse4Skd1JpW3sc7RrdMeJdZVkUpXw6X98B28Uv9Gmp`

Every contribution keeps this project free and actively maintained. Thank you! 🙏

---

# Agent Deploy

**One command to deploy your entire stack.** Give AI agents and developers everything they need to ship websites — front end, back end, database, and CDN — without the boilerplate.

Agent Deploy is the missing deployment toolkit for autonomous coding agents. Whether you're building with GPT, Claude, or any LLM-powered agent, `agent-deploy` handles full-stack deployment so your agent can focus on building.

**Keywords:** deploy agent, one-command deploy, GitHub Pages, Vercel, Netlify, full-stack deploy, AI agent deployment, automated deployment, static site deploy, backend deploy, database provisioning, CDN setup.

## Features

- **Static Site Deployment** — Push HTML/CSS/JS to GitHub Pages in one call.
- **Backend Deployment** — Auto-generate Dockerfiles and docker-compose configs for any backend.
- **Database Provisioning** — Set up SQLite with schema migrations out of the box.
- **Domain & SSL Management** — DNS setup guides and SSL certificate info at your fingertips.
- **CLI & Python API** — Use from the terminal or import directly into your agent's code.
- **Config-Driven** — Define your entire stack in a single `deploy.yaml` or `deploy.json`.
- **Rollback Support** — Roll back any deployment to a previous state.
- **Deployment Logs** — Stream and inspect logs for every deployment.

## Install

```bash
pip install -r requirements.txt
```

Or install directly:

```bash
pip install httpx pydantic click pyyaml
```

See [INSTALL.md](INSTALL.md) for detailed setup instructions.

## Quick Start

### CLI

```bash
# Deploy a static site
python -m agent_deploy.cli deploy --type static --source ./dist

# Deploy full stack
python -m agent_deploy.cli deploy --config deploy.yaml

# Check deployment status
python -m agent_deploy.cli status

# Roll back
python -m agent_deploy.cli rollback

# View logs
python -m agent_deploy.cli logs
```

### Python API

```python
from agent_deploy.static import StaticDeployer

deployer = StaticDeployer(source_dir="./dist", repo="user/my-site")
deployer.deploy()
print(deployer.status())
```

### Configuration

Create a `deploy.yaml`:

```yaml
project_name: my-app
deploy_type: full_stack
static:
  source_dir: ./frontend/dist
  platform: github_pages
backend:
  framework: flask
  port: 5000
database:
  engine: sqlite
  path: ./data/app.db
domain:
  name: myapp.example.com
  ssl: true
```

## Examples

- [`examples/deploy_static.py`](examples/deploy_static.py) — Deploy a static site to GitHub Pages.
- [`examples/full_stack.py`](examples/full_stack.py) — Full-stack deployment with backend, database, and domain.

## License

MIT License. See [LICENSE](LICENSE) for details.
