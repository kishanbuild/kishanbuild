"""Fetches live GitHub stats & blog RSS for kishanbuild's profile graphics.

With GITHUB_TOKEN (or GH_TOKEN) set, fetches fresh data from GitHub GraphQL API
and saves it to scripts/data.json. Without a token, uses the cached scripts/data.json
so SVGs rebuild cleanly offline.
"""
import datetime
import json
import os
import re
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

USER = "kishanbuild"
FEED_URL = "https://kishanbuild.com/feed.xml"
CACHE = Path(__file__).resolve().parent / "data.json"
SKIP_LANGS = {"HTML", "CSS", "Shell", "Dockerfile", "Batchfile", "PowerShell"}

QUERY = """
query($login: String!, $merged: String!, $opened: String!, $openExt: String!) {
  user(login: $login) {
    followers { totalCount }
    contributionsCollection {
      totalCommitContributions
      contributionCalendar {
        totalContributions
        weeks { contributionDays { contributionCount } }
      }
    }
    repositories(ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC, first: 100) {
      totalCount
      nodes {
        stargazerCount
        languages(first: 8, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name } }
        }
      }
    }
  }
  merged: search(query: $merged, type: ISSUE, first: 100) {
    nodes {
      ... on PullRequest {
        title
        number
        url
        repository { nameWithOwner stargazerCount }
      }
    }
  }
  opened: search(query: $opened, type: ISSUE, first: 1) { issueCount }
  openExt: search(query: $openExt, type: ISSUE, first: 1) { issueCount }
}
"""


def _fetch_github(token, cached):
    variables = {
        "login": USER,
        "merged": f"author:{USER} is:pr is:merged -user:{USER}",
        "opened": f"author:{USER} is:pr -user:{USER}",
        "openExt": f"author:{USER} is:pr is:open -user:{USER}",
    }
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": variables}).encode(),
        headers={
            "Authorization": f"bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "kishanbuild-profile-refresh",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        raw = json.load(r)
    if "errors" in raw:
        raise SystemExit(raw["errors"])
    d = raw["data"]
    cc = d["user"]["contributionsCollection"]
    days = [
        day["contributionCount"]
        for w in cc["contributionCalendar"]["weeks"]
        for day in w["contributionDays"]
    ][-364:]

    longest = run = 0
    for c in days:
        run = run + 1 if c else 0
        longest = max(longest, run)

    sizes = {}
    stars = 0
    for repo in d["user"]["repositories"]["nodes"]:
        stars += repo["stargazerCount"]
        for e in repo["languages"]["edges"]:
            name = e["node"]["name"]
            if name not in SKIP_LANGS:
                sizes[name] = sizes.get(name, 0) + e["size"]
    total = sum(sizes.values()) or 1
    langs = [
        [n, round(v * 100 / total, 1)]
        for n, v in sorted(sizes.items(), key=lambda kv: -kv[1])[:5]
    ]

    merged = [
        {
            "repo": p["repository"]["nameWithOwner"],
            "number": p["number"],
            "title": p["title"],
            "url": p["url"],
            "stars": p["repository"]["stargazerCount"],
        }
        for p in d["merged"]["nodes"]
        if p
    ]
    merged.sort(key=lambda p: (-p["stars"], p["repo"], p["title"]))

    return {
        "contributions": cc["contributionCalendar"]["totalContributions"],
        "all_time_contributions": cached.get("all_time_contributions", cc["contributionCalendar"]["totalContributions"]),
        "commits": cc["totalCommitContributions"],
        "longest_streak": longest,
        "days": days,
        "repos": d["user"]["repositories"]["totalCount"],
        "stars": stars,
        "followers": d["user"]["followers"]["totalCount"],
        "langs": langs,
        "merged": merged,
        "open_external": d["openExt"]["issueCount"],
        "opened": d["opened"]["issueCount"],
        "updated_at": datetime.date.today().isoformat(),
    }


def _fetch_articles(cached):
    req = urllib.request.Request(FEED_URL, headers={"User-Agent": "kishanbuild-profile-refresh"})
    with urllib.request.urlopen(req, timeout=20) as r:
        xml_bytes = r.read()
    root = ET.fromstring(xml_bytes)
    items = root.findall("./channel/item")
    if not items:
        return cached.get("articles", [])
    existing_mins = {a.get("url"): a.get("minutes", 4) for a in cached.get("articles", [])}
    out = []
    for item in items[:10]:
        title = (item.findtext("title") or "").strip()
        link = (item.findtext("link") or "").strip()
        desc = re.sub(r"<[^>]+>", "", item.findtext("description") or "")
        slug = link.rstrip("/").split("/")[-1]
        mins = existing_mins.get(link, max(3, round(len(desc.split()) / 35)))
        if title and link:
            out.append({"title": title, "slug": slug, "url": link, "minutes": mins})
    return out or cached.get("articles", [])


def load():
    cached = json.loads(CACHE.read_text(encoding="utf-8")) if CACHE.exists() else {}
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    data = _fetch_github(token, cached) if token else dict(cached)
    if token:
        try:
            data["articles"] = _fetch_articles(cached)
        except Exception as e:
            print(f"RSS fetch failed, keeping cached posts: {e}")
            data["articles"] = cached.get("articles", [])
    else:
        data["articles"] = cached.get("articles", [])
    CACHE.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return data
