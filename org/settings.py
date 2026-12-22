#!/usr/bin/env python3
"""Settings of the songbird-fw organisation on GitHub, and the script that applies them.

  python3 settings.py              show what differs from GitHub, change nothing
  python3 settings.py --apply      write the differences, then read them back
  python3 settings.py --archived   also describe the archived repositories
                                   (each is unarchived for a moment, then archived again)

--apply needs an owner of the organisation. The token comes from GH_TOKEN, from
`gh auth token`, or from a hidden prompt. It is never printed or stored.
Only the Python standard library is used.
"""
import getpass
import json
import os
import shutil
import subprocess
import sys
import urllib.error
import urllib.request

API = os.environ.get("GITHUB_API_URL", "https://api.github.com")
ORG = "songbird-fw"
NEW_TOKEN = "https://github.com/settings/tokens/new?scopes=repo,admin:org&description=songbird-org-settings"

ORG_SETTINGS = {
    "name": "Songbird",
    "description": "An open-source network firewall for Linux. YAML in Git, eBPF on the wire, reviewed like code.",
    "blog": "https://songbird-fw.org",
    "email": "contact@songbird-fw.org",
}

# `security`: private vulnerability reporting. `https`: Pages redirects HTTP to HTTPS.
REPOS = {
    ".github": {
        "description": "The organisation page and the defaults for every Songbird repository.",
        "homepage": "https://github.com/songbird-fw",
        "topics": [],
    },
    "songbird-fw": {
        "description": "Network firewall for Linux: policy as YAML in Git, eBPF/XDP data plane, Go control plane. "
                       "Early development, no release yet.",
        "homepage": "https://docs.songbird-fw.org",
        "topics": ["firewall", "ebpf", "xdp", "linux", "networking", "network-security", "gitops",
                   "policy-as-code", "declarative-configuration", "json-schema", "go", "golang"],
        "security": True,
        "https": True,
    },
    "songbird-site": {
        "description": "Source of songbird-fw.org: one static page, deployed to k3s by Argo CD.",
        "homepage": "https://songbird-fw.org",
        "topics": ["website", "static-site", "kubernetes", "k3s", "argocd", "kustomize"],
        "security": True,
    },
    "songbird-prototypes": {
        "description": "Experiments for Songbird, each answering one question. Not part of the product.",
        "homepage": "https://songbird-fw.org",
        "topics": ["prototype", "ebpf", "xdp", "firewall", "go"],
        "security": True,
    },
}

ARCHIVED = {
    "songbird-architecture": "Archived. Architecture and decision records, now in songbird-fw (docs/architecture, adr).",
    "songbird-yaml-schema": "Archived. Configuration schema, now in songbird-fw (schema).",
    "songbird-requirements-analysis": "Archived. Requirements Analysis, now in songbird-fw (docs/requirements-analysis.md).",
}


