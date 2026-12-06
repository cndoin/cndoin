#!/usr/bin/env python3
"""
Zero-maintenance dynamic anime GitHub profile generator for github.com/cndoin.
Fetches live GraphQL data (contributions, languages, pinned repos, latest repos),
regenerates all animated SVGs AND updates README.md commission links & side list.
Zero third-party dependencies required.
"""

from __future__ import annotations

import argparse
import base64
import datetime as dt
import html
import json
import os
import sys
import urllib.request
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"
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
    "TypeScript": "#D8FA00",
    "JavaScript": "#FFB020",
    "HTML": "#FF6B6B",
    "R": "#C084FC",
    "Kotlin": "#FF7EB6",
    "C++": "#38BDF8",
    "C": "#38BDF8",
    "Rust": "#FF6B2B",
    "Go": "#00ADD8",
    "Dockerfile": "#64748B",
    "Shell": "#4ADE80",
    "CSS": "#818CF8",
}

CARD_STYLES = [
    {"rank": "EX-RANK", "rank_bg": "#D8FA00", "rank_fg": "#0B0D12", "accent": "#D8FA00"},
    {"rank": "EX-RANK", "rank_bg": "#39C5BB", "rank_fg": "#061014", "accent": "#39C5BB"},
    {"rank": "S-RANK", "rank_bg": "#C084FC", "rank_fg": "#0B0D12", "accent": "#C084FC"},
    {"rank": "S-RANK", "rank_bg": "#FF7EB6", "rank_fg": "#120810", "accent": "#FF7EB6"},
    {"rank": "S-RANK", "rank_bg": "#38BDF8", "rank_fg": "#071018", "accent": "#38BDF8"},
    {"rank": "A+ RANK", "rank_bg": "#FF6B2B", "rank_fg": "#0E0906", "accent": "#FF6B2B"},
]

# Optional curated copy for signature repos; ANY new repo auto-renders cleanly from GitHub metadata.
CURATED_COPY = {
    "CortexDB": {
        "category": "AI MEMORY ENGINE",
        "desc_1": "确定性 AI 记忆引擎 · 双时态失效与因果图扩散",
        "desc_2": "0.74ms CSR solver · local ONNX · MCP native",
        "tags": ["MCP", "0.74ms CSR", "CAUSAL GRAPH"],
    },
    "re-perception": {
        "category": "REVERSE ENGINEERING",
        "desc_1": "AI 驱动全平台逆向工程工具箱 · 38 个子命令",
        "desc_2": "Zero third-party deps · pure stdlib · binary RE",
        "tags": ["38 CMDS", "ZERO DEPS", "DISASM"],
    },
    "photon-ring": {
        "category": "BLACK HOLE PHYSICS",
        "desc_1": "纯标准库 Python & WebGL 黑洞引力透镜模拟",
        "desc_2": "Geodesic ray tracing checked vs published constants",
        "tags": ["WEBGL", "ASTROPHYSICS", "STDLIB"],
    },
    "loupe": {
        "category": "DESIGN AUDIT AGENT",
        "desc_1": "一面给设计用的放大镜 · AI Agent 循证设计审查",
        "desc_2": "Apple HIG / Material 3 / Fluent / WCAG · DSH plugin",
        "tags": ["HIG / M3", "WCAG", "DSH PLUGIN"],
    },
    "dsh-lean4": {
        "category": "FORMAL VERIFICATION",
        "desc_1": "DeepSeek Harness × Lean 4 形式化验证驻留插件",
        "desc_2": "Resident LSP · tactic goals · Lake live monitor",
        "tags": ["LEAN 4", "LSP", "THEOREM PROVER"],
    },
    "routerdock": {
        "category": "EMBEDDED HARDWARE",
        "desc_1": "OpenWrt 触控 ESP32 伴侣仪表盘 · 实时状态控制",
        "desc_2": "LovyanGFX touch UI · OpenClash & latency probes",
        "tags": ["ESP32", "OPENWRT", "OPENCLASH"],
    },
}

