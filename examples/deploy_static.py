"""Example: deploy a static site to GitHub Pages."""

from agent_deploy.static import StaticDeployer


def main() -> None:
    # Deploy a local directory to GitHub Pages
    deployer = StaticDeployer(
        source_dir="./my-site",
        repo=None,  # set to "username/repo" to push
        branch="gh-pages",
    )

    # Generate a default index.html if one doesn't exist
    result = deployer.deploy()
    print("Deploy result:", result)

    # Check status
    print("Status:", deployer.status())

    # View logs
    print("Logs:")
    for line in deployer.logs():
        print(f"  {line}")


if __name__ == "__main__":
    main()