class GitHub:
    def __init__(self, token):
        self.token = token

    def __call__(self, method, path, body=None, missing_ok=False):
        headers = {"Accept": "application/vnd.github+json", "User-Agent": "songbird-org-settings"}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        data = None if body is None else json.dumps(body).encode()
        request = urllib.request.Request(API + path, data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                text = response.read()
                return json.loads(text) if text else {}
        except urllib.error.HTTPError as error:
            if error.code == 404 and missing_ok:
                return None
            try:
                reason = json.loads(error.read()).get("message", "")
            except ValueError:
                reason = ""
            raise SystemExit(f"{method} {path}: HTTP {error.code} {reason}") from None


def differences(github, with_archived):
    """List of (what, now, wanted, [requests that make the change])."""
    out = []

    def compare(what, now, wanted, *requests):
        if (now or "") != (wanted or ""):
            out.append((what, now, wanted, list(requests)))

    org = github("GET", f"/orgs/{ORG}")
    for key, wanted in ORG_SETTINGS.items():
        compare(f"organisation {key}", org.get(key), wanted, ("PATCH", f"/orgs/{ORG}", {key: wanted}))

    for name, want in REPOS.items():
        path = f"/repos/{ORG}/{name}"
        repo = github("GET", path, missing_ok=True)
        if repo is None:
            create = {"name": name, "description": want["description"], "homepage": want["homepage"],
                      "auto_init": True, "has_wiki": False, "has_projects": False}
            compare(f"{name} repository", "missing", "public, with a README", ("POST", f"/orgs/{ORG}/repos", create))
            continue
        for key in ("description", "homepage"):
            compare(f"{name} {key}", repo.get(key), want[key], ("PATCH", path, {key: want[key]}))
        # No repository uses its wiki, and an empty tab leads nowhere.
        compare(f"{name} wiki", "on" if repo.get("has_wiki") else "off", "off", ("PATCH", path, {"has_wiki": False}))
        compare(f"{name} topics", sorted(repo.get("topics", [])), sorted(want["topics"]),
                ("PUT", f"{path}/topics", {"names": want["topics"]}))
        if want.get("security"):
            now = (github("GET", f"{path}/private-vulnerability-reporting", missing_ok=True) or {}).get("enabled")
            compare(f"{name} private vulnerability reports", "on" if now else "off", "on",
                    ("PUT", f"{path}/private-vulnerability-reporting", None))
        if want.get("https") and github.token:  # GitHub hides this setting from anonymous requests
            now = (github("GET", f"{path}/pages", missing_ok=True) or {}).get("https_enforced")
            compare(f"{name} docs site forces HTTPS", "on" if now else "off", "on",
                    ("PUT", f"{path}/pages", {"https_enforced": True}))

    for name, wanted in ARCHIVED.items() if with_archived else ():
        path = f"/repos/{ORG}/{name}"
        compare(f"{name} description", github("GET", path).get("description"), wanted,
                ("PATCH", path, {"archived": False}), ("PATCH", path, {"description": wanted}),
                ("PATCH", path, {"archived": True}))
    return out


def show(changes):
    for what, now, wanted, _ in changes:
        text = [", ".join(v) if isinstance(v, list) else v for v in (now, wanted)]
        print(f"  {what}\n    now:  {text[0] or '(empty)'}\n    want: {text[1] or '(empty)'}")


def apply(github, changes):
    for what, _, _, requests in changes:
        archive_again = None
        if requests[0][2] == {"archived": False}:
            requests, archive_again = requests[:-1], requests[-1]
        try:
            for request in requests:
                github(*request)
        finally:
            if archive_again:  # also when the change in between failed
                github(*archive_again)
        print(f"  done: {what}")


def find_token(ask):
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if not token and shutil.which("gh"):
        token = subprocess.run(["gh", "auth", "token"], capture_output=True, text=True).stdout.strip()
    if not token and ask:
        print(f"Create a token (the scopes are already selected) and revoke it afterwards:\n  {NEW_TOKEN}")
        token = getpass.getpass("Token (hidden): ").strip()
    return token


def main():
    unknown = set(sys.argv[1:]) - {"--apply", "--archived"}
    if unknown:
        raise SystemExit(__doc__)
    write, with_archived = "--apply" in sys.argv, "--archived" in sys.argv
    github = GitHub(find_token(ask=write))
    if not github.token:
        print("No token: whether the docs site forces HTTPS is not checked.")

    changes = differences(github, with_archived)
    if not changes:
        print("GitHub already matches this file.")
        return
    print(f"{len(changes)} differences:")
    show(changes)
    if not write:
        print("\nNothing was changed. Run again with --apply to write them.")
        return

    print("\nWriting:")
    apply(github, changes)
    left = differences(github, with_archived)
    if left:
        print("\nStill different after writing:")
        show(left)
        raise SystemExit(1)
    print("\nRead back from GitHub: everything matches.")


if __name__ == "__main__":
    main()
