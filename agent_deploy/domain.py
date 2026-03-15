"""Domain manager — DNS setup guides and SSL certificate info."""

from __future__ import annotations

from typing import Any

from agent_deploy.deployer import Deployer


_DNS_GUIDE = """\
DNS Setup Guide for {domain}
=============================

1. Log in to your domain registrar (e.g. Namecheap, Cloudflare, GoDaddy).

2. Navigate to DNS settings for {domain}.

3. Add/update the following records:

   For GitHub Pages:
     Type: CNAME
     Name: www
     Value: {github_user}.github.io

     Type: A
     Name: @
     Value: 185.199.108.153
     Value: 185.199.109.153
     Value: 185.199.110.153
     Value: 185.199.111.153

   For Vercel:
     Type: CNAME
     Name: @
     Value: cname.vercel-dns.com

   For Netlify:
     Type: CNAME
     Name: @
     Value: {netlify_site}.netlify.app

4. Wait for DNS propagation (usually 5-30 minutes, up to 48 hours).

5. Verify with: dig {domain} +short
"""

_SSL_INFO = """\
SSL Certificate Info for {domain}
==================================

GitHub Pages:  Automatic via Let's Encrypt (enable in repo Settings > Pages).
Vercel:        Automatic SSL for all deployments.
Netlify:       Automatic via Let's Encrypt (enable in Domain Settings).
Custom:        Use certbot — https://certbot.eff.org/

Quick certbot setup:
  sudo certbot certonly --standalone -d {domain}
  # Certs are saved to /etc/letsencrypt/live/{domain}/
"""


class DomainManager(Deployer):
    """Provide DNS configuration guides and SSL certificate information.

    This manager does not make live DNS changes — it generates the
    instructions an agent or developer needs to configure their domain.

    Parameters
    ----------
    domain:
        The domain name (e.g. ``myapp.example.com``).
    github_user:
        GitHub username, used for Pages CNAME target.
    netlify_site:
        Netlify site slug, used for CNAME target.
    """

    def __init__(
        self,
        domain: str = "example.com",
        github_user: str = "user",
        netlify_site: str = "my-site",
        name: str = "domain",
    ) -> None:
        super().__init__(name=name)
        self.domain = domain
        self.github_user = github_user
        self.netlify_site = netlify_site

    # -- public ---------------------------------------------------------------

    def deploy(self) -> dict[str, Any]:
        self._log(f"Generating DNS and SSL guides for {self.domain}")

        dns_guide = self.dns_setup_guide()
        ssl_info = self.ssl_info()

        state = {
            "status": "configured",
            "domain": self.domain,
            "dns_guide": dns_guide,
            "ssl_info": ssl_info,
        }
        self._save_state(state)
        self._log("Domain configuration guides generated")
        return state

    def status(self) -> dict[str, Any]:
        state = self._load_state()
        if state is None:
            return {"status": "not_configured"}
        return state

    def rollback(self) -> dict[str, Any]:
        self._log("Domain rollback is a no-op — DNS changes must be reverted manually")
        return {"status": "manual_rollback_required", "domain": self.domain}

    # -- guides ---------------------------------------------------------------

    def dns_setup_guide(self) -> str:
        """Return a human-readable DNS setup guide."""
        return _DNS_GUIDE.format(
            domain=self.domain,
            github_user=self.github_user,
            netlify_site=self.netlify_site,
        )

    def ssl_info(self) -> str:
        """Return SSL certificate setup information."""
        return _SSL_INFO.format(domain=self.domain)