GRAPHQL_QUERY = """
query($login: String!) {
  user(login: $login) {
    createdAt
    followers { totalCount }
    following { totalCount }
    pinnedItems(first: 6, types: REPOSITORY) {
      nodes {
        ... on Repository {
          name
          description
          url
          stargazerCount
          forkCount
          pushedAt
          primaryLanguage { name color }
          repositoryTopics(first: 4) {
            nodes { topic { name } }
          }
        }
      }
    }
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            contributionCount
            date
          }
        }
      }
    }
    repositories(first: 100, privacy: PUBLIC, isFork: false, ownerAffiliations: OWNER, orderBy: {field: PUSHED_AT, direction: DESC}) {
      totalCount
      nodes {
        name
        description
        url
        stargazerCount
        forkCount
        pushedAt
        primaryLanguage { name color }
        repositoryTopics(first: 4) {
          nodes { topic { name } }
        }
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges {
            size
            node { name color }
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


def wrap_two_lines(text: str, max_w1: float = 46.0, max_w2: float = 52.0) -> tuple[str, str]:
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

    # Avoid splitting an ASCII word in half when possible
    s1 = "".join(line1)
    if idx < len(clean) and clean[idx] != " " and " " in s1 and ord(clean[idx]) < 128:
        last_sp = s1.rfind(" ")
        if last_sp > len(s1) * 0.55:
            idx -= len(s1) - last_sp
            s1 = s1[:last_sp]
    s1 = s1.strip()

    rest = clean[idx:].strip()
    if not rest:
        return s1, "Auto-synced live from GitHub repository metadata"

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
        return "SECURITY & REVERSE"
    if any(k in text for k in ("lean", "formal", "verify", "proof", "hallucination")):
        return "FORMAL & VERIFY"
    if any(k in text for k in ("dsh", "deepseek-harness", "agent", "mcp", "skill")):
        return "AI AGENT & HARNESS"
    if any(k in text for k in ("black hole", "lensing", "bioinfo", "genomics", "single-cell", "seurat")):
        return "SCIENCE & RESEARCH"
    if any(k in text for k in ("esp32", "openwrt", "luci", "embedded", "android")):
        return "EDGE & HARDWARE"
    lang = (repo.get("primaryLanguage") or {}).get("name") or "OPEN SOURCE"
    return f"{lang.upper()} PROJECT"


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
        # Prefer concise topics that fit cleanly inside pill badges without mid-word clipping
        short_topics = [t for t in raw_topics if len(t) <= 13]
        tags = (short_topics + [t[:12].rstrip() for t in raw_topics if t not in short_topics])[:3]
        if not tags:
            pushed = (repo.get("pushedAt") or "")[:10]
            tags = [lang.upper(), "ACTIVE", pushed or "LIVE"]

    return {
        "file": f"comm_{idx + 1}.svg",
        "code": f"IK-0{idx + 1}",
        "rank": style["rank"],
        "rank_bg": style["rank_bg"],
        "rank_fg": style["rank_fg"],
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


def fetch_github_stats(login: str, token: str) -> dict[str, Any]:
    payload = json.dumps({"query": GRAPHQL_QUERY, "variables": {"login": login}}).encode("utf-8")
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
    with urllib.request.urlopen(req, timeout=25) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if "errors" in data:
        raise RuntimeError(f"GitHub GraphQL errors: {data['errors']}")
    return data


def parse_stats(raw: dict[str, Any], login: str) -> dict[str, Any]:
    user = raw["data"]["user"]
    cal = user["contributionsCollection"]["contributionCalendar"]
    weeks = cal["weeks"]
    all_days = [d for w in weeks for d in w["contributionDays"]]
    total_contribs = int(cal["totalContributions"])
    active_days = sum(1 for d in all_days if d["contributionCount"] > 0)
    peak_day = max((int(d["contributionCount"]) for d in all_days), default=0)
    recent_weeks = weeks[-18:] if len(weeks) >= 18 else weeks

    repos_nodes = user["repositories"]["nodes"]
    orig_repos = int(user["repositories"]["totalCount"])
    total_stars = sum(int(r.get("stargazerCount", 0)) for r in repos_nodes)

    # Language breakdown across all original non-fork repos
    lang_sizes: dict[str, int] = {}
    for r in repos_nodes:
        for edge in r.get("languages", {}).get("edges", []):
            lname = edge["node"]["name"]
            lang_sizes[lname] = lang_sizes.get(lname, 0) + int(edge["size"])

    total_bytes = sum(lang_sizes.values()) or 1
    sorted_langs = sorted(lang_sizes.items(), key=lambda kv: kv[1], reverse=True)
    top5 = sorted_langs[:5]
    other_bytes = sum(v for _, v in sorted_langs[5:])
    lang_breakdown = []
    for lname, sz in top5:
        pct = round(sz * 100.0 / total_bytes, 1)
        lang_breakdown.append((lname, pct, LANG_COLORS.get(lname, "#64748B")))
    if other_bytes > 0:
        other_pct = max(0.1, round(100.0 - sum(p for _, p, _ in lang_breakdown), 1))
        lang_breakdown.append(("C++/Other", other_pct, "#38BDF8"))

    # Select 6 dynamic commissions:
    # 1) User's GitHub Pinned Repos first (so pinning/unpinning on GitHub auto-updates the board!)
    # 2) Fill any remaining slots with starred / latest-pushed original repos (excluding profile repo)
    pinned = [r for r in (user.get("pinnedItems", {}).get("nodes") or []) if r and r.get("name")]
    chosen: list[dict[str, Any]] = []
    seen: set[str] = {login.lower()}

    for r in pinned:
        if r["name"].lower() not in seen and len(chosen) < 6:
            chosen.append(r)
            seen.add(r["name"].lower())

    # If user hasn't pinned 6 yet, prioritize: starred repos -> newest pushed repos
    candidates = [r for r in repos_nodes if r["name"].lower() not in seen]
    # Keep newest-pushed order, lightly boosting starred repos so brand-new repos still surface immediately!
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

    # Side commissions: 8 most recently pushed original repos NOT already in the 6 main cards
    side_repos = [
        r for r in repos_nodes if r["name"].lower() not in seen
    ][:8]

    return {
        "total_contributions": total_contribs,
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
    jpg_path = ASSETS_DIR / "hero_art.jpg"
    if not jpg_path.exists():
        raise FileNotFoundError(f"Missing {jpg_path}")
    return base64.b64encode(jpg_path.read_bytes()).decode("ascii")


def build_hero_svg(stats: dict[str, Any], hero_b64: str) -> str:
    contribs = stats["total_contributions"]
    repos = stats["original_repos"]
    peak = stats["peak_day"]

    motes = [
        (560, 310, 2.6, "#39C5BB", "6.2s", "-1.1s"),
        (615, 340, 2.0, "#D8FA00", "7.4s", "-3.4s"),
        (670, 295, 3.0, "#38BDF8", "5.8s", "-0.6s"),
        (735, 330, 2.2, "#39C5BB", "6.9s", "-4.2s"),
        (810, 315, 2.8, "#FF7EB6", "7.8s", "-2.0s"),
        (885, 335, 2.4, "#39C5BB", "6.1s", "-5.0s"),
        (920, 280, 1.9, "#D8FA00", "8.1s", "-1.8s"),
        (495, 325, 1.8, "#38BDF8", "7.0s", "-2.9s"),
    ]
    mote_els = []
    for x, y, r, col, dur, beg in motes:
        mote_els.append(
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="{col}" filter="url(#softGlow)" opacity="0">'
            f'<animate attributeName="cy" values="{y};{y - 165};{y - 250}" dur="{dur}" begin="{beg}" repeatCount="indefinite"/>'
            f'<animate attributeName="cx" values="{x};{x + 14};{x - 8}" dur="{dur}" begin="{beg}" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;0.92;0.65;0" dur="{dur}" begin="{beg}" repeatCount="indefinite"/>'
            f"</circle>"
        )

    hazard_stripes = []
    for i in range(9):
        sx = 12 + i * 16
        hazard_stripes.append(
            f'<polygon points="{sx},355 {sx + 8},355 {sx - 2},388 {sx - 10},388" fill="#D8FA00" opacity="0.92"/>'
        )

    ticker_text = (
        "// NEW ERIDU PROXY TERMINAL  ✦  PRTS OPERATOR FILE  ✦  "
        "ASTRAL EXPRESS DATA BANK  ✦  蒼月草 GRIMOIRE  ✦  "
        "AI AGENT &amp; DEEPSEEK HARNESS  ✦  REVERSE ENG · LEAN 4 · COSMOS  ✦  "
    )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="960" height="390" viewBox="0 0 960 390" role="img" aria-label="Cndoin Inter-Knot Proxy Terminal">
  <title>CNDOIN // INTER-KNOT PROXY TERMINAL</title>
  <defs>
    <clipPath id="heroFrame">
      <path d="M 18 0 L 942 0 L 960 18 L 960 372 L 942 390 L 18 390 L 0 372 L 0 18 Z"/>
    </clipPath>
    <clipPath id="tickerClip">
      <rect x="164" y="355" width="784" height="33"/>
    </clipPath>
    <linearGradient id="leftScrim" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#0A0C12" stop-opacity="0.98"/>
      <stop offset="34%" stop-color="#0B0E16" stop-opacity="0.95"/>
      <stop offset="56%" stop-color="#0B0E16" stop-opacity="0.62"/>
      <stop offset="76%" stop-color="#0B0E16" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="#0B0E16" stop-opacity="0.06"/>
    </linearGradient>
    <linearGradient id="bottomFade" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#0A0C12" stop-opacity="0"/>
      <stop offset="72%" stop-color="#0A0C12" stop-opacity="0.18"/>
      <stop offset="100%" stop-color="#0A0C12" stop-opacity="0.92"/>
    </linearGradient>
    <linearGradient id="topAccent" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#D8FA00"/>
      <stop offset="48%" stop-color="#39C5BB"/>
      <stop offset="82%" stop-color="#38BDF8"/>
      <stop offset="100%" stop-color="#FF7EB6"/>
    </linearGradient>
    <linearGradient id="titleGrad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#FFFFFF">
        <animate attributeName="stop-color" values="#FFFFFF;#ECFEFF;#F7FFE0;#FFFFFF" dur="6s" repeatCount="indefinite"/>
      </stop>
      <stop offset="68%" stop-color="#E2F8FF"/>
      <stop offset="100%" stop-color="#39C5BB"/>
    </linearGradient>
    <linearGradient id="scanBeam" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#39C5BB" stop-opacity="0"/>
      <stop offset="50%" stop-color="#D8FA00" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="#39C5BB" stop-opacity="0"/>
    </linearGradient>
    <pattern id="crtLines" width="4" height="4" patternUnits="userSpaceOnUse">
      <rect width="4" height="1" fill="#000000" opacity="0.22"/>
    </pattern>
    <pattern id="dotGrid" width="16" height="16" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r="0.9" fill="#39C5BB" opacity="0.12"/>
    </pattern>
    <filter id="softGlow" x="-60%" y="-60%" width="220%" height="220%">
      <feGaussianBlur stdDeviation="2.6" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
    <filter id="titleGlow" x="-20%" y="-40%" width="140%" height="180%">
      <feGaussianBlur stdDeviation="4.5" result="b"/>
      <feMerge>
        <feMergeNode in="b"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
  </defs>

  <g clip-path="url(#heroFrame)">
    <rect width="960" height="390" fill="#0A0C12"/>
    <image href="data:image/jpeg;base64,{hero_b64}" x="0" y="0" width="960" height="356" preserveAspectRatio="xMaxYMid slice"/>
    <rect width="960" height="390" fill="url(#leftScrim)"/>
    <rect width="960" height="390" fill="url(#bottomFade)"/>
    <rect x="0" y="0" width="470" height="354" fill="url(#dotGrid)"/>

    <line x1="495" y1="0" x2="438" y2="354" stroke="#39C5BB" stroke-opacity="0.16" stroke-width="1"/>
    <line x1="504" y1="0" x2="447" y2="354" stroke="#D8FA00" stroke-opacity="0.09" stroke-width="1"/>
    <path d="M 28 32 L 28 20 L 46 20" fill="none" stroke="#D8FA00" stroke-width="2"/>
    <path d="M 932 32 L 932 20 L 914 20" fill="none" stroke="#39C5BB" stroke-width="2"/>
    <path d="M 24 336 L 24 346 L 42 346" fill="none" stroke="#39C5BB" stroke-width="1.6" opacity="0.65"/>

    {''.join(mote_els)}

    <g transform="translate(534, 82)" opacity="0.88">
      <g filter="url(#softGlow)">
        <animateTransform attributeName="transform" type="translate" values="0,0; 12,-14; -4,-24; 8,-9; 0,0" dur="8.5s" repeatCount="indefinite"/>
        <path d="M 0,0 C -11,-12 -20,-6 -13,3 C -17,8 -10,13 0,4 Z" fill="#39C5BB" opacity="0.82">
          <animateTransform attributeName="transform" type="scale" values="1,1; 0.35,1; 1,1" dur="0.9s" repeatCount="indefinite"/>
        </path>
        <path d="M 0,0 C 11,-12 20,-6 13,3 C 17,8 10,13 0,4 Z" fill="#7CF9FF" opacity="0.88">
          <animateTransform attributeName="transform" type="scale" values="1,1; 0.35,1; 1,1" dur="0.9s" repeatCount="indefinite"/>
        </path>
        <circle cx="0" cy="1" r="1.4" fill="#FFFFFF"/>
      </g>
    </g>

    <g transform="translate(888, 66) scale(0.72)" opacity="0.78">
      <g filter="url(#softGlow)">
        <animateTransform attributeName="transform" type="translate" values="0,0; -14,10; -6,-12; 0,0" dur="10.2s" repeatCount="indefinite"/>
        <path d="M 0,0 C -11,-12 -20,-6 -13,3 C -17,8 -10,13 0,4 Z" fill="#38BDF8" opacity="0.8">
          <animateTransform attributeName="transform" type="scale" values="1,1; 0.3,1; 1,1" dur="1.1s" repeatCount="indefinite"/>
        </path>
        <path d="M 0,0 C 11,-12 20,-6 13,3 C 17,8 10,13 0,4 Z" fill="#D8FA00" opacity="0.72">
          <animateTransform attributeName="transform" type="scale" values="1,1; 0.3,1; 1,1" dur="1.1s" repeatCount="indefinite"/>
        </path>
      </g>
    </g>

    <g transform="translate(38, 34)">
      <polygon points="6,0 166,0 158,24 -2,24" fill="#D8FA00"/>
      <text x="82" y="16" text-anchor="middle" font-family="{FONT_MONO}" font-size="11.5" font-weight="800" fill="#0B0D12" letter-spacing="1.2">INTER-KNOT // 01</text>

      <rect x="176" y="1" width="128" height="22" rx="4" fill="#131824" stroke="#39C5BB" stroke-opacity="0.45" stroke-width="1"/>
      <circle cx="191" cy="12" r="4" fill="#39C5BB">
        <animate attributeName="opacity" values="1;0.25;1" dur="1.8s" repeatCount="indefinite"/>
      </circle>
      <text x="203" y="16" font-family="{FONT_MONO}" font-size="10.8" font-weight="700" fill="#D8F8F5" letter-spacing="0.8">PROXY ONLINE</text>

      <rect x="314" y="1" width="114" height="22" rx="4" fill="#131824" stroke="#2D3748" stroke-width="1"/>
      <text x="371" y="16" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.8" font-weight="600" fill="#9AA7BF" letter-spacing="0.8">ALIAS: LINDZ</text>
    </g>

    <g transform="translate(812, 34)">
      <rect x="0" y="0" width="108" height="22" rx="4" fill="#0B0D12" fill-opacity="0.72" stroke="#39C5BB" stroke-opacity="0.35"/>
      <circle cx="15" cy="11" r="3.5" fill="#FF4D4F">
        <animate attributeName="opacity" values="1;0.15;1" dur="1.4s" repeatCount="indefinite"/>
      </circle>
      <text x="27" y="15" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" fill="#E2E8F0" letter-spacing="1">REC · HDD</text>
    </g>

    <g transform="translate(38, 134)">
      <text x="2" y="-36" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" fill="#39C5BB" letter-spacing="2.8">OPERATOR DOSSIER // NEW ERIDU &amp; BEYOND</text>
      <text x="-2" y="24" font-family="{FONT_SANS}" font-size="68" font-weight="900" fill="#FF7EB6" opacity="0.28" letter-spacing="4">CNDOIN</text>
      <text x="3" y="22" font-family="{FONT_SANS}" font-size="68" font-weight="900" fill="#D8FA00" opacity="0.24" letter-spacing="4">CNDOIN</text>
      <text x="0" y="23" font-family="{FONT_SANS}" font-size="68" font-weight="900" fill="url(#titleGrad)" filter="url(#titleGlow)" letter-spacing="4">CNDOIN</text>
      <text x="2" y="50" font-family="{FONT_MONO}" font-size="12" font-weight="700" fill="#D8FA00" letter-spacing="1.4">AI AGENTS  ·  REVERSE ENG  ·  FORMAL VERIFY  ·  COSMOS</text>
    </g>

    <g transform="translate(38, 206)">
      <rect x="0" y="0" width="446" height="58" rx="6" fill="#10141F" fill-opacity="0.86" stroke="#243047" stroke-width="1"/>
      <rect x="0" y="0" width="4" height="58" rx="2" fill="#39C5BB"/>
      <text x="16" y="23" font-family="{FONT_SANS}" font-size="13.5" font-weight="700" fill="#F1F5F9" letter-spacing="0.6">「技術は誰の手にも届くために」 · Technology for Everyone</text>
      <text x="16" y="45" font-family="{FONT_MONO}" font-size="10.8" fill="#94A3B8">Deterministic agents, binary RE &amp; cosmic simulations.</text>
    </g>

    <g transform="translate(38, 282)">
      <rect x="0" y="0" width="142" height="52" rx="6" fill="#111520" fill-opacity="0.92" stroke="#D8FA00" stroke-opacity="0.45"/>
      <text x="14" y="19" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" fill="#94A3B8" letter-spacing="1">YEAR COMMITS</text>
      <text x="14" y="42" font-family="{FONT_MONO}" font-size="21" font-weight="800" fill="#D8FA00">{contribs}</text>
      <text x="128" y="40" text-anchor="end" font-family="{FONT_MONO}" font-size="9.5" fill="#64748B">LIVE</text>

      <rect x="152" y="0" width="142" height="52" rx="6" fill="#111520" fill-opacity="0.92" stroke="#39C5BB" stroke-opacity="0.45"/>
      <text x="166" y="19" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" fill="#94A3B8" letter-spacing="1">ORIGINAL REPOS</text>
      <text x="166" y="42" font-family="{FONT_MONO}" font-size="21" font-weight="800" fill="#39C5BB">{repos}</text>
      <text x="280" y="40" text-anchor="end" font-family="{FONT_MONO}" font-size="9.5" fill="#64748B">PUB</text>

      <rect x="304" y="0" width="142" height="52" rx="6" fill="#111520" fill-opacity="0.92" stroke="#FF6B2B" stroke-opacity="0.45"/>
      <text x="318" y="19" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" fill="#94A3B8" letter-spacing="1">PEAK BURST</text>
      <text x="318" y="42" font-family="{FONT_MONO}" font-size="21" font-weight="800" fill="#FF6B2B">{peak}/d</text>
      <text x="432" y="40" text-anchor="end" font-family="{FONT_MONO}" font-size="9.5" fill="#64748B">MAX</text>
    </g>

    <rect x="0" y="354" width="960" height="36" fill="#090B10" fill-opacity="0.96"/>
    <line x1="0" y1="354" x2="960" y2="354" stroke="#253047" stroke-width="1"/>
    <g>{''.join(hazard_stripes)}</g>
    <rect x="154" y="355" width="2" height="34" fill="#D8FA00" opacity="0.6"/>
    <g clip-path="url(#tickerClip)">
      <text x="170" y="376" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" fill="#CBD5E1" letter-spacing="1.4">
        <animate attributeName="x" values="170;-720" dur="22s" repeatCount="indefinite"/>
        {ticker_text}{ticker_text}
      </text>
    </g>

    <rect x="0" y="-70" width="960" height="70" fill="url(#scanBeam)">
      <animate attributeName="y" values="-70;390" dur="6.8s" repeatCount="indefinite"/>
    </rect>
    <rect width="960" height="390" fill="url(#crtLines)" opacity="0.45"/>

    <rect x="0" y="0" width="960" height="3" fill="url(#topAccent)"/>
    <path d="M 18 0.75 L 942 0.75 L 959.25 18 L 959.25 372 L 942 389.25 L 18 389.25 L 0.75 372 L 0.75 18 Z"
          fill="none" stroke="#39C5BB" stroke-opacity="0.35" stroke-width="1.5"/>
  </g>
</svg>
'''


def build_dossier_svg(stats: dict[str, Any]) -> str:
    weeks = stats["recent_weeks"]
    cells = []
    cell_size = 16
    cell_gap = 6
    start_x = 37
    start_y = 62
    for w_idx, w in enumerate(weeks):
        days = w.get("contributionDays", [])
        for d_idx, day in enumerate(days[:7]):
            cnt = int(day.get("contributionCount", 0))
            if cnt == 0:
                fill = "#161B26"
                op = "1"
            elif cnt <= 3:
                fill = "#1B4D54"
                op = "1"
            elif cnt <= 10:
                fill = "#39C5BB"
                op = "0.88"
            elif cnt <= 25:
                fill = "#9AE630"
                op = "0.95"
            else:
                fill = "#D8FA00"
                op = "1"
            cx = start_x + w_idx * (cell_size + cell_gap)
            cy = start_y + d_idx * (cell_size + cell_gap)
            cells.append(
                f'<rect x="{cx}" y="{cy}" width="{cell_size}" height="{cell_size}" '
                f'rx="3" fill="{fill}" opacity="{op}"/>'
            )

    bar_x = 37
    bar_y = 236
    bar_w = 390
    bar_segs = []
    cur_x = float(bar_x)
    langs = stats["languages"]
    total_pct = sum(p for _, p, _ in langs) or 100.0
    for idx, (lname, pct, col) in enumerate(langs):
        seg_w = (pct / total_pct) * bar_w
        if idx == len(langs) - 1:
            seg_w = max(2.0, bar_x + bar_w - cur_x)
        bar_segs.append(
            f'<rect x="{cur_x:.1f}" y="{bar_y}" width="{max(2.0, seg_w - 2):.1f}" '
            f'height="10" rx="2" fill="{col}"/>'
        )
        cur_x += seg_w

    legend_els = []
    for idx, (lname, pct, col) in enumerate(langs[:6]):
        row = idx // 3
        c = idx % 3
        lx = 37 + c * 133
        ly = 266 + row * 21
        legend_els.append(
            f'<circle cx="{lx + 4}" cy="{ly - 3.5}" r="3.5" fill="{col}"/>'
            f'<text x="{lx + 12}" y="{ly}" font-family="{FONT_MONO}" font-size="9.6" fill="#CBD5E1">{esc(lname)}</text>'
            f'<text x="{lx + 123}" y="{ly}" text-anchor="end" font-family="{FONT_MONO}" font-size="9.4" font-weight="700" fill="#94A3B8">{pct:.1f}%</text>'
        )

    domains = [
        (
            "01",
            "AGENT & HARNESS",
            "#D8FA00",
            "DeepSeek Harness 插件生态 · MCP 确定性记忆 · Agent 舰队控制",
            "CortexDB · seekfleet · loupe",
        ),
        (
            "02",
            "VERIFY & REVERSE",
            "#39C5BB",
            "Lean 4 形式化证明 · 反幻觉闸门 · 38 子命令零依赖逆向工具箱",
            "dsh-lean4 · re-perception · touchstone",
        ),
        (
            "03",
            "SCIENCE & COSMOS",
            "#C084FC",
            "黑洞引力透镜物理模拟 · 41 项循证医学与单细胞生信工作流",
            "photon-ring · med-biostat · seurat-sc",
        ),
        (
            "04",
            "EDGE & HARDWARE",
            "#FF6B2B",
            "ESP32 触控仪表盘 · OpenWrt 流光监测 · 多模态 Android 客户端",
            "routerdock · fluxora · OpenForge-30",
        ),
    ]
    domain_els = []
    for i, (num, title, col, desc, repos_line) in enumerate(domains):
        dy = 56 + i * 60
        domain_els.append(
            f'<g transform="translate(480, {dy})">'
            f'<rect x="0" y="0" width="448" height="52" rx="6" fill="#131824" stroke="#222B3E" stroke-width="1"/>'
            f'<rect x="0" y="0" width="4" height="52" rx="2" fill="{col}"/>'
            f'<rect x="14" y="10" width="28" height="18" rx="3" fill="{col}" fill-opacity="0.16" stroke="{col}" stroke-opacity="0.5"/>'
            f'<text x="28" y="23" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.5" font-weight="800" fill="{col}">{num}</text>'
            f'<text x="52" y="23" font-family="{FONT_MONO}" font-size="11.6" font-weight="800" fill="#F1F5F9" letter-spacing="0.6">{esc(title)}</text>'
            f'<text x="436" y="22" text-anchor="end" font-family="{FONT_MONO}" font-size="9.2" fill="#64748B">{esc(repos_line)}</text>'
            f'<text x="14" y="42" font-family="{FONT_SANS}" font-size="11.5" fill="#9AA7BF">{esc(desc)}</text>'
            f"</g>"
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="960" height="316" viewBox="0 0 960 316" role="img" aria-label="Cndoin Operator Dossier and Telemetry">
  <title>OPERATOR DOSSIER &amp; TELEMETRY // CNDOIN</title>
  <defs>
    <clipPath id="dossierClip">
      <path d="M 14 0 L 946 0 L 960 14 L 960 302 L 946 316 L 14 316 L 0 302 L 0 14 Z"/>
    </clipPath>
    <linearGradient id="dossierTop" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#39C5BB"/>
      <stop offset="50%" stop-color="#D8FA00"/>
      <stop offset="100%" stop-color="#C084FC"/>
    </linearGradient>
  </defs>

  <g clip-path="url(#dossierClip)">
    <rect width="960" height="316" fill="#0B0D13"/>
    <rect width="960" height="2.5" fill="url(#dossierTop)"/>

    <rect x="16" y="16" width="432" height="284" rx="10" fill="#0F131D" stroke="#222A3D" stroke-width="1"/>
    <polygon points="32,28 196,28 188,48 24,48" fill="#182032" stroke="#39C5BB" stroke-opacity="0.45"/>
    <text x="110" y="42" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.8" font-weight="800" fill="#39C5BB" letter-spacing="1.2">SIGNAL RADAR // 18W</text>
    <text x="428" y="42" text-anchor="end" font-family="{FONT_MONO}" font-size="10.5" fill="#94A3B8">{stats["active_days"]} ACTIVE DAYS · {stats["total_contributions"]} OPS</text>

    {''.join(cells)}

    <text x="37" y="226" font-family="{FONT_MONO}" font-size="10" font-weight="700" fill="#64748B" letter-spacing="1">LANGUAGE SPECTRUM</text>
    <g transform="translate(316, 217)">
      <text x="0" y="9" font-family="{FONT_MONO}" font-size="9" fill="#64748B">LOW</text>
      <rect x="24" y="1" width="9" height="9" rx="2" fill="#161B26"/>
      <rect x="36" y="1" width="9" height="9" rx="2" fill="#1B4D54"/>
      <rect x="48" y="1" width="9" height="9" rx="2" fill="#39C5BB"/>
      <rect x="60" y="1" width="9" height="9" rx="2" fill="#9AE630"/>
      <rect x="72" y="1" width="9" height="9" rx="2" fill="#D8FA00"/>
      <text x="86" y="9" font-family="{FONT_MONO}" font-size="9" fill="#D8FA00">MAX</text>
    </g>

    {''.join(bar_segs)}
    {''.join(legend_els)}

    <rect x="464" y="16" width="480" height="284" rx="10" fill="#0F131D" stroke="#222A3D" stroke-width="1"/>
    <polygon points="484,28 666,28 658,48 476,48" fill="#D8FA00"/>
    <text x="571" y="42" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.8" font-weight="800" fill="#0B0D12" letter-spacing="1.2">PRTS LOADOUT // 04</text>
    <text x="928" y="42" text-anchor="end" font-family="{FONT_MONO}" font-size="10.5" fill="#94A3B8">CLASS: FULL-STACK ARCHITECT</text>

    {''.join(domain_els)}

    <path d="M 14 0.75 L 946 0.75 L 959.25 14 L 959.25 302 L 946 315.25 L 14 315.25 L 0.75 302 L 0.75 14 Z"
          fill="none" stroke="#263147" stroke-width="1.2"/>
  </g>
</svg>
'''


def build_commissions_header_svg(pinned_count: int) -> str:
    mode = "AUTO-SYNCED FROM PINS" if pinned_count >= 6 else "AUTO-SYNCED FROM PINS &amp; LATEST REPOS"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="960" height="44" viewBox="0 0 960 44" role="img" aria-label="Inter-Knot Commissions Header">
  <title>INTER-KNOT COMMISSIONS</title>
  <rect x="0" y="6" width="960" height="32" rx="6" fill="#0D1119" stroke="#222C40" stroke-width="1"/>
  <polygon points="10,6 226,6 216,38 0,38" fill="#D8FA00"/>
  <text x="112" y="26" text-anchor="middle" font-family="{FONT_MONO}" font-size="11.5" font-weight="900" fill="#0B0D12" letter-spacing="1.2">INTER-KNOT // 绳网核心委托</text>
  <text x="242" y="26" font-family="{FONT_MONO}" font-size="10.8" font-weight="700" fill="#94A3B8" letter-spacing="1">{mode} — CLICK ANY CARD</text>
  <circle cx="914" cy="22" r="3.5" fill="#39C5BB">
    <animate attributeName="opacity" values="1;0.2;1" dur="1.8s" repeatCount="indefinite"/>
  </circle>
  <text x="944" y="26" text-anchor="end" font-family="{FONT_MONO}" font-size="10.5" font-weight="800" fill="#39C5BB">06</text>
</svg>
'''


def build_commission_svg(item: dict[str, Any]) -> str:
    accent = item["accent"]
    lang = item["lang"]
    lang_col = LANG_COLORS.get(lang, "#39C5BB")
    tags = item["tags"]
    stars = int(item["stars"])

    tag_els = []
    tx = 20
    for tag in tags:
        tw = max(56, min(118, len(tag) * 7 + 18))
        if tx + tw > 348:
            break
        tag_els.append(
            f'<rect x="{tx}" y="106" width="{tw}" height="20" rx="4" fill="#171D2B" stroke="#27324A" stroke-width="1"/>'
            f'<text x="{tx + tw / 2:.1f}" y="120" text-anchor="middle" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" fill="#CBD5E1">{esc(tag)}</text>'
        )
        tx += tw + 8

    star_badge = f"★ {stars} · OPEN ↗" if stars > 0 else "OPEN ↗"

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="472" height="142" viewBox="0 0 472 142" role="img" aria-label="{esc(item['repo'])}">
  <title>{esc(item['code'])} // {esc(item['repo'])}</title>
  <defs>
    <clipPath id="cardClip">
      <path d="M 12 0 L 460 0 L 472 12 L 472 130 L 460 142 L 12 142 L 0 130 L 0 12 Z"/>
    </clipPath>
    <linearGradient id="accentFade" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{accent}" stop-opacity="0.22"/>
      <stop offset="60%" stop-color="{accent}" stop-opacity="0.03"/>
      <stop offset="100%" stop-color="{accent}" stop-opacity="0"/>
    </linearGradient>
    <pattern id="diagHatch" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
      <line x1="0" y1="0" x2="0" y2="8" stroke="{accent}" stroke-opacity="0.14" stroke-width="2"/>
    </pattern>
  </defs>

  <g clip-path="url(#cardClip)">
    <rect width="472" height="142" fill="#0E121B"/>
    <rect width="472" height="44" fill="url(#accentFade)"/>
    <rect x="372" y="0" width="100" height="44" fill="url(#diagHatch)" opacity="0.6"/>
    <rect x="0" y="0" width="4" height="142" fill="{accent}"/>

    <polygon points="24,12 96,12 90,32 18,32" fill="{item['rank_bg']}"/>
    <text x="57" y="25.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.2" font-weight="900" fill="{item['rank_fg']}" letter-spacing="0.8">{esc(item['rank'])}</text>
    <text x="108" y="26" font-family="{FONT_MONO}" font-size="10.8" font-weight="700" fill="{accent}" letter-spacing="1">{esc(item['code'])} // {esc(item['category'])}</text>

    <rect x="368" y="12" width="88" height="20" rx="4" fill="#121722" fill-opacity="0.92" stroke="#2A354D"/>
    <circle cx="381" cy="22" r="4" fill="{lang_col}"/>
    <text x="391" y="25.5" font-family="{FONT_MONO}" font-size="10" font-weight="700" fill="#E2E8F0">{esc(lang)}</text>

    <text x="20" y="61" font-family="{FONT_SANS}" font-size="21" font-weight="800" fill="#F8FAFC" letter-spacing="0.3">{esc(item['repo'])}</text>
    <text x="20" y="81" font-family="{FONT_SANS}" font-size="12.2" font-weight="600" fill="#CBD5E1">{esc(item['desc_1'])}</text>
    <text x="20" y="97" font-family="{FONT_MONO}" font-size="10.4" fill="#8B99B3">{esc(item['desc_2'])}</text>

    {''.join(tag_els)}
    <text x="454" y="120" text-anchor="end" font-family="{FONT_MONO}" font-size="10.5" font-weight="800" fill="{accent}">{esc(star_badge)}</text>

    <line x1="4" y1="141" x2="468" y2="141" stroke="{accent}" stroke-width="2" stroke-dasharray="64 420" opacity="0.85">
      <animate attributeName="stroke-dashoffset" values="484;0" dur="4.2s" repeatCount="indefinite"/>
    </line>

    <path d="M 12 0.75 L 460 0.75 L 471.25 12 L 471.25 130 L 460 141.25 L 12 141.25 L 0.75 130 L 0.75 12 Z"
          fill="none" stroke="#26324A" stroke-width="1.2"/>
  </g>
</svg>
'''


def build_footer_svg() -> str:
    now_str = dt.datetime.now(dt.timezone.utc).strftime("%Y.%m.%d UTC")

    eq_bars = []
    heights = [14, 28, 20, 38, 24, 44, 30, 18, 42, 34, 22, 36, 26, 40, 16, 28]
    for i, h in enumerate(heights):
        bx = 96 + i * 10
        h2 = max(8, (h * 7 + 19) % 44 + 6)
        h3 = max(8, (h * 5 + 11) % 42 + 6)
        dur = 1.05 + (i % 5) * 0.21
        beg = -((i * 0.17) % 1.4)
        base_y = 78
        col = "#D8FA00" if i % 3 == 0 else ("#39C5BB" if i % 3 == 1 else "#38BDF8")
        eq_bars.append(
            f'<rect x="{bx}" y="{base_y - h}" width="6" height="{h}" rx="2" fill="{col}" opacity="0.9">'
            f'<animate attributeName="height" values="{h};{h2};{h3};{h}" dur="{dur:.2f}s" begin="{beg:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="y" values="{base_y - h};{base_y - h2};{base_y - h3};{base_y - h}" dur="{dur:.2f}s" begin="{beg:.2f}s" repeatCount="indefinite"/>'
            f"</rect>"
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="960" height="108" viewBox="0 0 960 108" role="img" aria-label="Cndoin Inter-Knot Footer">
  <title>CNDOIN // INTER-KNOT RADIO &amp; GRIMOIRE</title>
  <defs>
    <clipPath id="footerClip">
      <path d="M 14 0 L 946 0 L 960 14 L 960 94 L 946 108 L 14 108 L 0 94 L 0 14 Z"/>
    </clipPath>
    <linearGradient id="footerLine" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#D8FA00"/>
      <stop offset="50%" stop-color="#39C5BB"/>
      <stop offset="100%" stop-color="#FF7EB6"/>
    </linearGradient>
  </defs>

  <g clip-path="url(#footerClip)">
    <rect width="960" height="108" fill="#0B0E15"/>

    <g transform="translate(26, 20)">
      <g>
        <animateTransform attributeName="transform" type="translate" values="0,0; 0,-3; 0,0" dur="2.2s" repeatCount="indefinite"/>
        <rect x="10" y="0" width="9" height="22" rx="4.5" fill="#1C2436" stroke="#39C5BB" stroke-width="1.5"/>
        <rect x="33" y="0" width="9" height="22" rx="4.5" fill="#1C2436" stroke="#D8FA00" stroke-width="1.5"/>
        <rect x="13" y="5" width="3" height="12" rx="1.5" fill="#39C5BB"/>
        <rect x="36" y="5" width="3" height="12" rx="1.5" fill="#D8FA00"/>
        <rect x="4" y="18" width="44" height="38" rx="14" fill="#151B29" stroke="#334155" stroke-width="1.5"/>
        <rect x="10" y="26" width="32" height="18" rx="6" fill="#070A10"/>
        <rect x="16" y="31" width="6" height="8" rx="2" fill="#D8FA00">
          <animate attributeName="height" values="8;8;1;8;8" keyTimes="0;0.45;0.5;0.55;1" dur="4.2s" repeatCount="indefinite"/>
          <animate attributeName="y" values="31;31;35;31;31" keyTimes="0;0.45;0.5;0.55;1" dur="4.2s" repeatCount="indefinite"/>
        </rect>
        <rect x="30" y="31" width="6" height="8" rx="2" fill="#39C5BB">
          <animate attributeName="height" values="8;8;1;8;8" keyTimes="0;0.45;0.5;0.55;1" dur="4.2s" repeatCount="indefinite"/>
          <animate attributeName="y" values="31;31;35;31;31" keyTimes="0;0.45;0.5;0.55;1" dur="4.2s" repeatCount="indefinite"/>
        </rect>
        <rect x="14" y="54" width="24" height="6" rx="3" fill="#FF6B2B"/>
      </g>
    </g>

    {''.join(eq_bars)}
    <line x1="94" y1="82" x2="256" y2="82" stroke="#26324A" stroke-width="1.5"/>

    <text x="530" y="42" text-anchor="middle" font-family="{FONT_SANS}" font-size="14.5" font-weight="700" fill="#F1F5F9" letter-spacing="0.8">
      「壁の向こうへ、星海の果てへ、蒼月草の咲く場所へ。」
    </text>
    <text x="530" y="64" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.5" font-weight="600" fill="#39C5BB" letter-spacing="1.4">
      NEW ERIDU  ·  RHODES ISLAND  ·  ASTRAL EXPRESS  ·  BEYOND JOURNEY'S END
    </text>
    <text x="530" y="84" text-anchor="middle" font-family="{FONT_MONO}" font-size="10" fill="#64748B">
      Zero-maintenance live profile — auto-synced twice daily via GitHub Actions
    </text>

    <g transform="translate(806, 26)">
      <rect x="0" y="0" width="132" height="56" rx="8" fill="#121722" stroke="#26324A"/>
      <circle cx="16" cy="20" r="3.5" fill="#D8FA00">
        <animate attributeName="opacity" values="1;0.2;1" dur="2s" repeatCount="indefinite"/>
      </circle>
      <text x="27" y="23.5" font-family="{FONT_MONO}" font-size="10" font-weight="800" fill="#D8FA00" letter-spacing="0.8">NODE SYNC</text>
      <text x="14" y="43" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" fill="#CBD5E1">{esc(now_str)}</text>
    </g>

    <rect x="0" y="105.5" width="960" height="2.5" fill="url(#footerLine)"/>
    <path d="M 14 0.75 L 946 0.75 L 959.25 14 L 959.25 94 L 946 107.25 L 14 107.25 L 0.75 94 L 0.75 14 Z"
          fill="none" stroke="#253047" stroke-width="1.2"/>
  </g>
</svg>
'''


def build_readme(stats: dict[str, Any]) -> str:
    comms = stats["commissions"]
    rows_html = []
    for i in range(0, len(comms), 2):
        pair = comms[i : i + 2]
        line = "\n".join(
            f'  <a href="{c["url"]}"><img src="./assets/{c["file"]}" alt="{c["repo"]}" width="49.2%" /></a>'
            for c in pair
        )
        rows_html.append(line)
    grid_html = "\n  <br />\n".join(rows_html)

    side_rows = []
    for idx, r in enumerate(stats["side_repos"], start=1):
        name = r["name"]
        url = r.get("url") or f"https://github.com/cndoin/{name}"
        lang = (r.get("primaryLanguage") or {}).get("name") or "Code"
        desc = " ".join((r.get("description") or "Open-source project").split()).replace("|", "\\|")
        if len(desc) > 96:
            desc = desc[:95].rstrip() + "…"
        updated = (r.get("pushedAt") or "")[:10]
        side_rows.append(
            f"| `SD-0{idx}` | [**{name}**]({url}) | `{lang}` | {desc} | `{updated}` |"
        )
    side_table = "\n".join(side_rows)

    return f'''<div align="center">

<!-- INTER-KNOT // HERO TERMINAL -->
<img src="./assets/hero.svg" alt="CNDOIN — Inter-Knot Proxy Terminal" width="100%" />

<!-- OPERATOR DOSSIER // LIVE TELEMETRY & PRTS LOADOUT -->
<img src="./assets/dossier.svg" alt="CNDOIN — Operator Dossier and Telemetry" width="100%" />

<!-- INTER-KNOT COMMISSIONS HEADER -->
<img src="./assets/commissions_header.svg" alt="Inter-Knot Signature Commissions" width="100%" />

<!-- CLICKABLE 2x3 INTER-KNOT COMMISSION BOARD (AUTO-SYNCED) -->
<p align="center">
{grid_html}
</p>

<!-- INTER-KNOT RADIO // ANIMATED FOOTER -->
<img src="./assets/footer.svg" alt="CNDOIN — Inter-Knot Radio & Grimoire" width="100%" />

</div>

<br />

<details>
<summary><code>[+] SIDE COMMISSIONS // 最近活跃分支委托 (Auto-Synced from Latest Repos)</code></summary>

<br />

| Code | Repository | Lang | Summary | Updated |
| :--- | :--- | :--- | :--- | :--- |
{side_table}

</details>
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
    (ASSETS_DIR / "dossier.svg").write_text(build_dossier_svg(stats), encoding="utf-8")
    (ASSETS_DIR / "commissions_header.svg").write_text(
        build_commissions_header_svg(stats["pinned_count"]), encoding="utf-8"
    )
    for item in stats["commissions"]:
        (ASSETS_DIR / item["file"]).write_text(build_commission_svg(item), encoding="utf-8")
    (ASSETS_DIR / "footer.svg").write_text(build_footer_svg(), encoding="utf-8")
    README_PATH.write_text(build_readme(stats), encoding="utf-8")

    names = [c["repo"] for c in stats["commissions"]]
    print(
        f"Auto-synced profile: contribs={stats['total_contributions']}, "
        f"repos={stats['original_repos']}, peak={stats['peak_day']}, "
        f"pinned={stats['pinned_count']}, commissions={names}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
