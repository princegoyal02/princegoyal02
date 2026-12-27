"""
GitHub data access with caching and graceful fallback.

* Uses the official REST API (repositories, languages) and GraphQL API
  (contribution calendar) when a token is available; without a token it falls
  back to the public contribution calendar page.
* Every successful fetch is written to assets/statistics/data/*.json.
* Every failure (network, rate limit, schema change) returns the last cached
  copy, so a broken API never produces a broken profile.

Standard library only.
"""

from __future__ import annotations

import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "assets" / "statistics" / "data"
API = "https://api.github.com"

sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import GITHUB_USER  # noqa: E402


def _token() -> str | None:
    return os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")


def _request(url: str, accept: str = "application/vnd.github+json", data: bytes | None = None, retries: int = 3):
    headers = {"User-Agent": f"{GITHUB_USER}-profile-generator", "Accept": accept}
    token = _token()
    if token:
        headers["Authorization"] = f"Bearer {token}"
    if data is not None:
        headers["Content-Type"] = "application/json"
    last_error: Exception | None = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=headers, data=data)
            with urllib.request.urlopen(req, timeout=30) as resp:
                remaining = resp.headers.get("X-RateLimit-Remaining")
                if remaining is not None and int(remaining) < 5:
                    print(f"  warning: only {remaining} API requests remaining")
                return resp.read().decode("utf-8")
        except urllib.error.HTTPError as err:
            last_error = err
            if err.code in (403, 429):
                reset = err.headers.get("X-RateLimit-Reset")
                wait = 5 * (attempt + 1)
                if reset:
                    wait = max(1, min(60, int(reset) - int(time.time())))
                print(f"  rate limited ({err.code}); waiting {wait}s")
                time.sleep(wait)
                continue
            if 500 <= err.code < 600:
                time.sleep(2 * (attempt + 1))
                continue
            raise
        except (urllib.error.URLError, TimeoutError) as err:
            last_error = err
            time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"request failed after {retries} attempts: {url}: {last_error}")


def _load_cache(name: str):
    path = DATA_DIR / name
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return None


def _save_cache(name: str, payload) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    (DATA_DIR / name).write_text(json.dumps(payload, indent=1), encoding="utf-8")


def _cached(name: str, fetch):
    """Run `fetch`; on success cache and return; on failure return the cached copy."""
    try:
        payload = fetch()
        _save_cache(name, payload)
        print(f"  fetched {name}")
        return payload
    except Exception as err:  # noqa: BLE001 - any failure must fall back
        cached = _load_cache(name)
        if cached is None:
            raise RuntimeError(f"{name}: fetch failed and no cache exists: {err}") from err
        print(f"  {name}: using cached copy ({err})")
        return cached


# --------------------------------------------------------------------------- #
# Public API
# --------------------------------------------------------------------------- #

REPO_FIELDS = ["name", "description", "language", "fork", "size", "stargazers_count", "forks_count",
               "created_at", "pushed_at", "updated_at", "homepage", "topics", "default_branch",
               "archived", "html_url"]


def fetch_user() -> dict:
    def go():
        raw = json.loads(_request(f"{API}/users/{GITHUB_USER}"))
        keep = ["login", "name", "bio", "public_repos", "followers", "following", "created_at",
                "html_url", "avatar_url", "location", "blog"]
        return {k: raw.get(k) for k in keep}
    return _cached("user.json", go)


def fetch_repos() -> list[dict]:
    def go():
        out = []
        page = 1
        while True:
            raw = json.loads(_request(f"{API}/users/{GITHUB_USER}/repos?per_page=100&sort=updated&page={page}"))
            if not raw:
                break
            out.extend({k: r.get(k) for k in REPO_FIELDS} for r in raw)
            if len(raw) < 100:
                break
            page += 1
        return out
    return _cached("repos.json", go)


def fetch_languages(repos: list[dict]) -> dict[str, dict[str, int]]:
    def go():
        out = {}
        for repo in repos:
            if repo["size"] == 0:
                continue
            out[repo["name"]] = json.loads(_request(f"{API}/repos/{GITHUB_USER}/{repo['name']}/languages"))
        return out
    return _cached("languages.json", go)


def _contributions_graphql() -> dict:
    query = """
    query($login: String!) {
      user(login: $login) {
        contributionsCollection {
          contributionCalendar {
            totalContributions
            weeks { contributionDays { date contributionCount contributionLevel } }
          }
        }
      }
    }"""
    body = json.dumps({"query": query, "variables": {"login": GITHUB_USER}}).encode()
    raw = json.loads(_request(f"{API}/graphql", data=body))
    if "errors" in raw:
        raise RuntimeError(raw["errors"])
    calendar = raw["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    level_map = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}
    days = [{"date": d["date"], "count": d["contributionCount"], "level": level_map.get(d["contributionLevel"], 0)}
            for week in calendar["weeks"] for d in week["contributionDays"]]
    return {"fetched_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "source": "GitHub GraphQL API contributionsCollection", "total": calendar["totalContributions"], "days": days}


def _contributions_public_page() -> dict:
    page = _request(f"https://github.com/users/{GITHUB_USER}/contributions", accept="text/html")
    tips = dict(re.findall(r'<tool-tip[^>]*for="([^"]+)"[^>]*>([^<]*)</tool-tip>', page))
    days = []
    for attrs in re.findall(r'<td([^>]*data-date="[^"]+"[^>]*)>', page):
        date = re.search(r'data-date="([^"]+)"', attrs).group(1)
        level = int(re.search(r'data-level="(\d)"', attrs).group(1))
        cid = re.search(r'id="([^"]+)"', attrs).group(1)
        match = re.match(r'(\d+|No) contribution', tips.get(cid, ""))
        count = 0 if (not match or match.group(1) == "No") else int(match.group(1))
        days.append({"date": date, "count": count, "level": level})
    if len(days) < 300:
        raise RuntimeError(f"public calendar parse found only {len(days)} days")
    days.sort(key=lambda d: d["date"])
    return {"fetched_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "source": f"https://github.com/users/{GITHUB_USER}/contributions (public calendar)",
            "total": sum(d["count"] for d in days), "days": days}


def fetch_contributions() -> dict:
    def go():
        if _token():
            try:
                return _contributions_graphql()
            except Exception as err:  # noqa: BLE001
                print(f"  GraphQL calendar failed ({err}); trying the public page")
        return _contributions_public_page()
    return _cached("contributions.json", go)


def fetch_all() -> dict:
    print("Fetching GitHub data")
    user = fetch_user()
    repos = fetch_repos()
    languages = fetch_languages(repos)
    contributions = fetch_contributions()
    return {"user": user, "repos": repos, "languages": languages, "contributions": contributions}


def load_all() -> dict:
    """Cached data only (never touches the network)."""
    return {"user": _load_cache("user.json"), "repos": _load_cache("repos.json"),
            "languages": _load_cache("languages.json"), "contributions": _load_cache("contributions.json")}


if __name__ == "__main__":
    data = fetch_all()
    print(f"{len(data['repos'])} repositories, {data['contributions']['total']} contributions in the last year")
