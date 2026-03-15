"""Static site deployer — push HTML/CSS/JS to GitHub Pages."""

from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path
from typing import Any

from agent_deploy.deployer import Deployer


_DEFAULT_INDEX = """\
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
               display: flex; align-items: center; justify-content: center;
               min-height: 100vh; background: #0f172a; color: #e2e8f0; }}
        .card {{ text-align: center; padding: 3rem; }}
        h1 {{ font-size: 2.5rem; margin-bottom: 1rem; }}
        p {{ font-size: 1.2rem; color: #94a3b8; }}
    </style>
</head>
<body>
    <div class="card">
        <h1>{title}</h1>
        <p>Deployed with <strong>agent-deploy</strong></p>
    </div>
</body>
</html>
"""


class StaticDeployer(Deployer):
    """Deploy a directory of static assets to GitHub Pages.

    Parameters
    ----------
    source_dir:
        Path to the directory containing static files (index.html, etc.).
    repo:
        GitHub repository in ``owner/repo`` format.
    branch:
        Branch to push to (default ``gh-pages``).
    """

    def __init__(
        self,
        source_dir: str = "./dist",
        repo: str | None = None,
        branch: str = "gh-pages",
        name: str = "static",
    ) -> None:
        super().__init__(name=name)
        self.source_dir = Path(source_dir)
        self.repo = repo
        self.branch = branch

    # -- public ---------------------------------------------------------------

    def deploy(self) -> dict[str, Any]:
        self._log("Starting static deployment")

        # ensure source directory exists
        self.source_dir.mkdir(parents=True, exist_ok=True)

        # generate index.html if missing
        index_path = self.source_dir / "index.html"
        if not index_path.exists():
            self._log("No index.html found — generating default page")
            index_path.write_text(
                _DEFAULT_INDEX.format(title="My Site"),
            )

        # if repo is set, push to GitHub Pages
        if self.repo:
            self._push_to_github_pages()
        else:
            self._log("No repo configured — skipping push (local build only)")

        state = {
            "status": "deployed",
            "source_dir": str(self.source_dir.resolve()),
            "repo": self.repo,
            "branch": self.branch,
            "files": [str(p.name) for p in self.source_dir.iterdir()],
        }
        self._save_state(state)
        self._log("Static deployment complete")
        return state

    def status(self) -> dict[str, Any]:
        state = self._load_state()
        if state is None:
            return {"status": "not_deployed"}
        return state

    def rollback(self) -> dict[str, Any]:
        history = self._load_history()
        if not history:
            self._log("No previous deployment to roll back to")
            return {"status": "no_history"}

        previous = history[-1]
        self._save_state(previous)
        self._log(f"Rolled back to deployment from {previous.get('timestamp', 'unknown')}")
        return previous

    # -- internals ------------------------------------------------------------

    def _push_to_github_pages(self) -> None:
        """Push source_dir contents to the gh-pages branch of the repo."""
        self._log(f"Pushing to {self.repo} branch {self.branch}")
        remote_url = f"https://github.com/{self.repo}.git"

        cmds = [
            ["git", "init"],
            ["git", "checkout", "-B", self.branch],
            ["git", "add", "-A"],
            ["git", "commit", "-m", "deploy via agent-deploy"],
            ["git", "remote", "add", "origin", remote_url],
            ["git", "push", "-f", "origin", self.branch],
        ]

        for cmd in cmds:
            self._log(f"  $ {' '.join(cmd)}")
            result = subprocess.run(
                cmd,
                cwd=self.source_dir,
                capture_output=True,
                text=True,
            )
            if result.returncode != 0:
                self._log(f"  ERROR: {result.stderr.strip()}")
                raise RuntimeError(
                    f"Command failed: {' '.join(cmd)}\n{result.stderr}"
                )

    @staticmethod
    def generate_index(title: str = "My Site", output: str | Path = "index.html") -> Path:
        """Generate a minimal index.html file and return its path."""
        path = Path(output)
        path.write_text(_DEFAULT_INDEX.format(title=title))
        return path
