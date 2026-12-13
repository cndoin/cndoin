#!/usr/bin/env python3
"""
Zero-maintenance, responsive (Desktop 2-col / Mobile 1-col) anime GitHub profile
generator for github.com/cndoin.

Aesthetic: Ethereal Hatsune Miku Cyan (#39C5BB) x Sakura Blossom (#FF8EC4) x
Frieren Starlight & Astral Cosmos (#C4B5FD / #FDE68A) on clean midnight glass.
Zero third-party dependencies required.
"""

from __future__ import annotations

import argparse
import base64
import datetime as dt
import hashlib
import html
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets" / "starlight"
HERO_ART_PATH = ROOT / "assets" / "hero_art.jpg"
README_PATH = ROOT / "README.md"

FONT_SANS = (
    "'Segoe UI', -apple-system, BlinkMacSystemFont, 'Helvetica Neue', "
    "'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', sans-serif"
)
FONT_MONO = (
    "'JetBrains Mono', 'Cascadia Code', 'SFMono-Regular', Consolas, "
    "'Liberation Mono', Menlo, monospace"
)

LANG_COLORS = {
    "Python": "#39C5BB",
    "TypeScript": "#67E8F9",
    "JavaScript": "#FDE68A",
    "HTML": "#FF8EC4",
    "R": "#C4B5FD",
    "Kotlin": "#F472B6",
    "C++": "#38BDF8",
    "C": "#38BDF8",
    "Rust": "#FB923C",
    "Go": "#2DD4BF",
    "Dockerfile": "#94A3B8",
    "Shell": "#4ADE80",
    "CSS": "#A78BFA",
}

CARD_STYLES = [
    {"rank": "EX", "badge_bg": "#39C5BB", "badge_fg": "#061316", "accent": "#39C5BB"},
    {"rank": "EX", "badge_bg": "#67E8F9", "badge_fg": "#061318", "accent": "#67E8F9"},
    {"rank": "S+", "badge_bg": "#FF8EC4", "badge_fg": "#1B0912", "accent": "#FF8EC4"},
    {"rank": "S+", "badge_bg": "#C4B5FD", "badge_fg": "#120C21", "accent": "#C4B5FD"},
    {"rank": "S",  "badge_bg": "#FDE68A", "badge_fg": "#1C1606", "accent": "#FDE68A"},
    {"rank": "S",  "badge_bg": "#38BDF8", "badge_fg": "#06131D", "accent": "#38BDF8"},
]

CURATED_COPY = {
    "CortexDB": {
        "category": "AI MEMORY",
        "desc_1": "确定性 AI 记忆引擎 · 双时态因果图扩散",
        "desc_2": "0.74ms CSR solver · local ONNX · MCP native",
        "tags": ["MCP", "0.74ms CSR", "CAUSAL GRAPH"],
    },
    "re-perception": {
        "category": "REVERSE ENG",
        "desc_1": "AI 全平台逆向工程工具箱 · 38 个子命令",
        "desc_2": "Zero third-party deps · pure Python stdlib",
        "tags": ["38 CMDS", "ZERO DEPS", "DISASM"],
    },
    "photon-ring": {
        "category": "ASTROPHYSICS",
        "desc_1": "纯标准库 Python & WebGL 黑洞引力透镜",
        "desc_2": "Geodesic ray tracing · published constants",
        "tags": ["WEBGL", "BLACK HOLE", "STDLIB"],
    },
    "loupe": {
        "category": "DESIGN AUDIT",
        "desc_1": "给设计用的放大镜 · AI Agent 循证审查",
        "desc_2": "Apple HIG / Material 3 / Fluent / WCAG",
        "tags": ["HIG / M3", "WCAG", "DSH PLUGIN"],
    },
    "dsh-lean4": {
        "category": "FORMAL PROOF",
        "desc_1": "DeepSeek Harness × Lean 4 形式化验证",
        "desc_2": "Resident LSP · tactic goals · live monitor",
        "tags": ["LEAN 4", "LSP", "VERIFICATION"],
    },
    "routerdock": {
        "category": "EMBEDDED",
        "desc_1": "OpenWrt 触控 ESP32 伴侣仪表盘",
        "desc_2": "LovyanGFX touch UI · OpenClash controls",
        "tags": ["ESP32", "OPENWRT", "OPENCLASH"],
    },
}

GRAPHQL_QUERY = """
query($login: String!) {
  user(login: $login) {
    id
    pinnedItems(first: 6, types: REPOSITORY) {
      nodes {
        ... on Repository {
          name description url stargazerCount forkCount pushedAt
          isArchived isPrivate
          primaryLanguage { name color }
          repositoryTopics(first: 6) { nodes { topic { name } } }
        }
      }
    }
    contributionsCollection {
      totalCommitContributions
      contributionCalendar {
        totalContributions
        weeks { contributionDays { contributionCount date } }
      }
    }
  }
}
"""

REPOS_QUERY = """
query($login: String!, $author: ID!, $after: String) {
  user(login: $login) {
    repositories(first: 25, after: $after, privacy: PUBLIC, isFork: false,
      ownerAffiliations: OWNER, orderBy: {field: PUSHED_AT, direction: DESC}) {
      totalCount
      pageInfo { hasNextPage endCursor }
      nodes {
        name description url stargazerCount forkCount pushedAt isArchived isPrivate
        primaryLanguage { name color }
        repositoryTopics(first: 6) { nodes { topic { name } } }
        languages(first: 100, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name color } }
        }
        defaultBranchRef {
          name
          target {
            ... on Commit {
              history(first: 1, author: {id: $author}) {
                nodes { oid committedDate messageHeadline url }
              }
            }
          }
        }
      }
    }
  }
}
"""


def esc(text: str) -> str:
    return html.escape(str(text), quote=True)


def char_visual_width(ch: str) -> float:
    return 1.85 if ord(ch) > 127 else 1.0


def wrap_two_lines(text: str, max_w1: float = 38.0, max_w2: float = 44.0) -> tuple[str, str]:
    clean = " ".join((text or "Open-source engineering project on GitHub.").split())
    line1 = []
    w1 = 0.0
    idx = 0
    while idx < len(clean):
        ch = clean[idx]
        cw = char_visual_width(ch)
        if w1 + cw > max_w1:
            break
        line1.append(ch)
        w1 += cw
        idx += 1

    s1 = "".join(line1)
    if idx < len(clean) and clean[idx] != " " and " " in s1 and ord(clean[idx]) < 128:
        last_sp = s1.rfind(" ")
        if last_sp > len(s1) * 0.55:
            idx -= len(s1) - last_sp
            s1 = s1[:last_sp]
    s1 = s1.strip()

    rest = clean[idx:].strip()
    if not rest:
        return s1, "Auto-synced live from GitHub metadata"

    line2 = []
    w2 = 0.0
    for ch in rest:
        cw = char_visual_width(ch)
        if w2 + cw > max_w2 - 2.0:
            line2.append("…")
            break
        line2.append(ch)
        w2 += cw
    return s1, "".join(line2).strip()


def infer_category(repo: dict[str, Any]) -> str:
    topics = [n["topic"]["name"].lower() for n in repo.get("repositoryTopics", {}).get("nodes", [])]
    text = f"{repo.get('name', '')} {repo.get('description', '')} {' '.join(topics)}".lower()
    if any(k in text for k in ("reverse", "disasm", "binary", "security", "sectest")):
        return "REVERSE ENG"
    if any(k in text for k in ("lean", "formal", "verify", "proof", "hallucination")):
        return "FORMAL VERIFY"
    if any(k in text for k in ("dsh", "deepseek-harness", "agent", "mcp", "skill")):
        return "AI AGENT"
    if any(k in text for k in ("black hole", "lensing", "bioinfo", "genomics", "single-cell", "seurat")):
        return "SCIENCE"
    if any(k in text for k in ("esp32", "openwrt", "luci", "embedded", "android")):
        return "EDGE / HW"
    lang = (repo.get("primaryLanguage") or {}).get("name") or "PROJECT"
    return lang.upper()[:12]


def build_commission_item(repo: dict[str, Any], idx: int) -> dict[str, Any]:
    style = CARD_STYLES[idx % len(CARD_STYLES)]
    name = repo["name"]
    lang = (repo.get("primaryLanguage") or {}).get("name") or "Code"
    stars = int(repo.get("stargazerCount", 0))
    curated = CURATED_COPY.get(name)

    if curated:
        category = curated["category"]
        desc_1 = curated["desc_1"]
        desc_2 = curated["desc_2"]
        tags = curated["tags"]
    else:
        category = infer_category(repo)
        desc_1, desc_2 = wrap_two_lines(repo.get("description") or "")
        raw_topics = [
            n["topic"]["name"].upper().replace("-", " ")
            for n in repo.get("repositoryTopics", {}).get("nodes", [])
        ]
        short_topics = [t for t in raw_topics if len(t) <= 12]
        tags = (short_topics + [t[:11].rstrip() for t in raw_topics if t not in short_topics])[:3]
        if not tags:
            pushed = (repo.get("pushedAt") or "")[:10]
            tags = [lang.upper(), "ACTIVE", pushed or "LIVE"]

    return {
        "file": f"comm_{idx + 1}.svg",
        "code": f"0{idx + 1}",
        "rank": style["rank"],
        "badge_bg": style["badge_bg"],
        "badge_fg": style["badge_fg"],
        "accent": style["accent"],
        "repo": name,
        "url": repo.get("url") or f"https://github.com/cndoin/{name}",
        "category": category,
        "lang": lang,
        "stars": stars,
        "desc_1": desc_1,
        "desc_2": desc_2,
        "tags": tags[:3],
    }


def graphql_request(query: str, variables: dict[str, Any], token: str) -> dict[str, Any]:
    payload = json.dumps({"query": query, "variables": variables}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "cndoin-profile-generator",
        },
        method="POST",
    )
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=35) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            break
        except urllib.error.HTTPError as exc:
            if exc.code not in (429, 500, 502, 503, 504) or attempt == 2:
                raise
            time.sleep(2 ** attempt)
        except (urllib.error.URLError, TimeoutError):
            if attempt == 2:
                raise
            time.sleep(2 ** attempt)
    if data.get("errors"):
        raise RuntimeError(f"GitHub GraphQL errors: {data['errors']}")
    if not (data.get("data") or {}).get("user"):
        raise RuntimeError("GitHub GraphQL returned no user; refusing to replace the profile")
    return data


def fetch_github_stats(login: str, token: str) -> dict[str, Any]:
    raw = graphql_request(GRAPHQL_QUERY, {"login": login}, token)
    user = raw["data"]["user"]
    nodes = []
    seen = set()
    after = None
    count = None
    while True:
        page = graphql_request(
            REPOS_QUERY, {"login": login, "author": user["id"], "after": after}, token
        )["data"]["user"]["repositories"]
        count = page["totalCount"]
        for repo in page["nodes"]:
            if repo is None or repo.get("isPrivate") is not False:
                raise RuntimeError("Unexpected inaccessible or non-public repository")
            key = repo["url"]
            if key in seen:
                raise RuntimeError("Repository list changed during pagination; retry on next run")
            seen.add(key)
            nodes.append(repo)
        info = page["pageInfo"]
        if not info["hasNextPage"]:
            break
        cursor = info["endCursor"]
        if not cursor or cursor == after:
            raise RuntimeError("Invalid GitHub pagination cursor")
        after = cursor
    if len(nodes) != count:
        raise RuntimeError(f"Incomplete repository list: {len(nodes)} of {count}")
    user["repositories"] = {"totalCount": count, "nodes": nodes}
    return raw

def parse_stats(raw: dict[str, Any], login: str) -> dict[str, Any]:
    user = raw["data"]["user"]
    cal = user["contributionsCollection"]["contributionCalendar"]
    weeks = cal["weeks"]
    all_days = [d for w in weeks for d in w["contributionDays"]]
    total_contribs = int(cal["totalContributions"])
    total_commits = int(user["contributionsCollection"]["totalCommitContributions"])
    peak_day = max((int(d["contributionCount"]) for d in all_days), default=0)
    recent_weeks = weeks[-16:]
    recent_days = [d for w in recent_weeks for d in w["contributionDays"]]
    active_days = sum(1 for d in recent_days if d["contributionCount"] > 0)
    recent_contributions = sum(int(d["contributionCount"]) for d in recent_days)

    repos_nodes = [r for r in user["repositories"]["nodes"] if not r.get("isPrivate")]
    active_repos = [r for r in repos_nodes if not r.get("isArchived") and r["name"].lower() != login.lower()]
    active_repos.sort(key=lambda r: r.get("pushedAt") or "", reverse=True)
    orig_repos = int(user["repositories"]["totalCount"])
    total_stars = sum(int(r.get("stargazerCount", 0)) for r in repos_nodes)

    lang_sizes: dict[str, int] = {}
    for r in active_repos:
        for edge in (r.get("languages") or {}).get("edges", []):
            lname = edge["node"]["name"]
            lang_sizes[lname] = lang_sizes.get(lname, 0) + int(edge["size"])

    total_bytes = sum(lang_sizes.values()) or 1
    sorted_langs = sorted(lang_sizes.items(), key=lambda kv: kv[1], reverse=True)
    top5 = sorted_langs[:5]
    other_bytes = sum(v for _, v in sorted_langs[5:])
    lang_breakdown = []
    for lname, sz in top5:
        pct = round(sz * 100.0 / total_bytes, 1)
        lang_breakdown.append((lname, pct, LANG_COLORS.get(lname, "#94A3B8")))
    if other_bytes > 0:
        other_pct = max(0.1, round(100.0 - sum(p for _, p, _ in lang_breakdown), 1))
        lang_breakdown.append(("Other", other_pct, "#38BDF8"))

    pinned = [r for r in (user.get("pinnedItems", {}).get("nodes") or []) if r and r.get("name") and not r.get("isArchived") and r.get("isPrivate") is False]
    chosen: list[dict[str, Any]] = []
    seen: set[str] = {login.lower()}

    for r in pinned:
        if r["name"].lower() not in seen and len(chosen) < 6:
            chosen.append(r)
            seen.add(r["name"].lower())

    candidates = [r for r in active_repos if r["name"].lower() not in seen]
    candidates.sort(
        key=lambda r: (
            1 if int(r.get("stargazerCount", 0)) > 0 else 0,
            r.get("pushedAt") or "",
        ),
        reverse=True,
    )
    for r in candidates:
        if len(chosen) >= 6:
            break
        chosen.append(r)
        seen.add(r["name"].lower())

    commissions = [build_commission_item(r, i) for i, r in enumerate(chosen)]
    side_repos = active_repos[:8]
    recent_commits = []
    for r in active_repos:
        branch = r.get("defaultBranchRef") or {}
        history = ((branch.get("target") or {}).get("history") or {}).get("nodes") or []
        if history and history[0]:
            recent_commits.append({**history[0], "repo": r["name"], "branch": branch["name"]})
    recent_commits.sort(key=lambda c: c["committedDate"], reverse=True)
    recent_commits = recent_commits[:12]

    return {
        "total_contributions": total_contribs,
        "total_commits": total_commits,
        "recent_contributions": recent_contributions,
        "recent_commits": recent_commits,
        "active_days": active_days,
        "peak_day": peak_day,
        "original_repos": orig_repos,
        "total_stars": total_stars,
        "recent_weeks": recent_weeks,
        "languages": lang_breakdown,
        "commissions": commissions,
        "side_repos": side_repos,
        "pinned_count": len(pinned),
    }


def load_hero_art_b64() -> str:
    if not HERO_ART_PATH.exists():
        raise FileNotFoundError(f"Missing {HERO_ART_PATH}")
    return base64.b64encode(HERO_ART_PATH.read_bytes()).decode("ascii")


def build_hero_svg(stats: dict[str, Any], hero_b64: str) -> str:
    """800x370 clean ethereal Miku x Starlight hero — ultra-legible on both desktop and mobile."""
    contribs = stats["total_commits"]
    repos = stats["original_repos"]
    peak = stats["peak_day"]

    # Soft drifting starlight mana motes & sakura petals
    motes = [
        (430, 320, 2.5, "#67E8F9", "6.8s", "-1.2s"),
        (485, 345, 2.0, "#FF8EC4", "7.8s", "-3.5s"),
        (540, 305, 2.8, "#39C5BB", "6.2s", "-0.8s"),
        (610, 340, 2.2, "#FDE68A", "7.4s", "-4.1s"),
        (690, 315, 2.6, "#67E8F9", "6.9s", "-2.3s"),
        (745, 330, 2.1, "#FF8EC4", "8.2s", "-5.0s"),
    ]
    mote_els = []
    for x, y, r, col, dur, beg in motes:
        mote_els.append(
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="{col}" filter="url(#softGlow)" opacity="0">'
            f'<animate attributeName="cy" values="{y};{y - 160};{y - 250}" dur="{dur}" begin="{beg}" repeatCount="indefinite"/>'
            f'<animate attributeName="cx" values="{x};{x + 14};{x - 8}" dur="{dur}" begin="{beg}" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;0.9;0.55;0" dur="{dur}" begin="{beg}" repeatCount="indefinite"/>'
            f"</circle>"
        )

    # Delicate drifting sakura petals (subtle nod to their Miku avatar)
    petals = [
        (510, -10, "9.5s", "-2.0s", "0.75"),
        (665, -14, "11.2s", "-5.5s", "0.68"),
        (755, -8,  "10.4s", "-1.0s", "0.62"),
    ]
    petal_els = []
    for px, py, dur, beg, op in petals:
        petal_els.append(
            f'<g opacity="{op}">'
            f'<path d="M 0,0 C 4,-5 10,-4 10,1 C 10,5 4,7 0,3 C -3,5 -6,2 0,0 Z" fill="#FF9ED2">'
            f'<animateTransform attributeName="transform" type="translate" values="{px},{py}; {px - 36},{py + 190}; {px - 68},{py + 390}" dur="{dur}" begin="{beg}" repeatCount="indefinite"/>'
            f'</path></g>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="800" height="370" viewBox="0 0 800 370" role="img" aria-label="Cndoin — Ethereal Starlight Developer Profile">
  <title>CNDOIN // LINDZ</title>
  <defs>
    <clipPath id="heroClip">
      <rect width="800" height="370" rx="18"/>
    </clipPath>
    <linearGradient id="leftScrim" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#090D18" stop-opacity="0.98"/>
      <stop offset="38%" stop-color="#0A1020" stop-opacity="0.94"/>
      <stop offset="58%" stop-color="#0A1020" stop-opacity="0.52"/>
      <stop offset="76%" stop-color="#0A1020" stop-opacity="0.10"/>
      <stop offset="100%" stop-color="#0A1020" stop-opacity="0.04"/>
    </linearGradient>
    <linearGradient id="bottomFade" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#090D18" stop-opacity="0"/>
      <stop offset="76%" stop-color="#090D18" stop-opacity="0.12"/>
      <stop offset="100%" stop-color="#090D18" stop-opacity="0.72"/>
    </linearGradient>
    <linearGradient id="topPrism" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#39C5BB"/>
      <stop offset="45%" stop-color="#67E8F9"/>
      <stop offset="78%" stop-color="#C4B5FD"/>
      <stop offset="100%" stop-color="#FF8EC4"/>
    </linearGradient>
    <linearGradient id="nameGrad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#FFFFFF"/>
      <stop offset="55%" stop-color="#E0FCFA"/>
      <stop offset="100%" stop-color="#67E8F9">
        <animate attributeName="stop-color" values="#67E8F9;#FF9ED2;#C4B5FD;#67E8F9" dur="8s" repeatCount="indefinite"/>
      </stop>
    </linearGradient>
    <filter id="softGlow" x="-60%" y="-60%" width="220%" height="220%">
      <feGaussianBlur stdDeviation="2.5" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
    <filter id="titleGlow" x="-20%" y="-40%" width="140%" height="180%">
      <feGaussianBlur stdDeviation="5" result="b"/>
      <feMerge>
        <feMergeNode in="b"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
  </defs>

  <g clip-path="url(#heroClip)">
    <!-- Deep Midnight Starlight Base -->
    <rect width="800" height="370" fill="#090D18"/>

    <!-- Ethereal Hatsune Miku-Inspired Anime Key Visual -->
    <image href="data:image/jpeg;base64,{hero_b64}" x="0" y="0" width="800" height="370" preserveAspectRatio="xMaxYMid slice"/>

    <!-- Silky Atmospheric Scrim -->
    <rect width="800" height="370" fill="url(#leftScrim)"/>
    <rect width="800" height="370" fill="url(#bottomFade)"/>

    <!-- Subtle Celestial Accent Arcs -->
    <circle cx="585" cy="195" r="245" fill="none" stroke="#67E8F9" stroke-opacity="0.11" stroke-width="1"/>
    <circle cx="585" cy="195" r="285" fill="none" stroke="#FF8EC4" stroke-opacity="0.08" stroke-width="1" stroke-dasharray="6 10"/>

    <!-- Animated Mana Motes & Sakura Petals -->
    {''.join(mote_els)}
    {''.join(petal_els)}

    <!-- Animated Luminous Cyan Butterfly -->
    <g transform="translate(448, 76)" opacity="0.92">
      <g filter="url(#softGlow)">
        <animateTransform attributeName="transform" type="translate" values="0,0; 12,-14; -4,-22; 8,-8; 0,0" dur="8.4s" repeatCount="indefinite"/>
        <path d="M 0,0 C -11,-12 -20,-6 -13,3 C -17,8 -10,13 0,4 Z" fill="#39C5BB" opacity="0.86">
          <animateTransform attributeName="transform" type="scale" values="1,1; 0.32,1; 1,1" dur="0.95s" repeatCount="indefinite"/>
        </path>
        <path d="M 0,0 C 11,-12 20,-6 13,3 C 17,8 10,13 0,4 Z" fill="#A5F3FC" opacity="0.92">
          <animateTransform attributeName="transform" type="scale" values="1,1; 0.32,1; 1,1" dur="0.95s" repeatCount="indefinite"/>
        </path>
        <circle cx="0" cy="1" r="1.4" fill="#FFFFFF"/>
      </g>
    </g>

    <!-- TOP STATUS PILLS (Spacious & Clean) -->
    <g transform="translate(34, 30)">
      <rect x="0" y="0" width="152" height="28" rx="14" fill="#39C5BB" fill-opacity="0.16" stroke="#39C5BB" stroke-opacity="0.6" stroke-width="1"/>
      <circle cx="17" cy="14" r="4" fill="#39C5BB">
        <animate attributeName="opacity" values="1;0.3;1" dur="2.2s" repeatCount="indefinite"/>
      </circle>
      <text x="30" y="18.5" font-family="{FONT_MONO}" font-size="12" font-weight="700" fill="#A5F3FC" letter-spacing="0.8">ONLINE · 01</text>

      <rect x="164" y="0" width="132" height="28" rx="14" fill="#131C31" fill-opacity="0.85" stroke="#2D3D5E" stroke-width="1"/>
      <text x="230" y="18.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="12" font-weight="600" fill="#CBD5E1" letter-spacing="0.8">ALIAS: LINDZ</text>
    </g>

    <!-- MAIN HERO WORDMARK -->
    <g transform="translate(34, 134)">
      <text x="2" y="-38" font-family="{FONT_MONO}" font-size="12" font-weight="700" fill="#FF8EC4" letter-spacing="2.4">STARLIGHT ARCHIVE // INTER-KNOT</text>
      <text x="0" y="20" font-family="{FONT_SANS}" font-size="64" font-weight="900" fill="url(#nameGrad)" filter="url(#titleGlow)" letter-spacing="3">CNDOIN</text>
      <text x="2" y="48" font-family="{FONT_MONO}" font-size="13" font-weight="700" fill="#67E8F9" letter-spacing="1.2">AI AGENTS · REVERSE ENG · LEAN 4 · COSMOS</text>
    </g>

    <!-- CLEAN GLASS TAGLINE BOX -->
    <g transform="translate(34, 204)">
      <rect x="0" y="0" width="420" height="62" rx="10" fill="#0F172A" fill-opacity="0.78" stroke="#263756" stroke-width="1"/>
      <rect x="0" y="10" width="4" height="42" rx="2" fill="url(#topPrism)"/>
      <text x="18" y="27" font-family="{FONT_SANS}" font-size="14.5" font-weight="700" fill="#F8FAFC">「技術は誰の手にも届くために」</text>
      <text x="18" y="48" font-family="{FONT_MONO}" font-size="11.5" fill="#94A3B8">Technology is never out of reach — serve everyone.</text>
    </g>

    <!-- BIG READABLE LIVE TELEMETRY PILLS -->
    <g transform="translate(34, 282)">
      <rect x="0" y="0" width="132" height="58" rx="10" fill="#0F172A" fill-opacity="0.84" stroke="#39C5BB" stroke-opacity="0.45"/>
      <text x="14" y="21" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" fill="#94A3B8" letter-spacing="0.8">COMMITS · 1Y</text>
      <text x="14" y="47" font-family="{FONT_MONO}" font-size="24" font-weight="800" fill="#67E8F9">{contribs}</text>

      <rect x="144" y="0" width="132" height="58" rx="10" fill="#0F172A" fill-opacity="0.84" stroke="#FF8EC4" stroke-opacity="0.45"/>
      <text x="158" y="21" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" fill="#94A3B8" letter-spacing="0.8">PUBLIC REPOS</text>
      <text x="158" y="47" font-family="{FONT_MONO}" font-size="24" font-weight="800" fill="#FF9ED2">{repos}</text>

      <rect x="288" y="0" width="132" height="58" rx="10" fill="#0F172A" fill-opacity="0.84" stroke="#FDE68A" stroke-opacity="0.45"/>
      <text x="302" y="21" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" fill="#94A3B8" letter-spacing="0.8">PEAK DAY · 1Y</text>
      <text x="302" y="47" font-family="{FONT_MONO}" font-size="24" font-weight="800" fill="#FDE68A">{peak}</text>
    </g>

    <!-- Top Luminous Prism Hairline & Clean Outer Border -->
    <rect x="0" y="0" width="800" height="3" fill="url(#topPrism)"/>
    <rect x="0.75" y="0.75" width="798.5" height="368.5" rx="18" fill="none" stroke="#39C5BB" stroke-opacity="0.32" stroke-width="1.5"/>
  </g>
</svg>
'''


def build_telemetry_svg(stats: dict[str, Any]) -> str:
    """420x308 responsive card: left half on desktop, full-width on mobile."""
    weeks = stats["recent_weeks"]
    cells = []
    cell_size = 17
    cell_gap = 6
    start_x = 29
    start_y = 62
    for w_idx, w in enumerate(weeks):
        days = w.get("contributionDays", [])
        for day in days[:7]:
            d_idx = (dt.date.fromisoformat(day["date"]).weekday() + 1) % 7
            cnt = int(day.get("contributionCount", 0))
            if cnt == 0:
                fill = "#151D30"
            elif cnt <= 3:
                fill = "#1A535C"
            elif cnt <= 10:
                fill = "#39C5BB"
            elif cnt <= 25:
                fill = "#67E8F9"
            else:
                fill = "#FF8EC4"
            cx = start_x + w_idx * (cell_size + cell_gap)
            cy = start_y + d_idx * (cell_size + cell_gap)
            cells.append(
                f'<rect x="{cx}" y="{cy}" width="{cell_size}" height="{cell_size}" rx="4" fill="{fill}"><title>{esc(day["date"])}: {cnt} contributions</title></rect>'
            )

    bar_x = 29
    bar_y = 236
    bar_w = 362
    bar_segs = []
    cur_x = float(bar_x)
    langs = stats["languages"]
    total_pct = sum(p for _, p, _ in langs) or 100.0
    for idx, (lname, pct, col) in enumerate(langs):
        seg_w = (pct / total_pct) * bar_w
        if idx == len(langs) - 1:
            seg_w = max(2.0, bar_x + bar_w - cur_x)
        bar_segs.append(
            f'<rect x="{cur_x:.1f}" y="{bar_y}" width="{max(2.0, seg_w - 2):.1f}" height="10" rx="3" fill="{col}"/>'
        )
        cur_x += seg_w

    legend_els = []
    for idx, (lname, pct, col) in enumerate(langs[:6]):
        row = idx // 3
        c = idx % 3
        lx = 26 + c * 126
        ly = 268 + row * 22
        legend_els.append(
            f'<circle cx="{lx + 4}" cy="{ly - 4}" r="3.6" fill="{col}"/>'
            f'<text x="{lx + 12}" y="{ly}" font-family="{FONT_MONO}" font-size="9.8" fill="#E2E8F0">{esc(lname)}</text>'
            f'<text x="{lx + 118}" y="{ly}" text-anchor="end" font-family="{FONT_MONO}" font-size="9.6" font-weight="700" fill="#94A3B8">{pct:.0f}%</text>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="420" height="308" viewBox="0 0 420 308" role="img" aria-label="Cndoin Signal Radar and Languages">
  <title>SIGNAL RADAR &amp; LANGUAGES // CNDOIN</title>
  <defs>
    <clipPath id="telClip"><rect width="420" height="308" rx="16"/></clipPath>
    <linearGradient id="telTop" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#39C5BB"/>
      <stop offset="100%" stop-color="#67E8F9"/>
    </linearGradient>
  </defs>
  <g clip-path="url(#telClip)">
    <rect width="420" height="308" fill="#0B101D"/>
    <rect width="420" height="3" fill="url(#telTop)"/>

    <rect x="24" y="20" width="156" height="26" rx="13" fill="#39C5BB" fill-opacity="0.16" stroke="#39C5BB" stroke-opacity="0.5"/>
    <text x="102" y="37" text-anchor="middle" font-family="{FONT_MONO}" font-size="11.5" font-weight="800" fill="#67E8F9" letter-spacing="1">ACTIVITY // 16W</text>
    <text x="392" y="37" text-anchor="end" font-family="{FONT_MONO}" font-size="11.5" font-weight="600" fill="#94A3B8">{stats["active_days"]} DAYS · {stats["recent_contributions"]} OPS</text>

    {''.join(cells)}

    <text x="29" y="227" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" fill="#64748B" letter-spacing="1">LANGUAGE SPECTRUM</text>
    <g transform="translate(292, 217)">
      <rect x="0" y="1" width="10" height="10" rx="2.5" fill="#151D30"/>
      <rect x="14" y="1" width="10" height="10" rx="2.5" fill="#1A535C"/>
      <rect x="28" y="1" width="10" height="10" rx="2.5" fill="#39C5BB"/>
      <rect x="42" y="1" width="10" height="10" rx="2.5" fill="#67E8F9"/>
      <rect x="56" y="1" width="10" height="10" rx="2.5" fill="#FF8EC4"/>
      <text x="72" y="10" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" fill="#FF9ED2">PEAK</text>
    </g>

    {''.join(bar_segs)}
    {''.join(legend_els)}

    <rect x="0.75" y="0.75" width="418.5" height="306.5" rx="16" fill="none" stroke="#22304A" stroke-width="1.5"/>
  </g>
</svg>
'''


def build_loadout_svg() -> str:
    """420x308 responsive card: right half on desktop, full-width on mobile."""
    domains = [
        ("01", "AI AGENT & HARNESS", "#39C5BB", "DeepSeek Harness 插件 · MCP 确定性记忆 · Agent 集群"),
        ("02", "VERIFY & REVERSE",   "#67E8F9", "Lean 4 形式化验证 · 反幻觉工程 · 全平台逆向工具箱"),
        ("03", "SCIENCE & COSMOS",   "#C4B5FD", "黑洞引力透镜物理模拟 · 41 项循证医学与单细胞生信"),
        ("04", "EDGE & HARDWARE",    "#FF8EC4", "ESP32 触控仪表盘 · OpenWrt 流光监测 · 多模态客户端"),
    ]
    rows = []
    for i, (num, title, col, desc) in enumerate(domains):
        dy = 60 + i * 60
        rows.append(
            f'<g transform="translate(22, {dy})">'
            f'<rect x="0" y="0" width="376" height="52" rx="10" fill="#111829" stroke="#202E47" stroke-width="1"/>'
            f'<rect x="0" y="8" width="4" height="36" rx="2" fill="{col}"/>'
            f'<rect x="14" y="10" width="28" height="19" rx="5" fill="{col}" fill-opacity="0.16"/>'
            f'<text x="28" y="23.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="11" font-weight="800" fill="{col}">{num}</text>'
            f'<text x="52" y="23.5" font-family="{FONT_MONO}" font-size="12.5" font-weight="800" fill="#F8FAFC" letter-spacing="0.6">{esc(title)}</text>'
            f'<text x="14" y="43" font-family="{FONT_SANS}" font-size="12" fill="#9AA7BF">{esc(desc)}</text>'
            f"</g>"
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="420" height="308" viewBox="0 0 420 308" role="img" aria-label="Cndoin Core Domains">
  <title>CORE DOMAINS // CNDOIN</title>
  <defs>
    <clipPath id="loadClip"><rect width="420" height="308" rx="16"/></clipPath>
    <linearGradient id="loadTop" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#C4B5FD"/>
      <stop offset="100%" stop-color="#FF8EC4"/>
    </linearGradient>
  </defs>
  <g clip-path="url(#loadClip)">
    <rect width="420" height="308" fill="#0B101D"/>
    <rect width="420" height="3" fill="url(#loadTop)"/>

    <rect x="22" y="20" width="166" height="26" rx="13" fill="#FF8EC4" fill-opacity="0.16" stroke="#FF8EC4" stroke-opacity="0.5"/>
    <text x="105" y="37" text-anchor="middle" font-family="{FONT_MONO}" font-size="11.5" font-weight="800" fill="#FFB3D9" letter-spacing="1">GRIMOIRE // 04</text>
    <text x="396" y="37" text-anchor="end" font-family="{FONT_MONO}" font-size="11.5" font-weight="600" fill="#94A3B8">FULL-STACK BUILDER</text>

    {''.join(rows)}

    <rect x="0.75" y="0.75" width="418.5" height="306.5" rx="16" fill="none" stroke="#22304A" stroke-width="1.5"/>
  </g>
</svg>
'''


def build_commissions_header_svg(pinned_count: int) -> str:
    mode = "AUTO-SYNCED FROM PINS" if pinned_count >= 6 else "AUTO-SYNCED LIVE REPOS"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="800" height="48" viewBox="0 0 800 48" role="img" aria-label="Featured Commissions Header">
  <title>FEATURED COMMISSIONS</title>
  <rect x="0" y="6" width="800" height="36" rx="12" fill="#0B101D" stroke="#22304A" stroke-width="1.2"/>
  <rect x="10" y="12" width="198" height="24" rx="12" fill="#39C5BB" fill-opacity="0.18" stroke="#39C5BB" stroke-opacity="0.55"/>
  <text x="109" y="28" text-anchor="middle" font-family="{FONT_MONO}" font-size="12" font-weight="800" fill="#67E8F9" letter-spacing="0.8">✦ 精选委托 · COMMISSIONS</text>
  <text x="224" y="28" font-family="{FONT_MONO}" font-size="12" font-weight="600" fill="#94A3B8" letter-spacing="0.8">{mode} · CLICK TO OPEN</text>
  <circle cx="754" cy="24" r="4" fill="#FF8EC4">
    <animate attributeName="opacity" values="1;0.25;1" dur="2s" repeatCount="indefinite"/>
  </circle>
  <text x="782" y="28.5" text-anchor="end" font-family="{FONT_MONO}" font-size="12" font-weight="800" fill="#FF9ED2">06</text>
</svg>
'''


def build_commission_svg(item: dict[str, Any]) -> str:
    """420x156 responsive commission card — big crisp text on both desktop & mobile."""
    accent = item["accent"]
    lang = item["lang"]
    lang_col = LANG_COLORS.get(lang, "#39C5BB")
    tags = item["tags"]
    stars = int(item["stars"])

    tag_els = []
    tx = 20
    for tag in tags:
        tw = max(56, min(108, len(tag) * 7.4 + 18))
        if tx + tw > 312:
            break
        tag_els.append(
            f'<rect x="{tx:.0f}" y="116" width="{tw:.0f}" height="22" rx="6" fill="#141D30" stroke="#263552" stroke-width="1"/>'
            f'<text x="{tx + tw / 2:.1f}" y="131" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.2" font-weight="700" fill="#CBD5E1">{esc(tag)}</text>'
        )
        tx += tw + 8

    star_badge = f"★ {stars} · OPEN ↗" if stars > 0 else "OPEN ↗"

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="420" height="156" viewBox="0 0 420 156" role="img" aria-label="{esc(item['repo'])}">
  <title>{esc(item['code'])} // {esc(item['repo'])}</title>
  <defs>
    <clipPath id="cardClip"><rect width="420" height="156" rx="14"/></clipPath>
    <linearGradient id="accentGlow" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{accent}" stop-opacity="0.18"/>
      <stop offset="55%" stop-color="{accent}" stop-opacity="0.02"/>
      <stop offset="100%" stop-color="{accent}" stop-opacity="0"/>
    </linearGradient>
  </defs>

  <g clip-path="url(#cardClip)">
    <rect width="420" height="156" fill="#0B101D"/>
    <rect width="420" height="64" fill="url(#accentGlow)"/>
    <rect x="0" y="0" width="4" height="156" fill="{accent}"/>

    <!-- Top Row: Rank Badge + Category + Language -->
    <rect x="20" y="14" width="40" height="22" rx="6" fill="{item['badge_bg']}"/>
    <text x="40" y="29" text-anchor="middle" font-family="{FONT_MONO}" font-size="11.5" font-weight="900" fill="{item['badge_fg']}">{esc(item['rank'])}</text>
    <text x="70" y="29" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" fill="{accent}" letter-spacing="0.8">{esc(item['code'])} · {esc(item['category'])}</text>

    <rect x="308" y="14" width="94" height="22" rx="11" fill="#131B2E" stroke="#273654"/>
    <circle cx="322" cy="25" r="4" fill="{lang_col}"/>
    <text x="332" y="29" font-family="{FONT_MONO}" font-size="10.8" font-weight="700" fill="#E2E8F0">{esc(lang)}</text>

    <!-- Repo Name -->
    <text x="20" y="68" font-family="{FONT_SANS}" font-size="22.5" font-weight="800" fill="#F8FAFC">{esc(item['repo'])}</text>

    <!-- Clean 2-Line Description -->
    <text x="20" y="90" font-family="{FONT_SANS}" font-size="13.2" font-weight="600" fill="#CBD5E1">{esc(item['desc_1'])}</text>
    <text x="20" y="107" font-family="{FONT_MONO}" font-size="11.2" fill="#8B9BB8">{esc(item['desc_2'])}</text>

    <!-- Tags + CTA -->
    {''.join(tag_els)}
    <text x="402" y="131" text-anchor="end" font-family="{FONT_MONO}" font-size="11.2" font-weight="800" fill="{accent}">{esc(star_badge)}</text>

    <!-- Gentle Animated Bottom Shimmer -->
    <line x1="4" y1="155" x2="416" y2="155" stroke="{accent}" stroke-width="2" stroke-dasharray="56 380" opacity="0.8">
      <animate attributeName="stroke-dashoffset" values="436;0" dur="4.6s" repeatCount="indefinite"/>
    </line>

    <rect x="0.75" y="0.75" width="418.5" height="154.5" rx="14" fill="none" stroke="#22304A" stroke-width="1.5"/>
  </g>
</svg>
'''


def build_footer_svg() -> str:
    """800x108 refined ethereal anime footer."""
    now_str = dt.datetime.now(dt.timezone.utc).strftime("%Y.%m.%d UTC")

    eq_bars = []
    heights = [14, 28, 20, 38, 24, 42, 28, 18, 38, 30, 20, 34]
    for i, h in enumerate(heights):
        bx = 28 + i * 11
        h2 = max(8, (h * 7 + 19) % 40 + 8)
        h3 = max(8, (h * 5 + 11) % 38 + 8)
        dur = 1.15 + (i % 4) * 0.24
        beg = -((i * 0.19) % 1.4)
        base_y = 78
        col = "#39C5BB" if i % 3 == 0 else ("#67E8F9" if i % 3 == 1 else "#FF8EC4")
        eq_bars.append(
            f'<rect x="{bx}" y="{base_y - h}" width="6.5" height="{h}" rx="3" fill="{col}" opacity="0.9">'
            f'<animate attributeName="height" values="{h};{h2};{h3};{h}" dur="{dur:.2f}s" begin="{beg:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="y" values="{base_y - h};{base_y - h2};{base_y - h3};{base_y - h}" dur="{dur:.2f}s" begin="{beg:.2f}s" repeatCount="indefinite"/>'
            f"</rect>"
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="800" height="108" viewBox="0 0 800 108" role="img" aria-label="Cndoin Starlight Footer">
  <title>CNDOIN // STARLIGHT GRIMOIRE</title>
  <defs>
    <clipPath id="footerClip"><rect width="800" height="108" rx="16"/></clipPath>
    <linearGradient id="footerPrism" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#39C5BB"/>
      <stop offset="50%" stop-color="#C4B5FD"/>
      <stop offset="100%" stop-color="#FF8EC4"/>
    </linearGradient>
  </defs>

  <g clip-path="url(#footerClip)">
    <rect width="800" height="108" fill="#0B101D"/>

    {''.join(eq_bars)}
    <line x1="26" y1="82" x2="158" y2="82" stroke="#22304A" stroke-width="1.5"/>

    <text x="424" y="42" text-anchor="middle" font-family="{FONT_SANS}" font-size="15.5" font-weight="700" fill="#F8FAFC" letter-spacing="0.6">
      「壁の向こうへ、星海の果てへ、蒼月草の咲く場所へ。」
    </text>
    <text x="424" y="65" text-anchor="middle" font-family="{FONT_MONO}" font-size="11.2" font-weight="600" fill="#67E8F9" letter-spacing="1">
      NEW ERIDU · RHODES ISLAND · ASTRAL EXPRESS · FRIEREN
    </text>
    <text x="424" y="85" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.5" fill="#64748B">
      Auto-synced twice daily via GitHub Actions · Zero maintenance
    </text>

    <g transform="translate(648, 25)">
      <rect x="0" y="0" width="130" height="58" rx="10" fill="#11182A" stroke="#24334F"/>
      <circle cx="16" cy="21" r="4" fill="#39C5BB">
        <animate attributeName="opacity" values="1;0.25;1" dur="2.2s" repeatCount="indefinite"/>
      </circle>
      <text x="28" y="25" font-family="{FONT_MONO}" font-size="10.8" font-weight="800" fill="#67E8F9">LIVE SYNC</text>
      <text x="14" y="45" font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="#CBD5E1">{esc(now_str)}</text>
    </g>

    <rect x="0" y="105" width="800" height="3" fill="url(#footerPrism)"/>
    <rect x="0.75" y="0.75" width="798.5" height="106.5" rx="16" fill="none" stroke="#22304A" stroke-width="1.5"/>
  </g>
</svg>
'''


def asset_url(login: str, filename: str) -> str:
    """Use explicit raw URL + content hash so GitHub Camo & browsers bust cache immediately."""
    digest = hashlib.sha256((ASSETS_DIR / filename).read_bytes()).hexdigest()[:8]
    return f"https://raw.githubusercontent.com/{login}/{login}/main/assets/starlight/{filename}?v={digest}"


def activity_text(value: str, limit: float) -> str:
    """Keep dynamic titles within card bounds; escape only after truncation."""
    clean = " ".join(str(value or "").split())
    width = 0.0
    out = []
    for ch in clean:
        w = char_visual_width(ch)
        if width + w > limit - 2:
            return "".join(out).rstrip() + "…"
        out.append(ch)
        width += w
    return "".join(out)


def build_activity_svg(stats: dict[str, Any], kind: str) -> str:
    commits = kind == "commits"
    accent = "#FF8EC4" if commits else "#39C5BB"
    title = "最新代码提交" if commits else "最近活跃仓库"
    subtitle = "COMMIT SIGNAL" if commits else "REPOSITORY SIGNAL"
    items = stats["recent_commits"] if commits else stats["side_repos"]
    rows = []
    for i, item in enumerate(items[:8]):
        y = 77 + i * 43
        if commits:
            name = item["repo"]
            date = item["committedDate"][5:10]
            detail = f'{item["oid"][:7]} · {item["messageHeadline"]}'
        else:
            name = item["name"]
            date = (item.get("pushedAt") or "")[5:10] or "—"
            lang = (item.get("primaryLanguage") or {}).get("name") or "Code"
            detail = f'{lang} · {item.get("description") or "Open source"}'
        rows.append(f'''
    <g transform="translate(20,{y})">
      <rect width="380" height="39" rx="8" fill="#101A2A" stroke="#1D2C43" stroke-width=".7"/>
      <circle cx="13" cy="13" r="2.5" fill="{accent}" opacity=".9"/>
      <text x="23" y="16" font-family="{FONT_MONO}" font-size="12.5" font-weight="700" fill="#E2E8F0">{esc(activity_text(name, 35))}</text>
      <text x="367" y="16" text-anchor="end" font-family="{FONT_MONO}" font-size="10.5" fill="{accent}">{esc(date)}</text>
      <text x="23" y="30" font-family="{FONT_MONO}" font-size="10" fill="#94A3B8">{esc(activity_text(detail, 52))}</text>
    </g>''')
    if not rows:
        rows.append(f'<text x="210" y="200" text-anchor="middle" font-family="{FONT_SANS}" font-size="13" fill="#94A3B8">暂无可见公开活动</text>')
    note = "默认分支 · 本人提交" if commits else "公开仓库 · 最近推送"
    count = f"{min(8, len(items)):02d} / {len(items):02d}"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="420" height="456" viewBox="0 0 420 456" role="img" aria-label="{title}">
  <title>{title} · {subtitle}</title>
  <defs>
    <linearGradient id="activityTop"><stop stop-color="{accent}"/><stop offset="1" stop-color="#C4B5FD" stop-opacity=".2"/></linearGradient>
  </defs>
  <rect x=".75" y=".75" width="418.5" height="454.5" rx="16" fill="#0B101D" stroke="#22304A" stroke-width="1.5"/>
  <path d="M16 2 H404" stroke="url(#activityTop)" stroke-width="2.5" stroke-linecap="round"/>
  <text x="22" y="27" font-family="{FONT_MONO}" font-size="10" font-weight="700" fill="{accent}" letter-spacing="1.2">{subtitle}</text>
  <text x="22" y="53" font-family="{FONT_SANS}" font-size="22" font-weight="700" fill="#F8FAFC">{title}</text>
  <text x="398" y="52" text-anchor="end" font-family="{FONT_MONO}" font-size="11" fill="#94A3B8">{count}</text>
  <path d="M22 65 H398" stroke="#263756"/>
  {''.join(rows)}
  <text x="23" y="439" font-family="{FONT_SANS}" font-size="10" fill="#94A3B8">{note}</text>
  <text x="398" y="439" text-anchor="end" font-family="{FONT_MONO}" font-size="10" fill="#64748B">UTC · AUTO SYNC</text>
</svg>
'''


def build_readme(stats: dict[str, Any], login: str) -> str:
    comm_links = "\n".join(
        f'  <a href="{esc(c["url"])}"><img src="{asset_url(login, c["file"])}" alt="{esc(c["repo"])}" width="404" /></a>'
        for c in stats["commissions"]
    )

    def md_text(value: str) -> str:
        return (esc(value).replace("|", "&#124;").replace("`", "&#96;")
                .replace("[", "&#91;").replace("]", "&#93;")
                .replace("*", "&#42;").replace("_", "&#95;"))

    push_links = "\n".join(
        f'- [{md_text(r["name"])}]({r["url"]}) · `{(r.get("pushedAt") or "")[:10]}`'
        for r in stats["side_repos"]
    ) or "- 暂无公开仓库活动"
    commit_links = "\n".join(
        f'- **{md_text(c["repo"])}** · [{c["oid"][:7]}]({c["url"]}) · `{c["committedDate"][:10]}` — {md_text(activity_text(c["messageHeadline"], 100))}'
        for c in stats["recent_commits"]
    ) or "- 暂无可见提交"

    return f'''<div align="center">

<!-- HERO // ETHEREAL STARLIGHT TERMINAL -->
<img src="{asset_url(login, 'hero.svg')}" alt="CNDOIN — Starlight Archive" width="100%" />

<p align="center">
  <img src="{asset_url(login, 'telemetry.svg')}" alt="CNDOIN — 16-Week Activity & Language Spectrum" width="404" />
  <img src="{asset_url(login, 'loadout.svg')}" alt="CNDOIN — Core Engineering Domains" width="404" />
</p>

<img src="{asset_url(login, 'commissions_header.svg')}" alt="Featured Commissions" width="100%" />

<p align="center">
{comm_links}
</p>

<!-- ACTIVITY // STARLIGHT SIGNAL CARDS -->
<p align="center">
  <a href="https://github.com/{login}?tab=repositories"><img src="{asset_url(login, 'activity_repos.svg')}" alt="最近活跃公开仓库 · Repository Signal" width="404" /></a>
  <a href="https://github.com/{login}"><img src="{asset_url(login, 'activity_commits.svg')}" alt="最新代码提交 · Commit Signal" width="404" /></a>
</p>

</div>

<details>
<summary>查看活动详情与提交链接</summary>

**最新提交**

{commit_links}

**最近推送**

{push_links}

<sub>热力图为最近 16 周贡献；头部提交数为过去一年 GitHub 归属的提交。提交列表仅含活跃公开非 Fork 仓库的默认分支，每仓库最新本人提交一条，最多 12 条；推送时间可包括其他分支。私有贡献受可见性限制，不公开私有仓库名称或消息。日期为 UTC。<a href="https://github.com/{login}/{login}/actions/workflows/update-profile.yml">自动同步状态</a></sub>

</details>

<div align="center">

<img src="{asset_url(login, 'footer.svg')}" alt="CNDOIN — Starlight Grimoire Footer" width="100%" />

</div>
'''


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--login", default=os.environ.get("GITHUB_LOGIN", "cndoin"))
    parser.add_argument("--stats-file", default="")
    args = parser.parse_args()

    ASSETS_DIR.mkdir(parents=True, exist_ok=True)

    if args.stats_file:
        raw = json.loads(Path(args.stats_file).read_text(encoding="utf-8-sig"))
    else:
        token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
        if not token:
            print("ERROR: GITHUB_TOKEN or --stats-file is required", file=sys.stderr)
            return 1
        raw = fetch_github_stats(args.login, token)

    stats = parse_stats(raw, args.login)
    hero_b64 = load_hero_art_b64()

    (ASSETS_DIR / "hero.svg").write_text(build_hero_svg(stats, hero_b64), encoding="utf-8")
    (ASSETS_DIR / "telemetry.svg").write_text(build_telemetry_svg(stats), encoding="utf-8")
    (ASSETS_DIR / "loadout.svg").write_text(build_loadout_svg(), encoding="utf-8")
    (ASSETS_DIR / "commissions_header.svg").write_text(
        build_commissions_header_svg(stats["pinned_count"]), encoding="utf-8"
    )
    for item in stats["commissions"]:
        (ASSETS_DIR / item["file"]).write_text(build_commission_svg(item), encoding="utf-8")
    (ASSETS_DIR / "activity_repos.svg").write_text(build_activity_svg(stats, "repos"), encoding="utf-8")
    (ASSETS_DIR / "activity_commits.svg").write_text(build_activity_svg(stats, "commits"), encoding="utf-8")
    (ASSETS_DIR / "footer.svg").write_text(build_footer_svg(), encoding="utf-8")
    README_PATH.write_text(build_readme(stats, args.login), encoding="utf-8")

    # Clean up old dossier.svg if present
    old_dossier = ASSETS_DIR / "dossier.svg"
    if old_dossier.exists():
        old_dossier.unlink()

    names = [c["repo"] for c in stats["commissions"]]
    print(
        f"Auto-synced responsive profile: contribs={stats['total_contributions']}, "
        f"commits={stats['total_commits']}, recent={stats['recent_contributions']}, "
        f"repos={stats['original_repos']}, peak={stats['peak_day']}, "
        f"pinned={stats['pinned_count']}, commissions={names}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
