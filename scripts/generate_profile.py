#!/usr/bin/env python3
"""Generate CNDOIN's full-color comic and public GitHub activity digest."""
from __future__ import annotations

import argparse
import base64
import csv
import datetime as dt
import functools
import hashlib
import html
import json
import math
import os
import ssl
import sys
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets" / "starlight"
HERO_ART_PATH = ROOT / "assets" / "hero_art.jpg"
README_PATH = ROOT / "README.md"

CST = dt.timezone(dt.timedelta(hours=8), name="CST")

LANG_COLORS: dict[str, str] = {
    "Python": "#39C5BB",
    "TypeScript": "#38BDF8",
    "Lean": "#A78BFA",
    "Lean 4": "#A78BFA",
    "JavaScript": "#FDE68A",
    "C++": "#FB7185",
    "C": "#60A5FA",
    "R": "#818CF8",
    "HTML": "#FF8EC4",
    "Kotlin": "#F472B6",
    "Rust": "#FB923C",
    "Go": "#2DD4BF",
    "Shell": "#4ADE80",
    "CSS": "#C084FC",
    "Dockerfile": "#94A3B8",
}

CURATED_COPY: dict[str, dict[str, Any]] = {
    "erdos-1108-certs": {
        "category": "FORMAL PROOF",
        "pillar": "verify",
        "weight": 98,
        "summary": "Erdős #1108 形式化证明与确定性计算搜索证书",
        "desc_1": "Erdős #1108 Lean 4 形式化证明与谱界证书",
    },
    "CortexDB": {
        "category": "AI MEMORY",
        "pillar": "agent",
        "weight": 99,
        "summary": "确定性 MCP 记忆引擎 · 双时态因果图扩散与 0.74ms 求解器",
        "desc_1": "确定性 AI 记忆引擎 · 双时态失效与因果图扩散",
    },
    "re-perception": {
        "category": "REVERSE ENG",
        "pillar": "science",
        "weight": 96,
        "summary": "零依赖 AI 全平台逆向工程工具箱 · 38 个子命令",
        "desc_1": "AI 全平台逆向工程套件 · 识别/反汇编/符号还原",
    },
    "seekfleet": {
        "category": "AGENT FLEET",
        "pillar": "agent",
        "weight": 93,
        "summary": "跨平台多 Agent 编队控制面 · MCP 策略守卫与局域网面板",
        "desc_1": "跨平台 AI Agent 编队控制面 · 策略守卫与编排",
    },
    "photon-ring": {
        "category": "ASTROPHYSICS",
        "pillar": "science",
        "weight": 92,
        "summary": "纯标准库广义相对论黑洞引力透镜与测地线光线追踪",
        "desc_1": "广义相对论黑洞引力透镜 · 纯标准库与 WebGL",
    },
    "routerdock": {
        "category": "EMBEDDED HW",
        "pillar": "edge",
        "weight": 91,
        "summary": "OpenWrt 触控优先 ESP32 伴侣屏 · 实时指标与节点测速",
        "desc_1": "OpenWrt 触控 ESP32 硬件伴侣 · 流量与节点控制",
    },
    "touchstone": {
        "category": "ANTI-HALLUC",
        "pillar": "verify",
        "weight": 89,
        "summary": "反幻觉工程套件 · 可执行核查、证据账本与稳定性闸门",
        "desc_1": "反幻觉工程套件 · 可执行核查与可溯源证据闸门",
    },
    "loupe": {
        "category": "DESIGN AUDIT",
        "pillar": "edge",
        "weight": 88,
        "summary": "AI 循证设计审查放大镜 · Apple HIG / M3 / Fluent / WCAG",
        "desc_1": "给设计用的循证放大镜 · 多规范量化审查与溯源",
    },
    "mr-agent-skills": {
        "category": "BIOSTAT / MR",
        "pillar": "science",
        "weight": 87,
        "summary": "可复核孟德尔随机化与 GWAS 因果推断多语种 Agent 套件",
        "desc_1": "可审计孟德尔随机化工作流 · GWAS 因果推断",
    },
    "vacuity": {
        "category": "STATIC VERIFY",
        "pillar": "verify",
        "weight": 86,
        "summary": "空洞测试猎手 · AST 永真断言静态检测与作用域变异测试",
        "desc_1": "揪出永真无效测试 · AST 重言式与作用域变异测试",
    },
    "dsh-lean4": {
        "category": "FORMAL IDE",
        "pillar": "verify",
        "weight": 85,
        "summary": "DeepSeek Harness × Lean 4 常驻 LSP 与证明目标实时监控",
        "desc_1": "DeepSeek Harness × Lean 4 形式化验证工作台",
    },
    "dsh-custom-theme": {
        "category": "SHADER & UI",
        "pillar": "edge",
        "weight": 84,
        "summary": "DSH 全能视觉引擎 · WebGL 着色器、菲涅尔液态玻璃与 42 预设",
        "desc_1": "DSH 视觉引擎 · 菲涅尔液态玻璃与 WebGL 着色器",
    },
    "dsh-agent-meeting": {
        "category": "MULTI-AGENT",
        "pillar": "agent",
        "weight": 83,
        "summary": "独立子 Agent 主持式圆桌议事厅与可溯源纪要生成插件",
        "desc_1": "多子 Agent 主持式圆桌研讨与引文纪要指挥中心",
    },
    "med-biostat-skill": {
        "category": "BIOINFORMATICS",
        "pillar": "science",
        "weight": 85,
        "summary": "循证医学与生物统计引擎 · 涵盖单细胞/WGCNA/因果推断等 41 法",
        "desc_1": "循证医学与生信研究引擎 · 内置 41 种统计算法",
    },
    "packwrt": {
        "category": "OPENWRT SDK",
        "pillar": "edge",
        "weight": 82,
        "summary": "零依赖 OpenWrt 软件包脚手架、静态校验与自动化构建工具",
        "desc_1": "零依赖 OpenWrt 软件包脚手架、校验与构建套件",
    },
    "luci-app-fluxora": {
        "category": "NETWORK HUD",
        "pillar": "edge",
        "weight": 81,
        "summary": "Fluxora 流光 · 轻量持久化 OpenWrt LuCI 广域网流量观测台",
        "desc_1": "Fluxora 流光 · 轻量持久化 OpenWrt 流量观测台",
    },
    "cytoscape-agent-skill": {
        "category": "BIO NETWORK",
        "pillar": "science",
        "weight": 80,
        "summary": "通过 CyREST / Commands API / MCP 驱动 Cytoscape 网络拓扑引擎",
        "desc_1": "AI 驱动 Cytoscape Desktop 生物网络拓扑引擎",
    },
    "gitpilot": {
        "category": "RELEASE OPS",
        "pillar": "agent",
        "weight": 79,
        "summary": "可核验 GitHub 发版指挥官 · 提交审计、开源就绪检查与自动发布",
        "desc_1": "AI 驱动 GitHub 发版指挥官 · 开源就绪度核查",
    },
    "dsh-douyin-cli": {
        "category": "AGENT PLUGIN",
        "pillar": "agent",
        "weight": 78,
        "summary": "抖音开放平台官方 CLI 的 DSH 插件 · 一键扫码授权与 7 项工具",
        "desc_1": "抖音开放平台 DSH 插件 · 扫码授权与 7 项工具",
    },
    "dsh-service-check": {
        "category": "HARNESS SDK",
        "pillar": "agent",
        "weight": 77,
        "summary": "基于运行时真实服务目录校验 DSH 插件 Host Service 调用契约",
        "desc_1": "DSH 插件宿主服务契约校验器与合规脚手架",
    },
    "dsh-token-insight": {
        "category": "TELEMETRY UI",
        "pillar": "agent",
        "weight": 76,
        "summary": "DSH 精细化 Token 用量与账单投影面板 · 分时段/分模型统计",
        "desc_1": "DSH 实时 Token 消耗洞察 · 分时段/分模型账单",
    },
    "seurat-sc": {
        "category": "SINGLE-CELL",
        "pillar": "science",
        "weight": 76,
        "summary": "面向单细胞与空间转录组学的 API 感知型 Seurat v5 分析套件",
        "desc_1": "API 感知型 Seurat v5 单细胞与空间转录组工作流",
    },
    "clusterprofiler-skill": {
        "category": "R GENOMICS",
        "pillar": "science",
        "weight": 75,
        "summary": "横跨 38 个 YuLab-SMU 生态包的可靠 R 富集分析与生信工作流",
        "desc_1": "覆盖 38 个 YuLab 生态包的可靠 R 富集与组学流",
    },
    "OpenForge-30": {
        "category": "SELF-HOSTED",
        "pillar": "edge",
        "weight": 73,
        "summary": "30 款付费 SaaS 的自托管开源平替工程集",
        "desc_1": "30 款主流付费 SaaS 的可自托管全栈开源替代集",
    },
    "sectest-atlas": {
        "category": "SEC HANDBOOK",
        "pillar": "science",
        "weight": 72,
        "summary": "基于攻击路径驱动的授权网络与服务安全测试实战图谱",
        "desc_1": "攻击路径驱动的授权网络安全测试与 MITRE 图谱",
    },
    "minimax-studio-android": {
        "category": "MOBILE AI",
        "pillar": "edge",
        "weight": 71,
        "summary": "基于 Jetpack Compose 的 MiniMax 多模态生成式 AI 原生安卓客户端",
        "desc_1": "Jetpack Compose 原生 MiniMax 多模态客户端",
    },
}

GRAPHQL_QUERY = """
query($login: String!) {
  user(login: $login) {
    id
    name
    followers { totalCount }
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
      totalPullRequestContributions
      totalIssueContributions
      totalRepositoryContributions
      restrictedContributionsCount
      contributionCalendar {
        totalContributions
        weeks { contributionDays { contributionCount date } }
      }
    }
  }
}
"""

# Page histories against the immutable commit ID, even if a branch moves mid-run.
BRANCH_PAGE = """
  totalCount
  pageInfo { hasNextPage endCursor }
  nodes {
    name
    target {
      ... on Commit {
        id
        history(first: 25, since: $since) {
          pageInfo { hasNextPage endCursor }
          nodes {
            oid committedDate messageHeadline url
            author { name email user { login } }
            committer { name email user { login } }
          }
        }
      }
    }
  }
"""

MORE_REFS = """
query($login: String!, $repo: String!, $since: GitTimestamp!, $after: String!) {
  user(login: $login) {
    repository(name: $repo) {
      isPrivate
      refs(refPrefix: "refs/heads/", first: 30, after: $after,
           orderBy: {field: ALPHABETICAL, direction: ASC}) {
""" + BRANCH_PAGE + """
      }
    }
  }
}
"""

MORE_HISTORY = """
query($id: ID!, $since: GitTimestamp!, $after: String!) {
  node(id: $id) {
    ... on Commit {
      history(first: 100, after: $after, since: $since) {
        pageInfo { hasNextPage endCursor }
        nodes {
          oid committedDate messageHeadline url
          author { name email user { login } }
          committer { name email user { login } }
        }
      }
    }
  }
}
"""


def extend_connection(first, fetch):
    page = first
    cursors = set()
    while page.get("pageInfo", {}).get("hasNextPage"):
        cursor = page["pageInfo"]["endCursor"]
        if not cursor or cursor in cursors:
            raise RuntimeError("Invalid branch/history cursor")
        cursors.add(cursor)
        page = fetch(cursor)
        first["nodes"].extend(page["nodes"])
    first["pageInfo"] = page.get("pageInfo", {})


def complete_week(repo, login, since, token):
    refs = repo["refs"]

    def next_refs(after):
        args = {"login": login, "repo": repo["name"], "after": after, "since": since}
        result = graphql_request(MORE_REFS, args, token)["data"]["user"]["repository"]
        if not result or result.get("isPrivate") is not False:
            raise RuntimeError("Repository visibility changed while reading branches")
        return result["refs"]

    extend_connection(refs, next_refs)
    if len({ref["name"] for ref in refs["nodes"]}) != refs["totalCount"]:
        raise RuntimeError("Incomplete branch list")
    histories = {}
    for ref in refs["nodes"]:
        target = ref["target"]
        node_id = target["id"]
        if node_id not in histories:
            def next_history(after):
                args = {"id": node_id, "after": after, "since": since}
                return graphql_request(MORE_HISTORY, args, token)["data"]["node"]["history"]

            history = target["history"]
            extend_connection(history, next_history)
            histories[node_id] = history
        target["history"] = histories[node_id]


REPOS_QUERY = """
query($login: String!, $after: String, $since: GitTimestamp!) {
  user(login: $login) {
    repositories(first: 20, after: $after, privacy: PUBLIC, isFork: false,
      ownerAffiliations: OWNER, orderBy: {field: PUSHED_AT, direction: DESC}) {
      totalCount
      pageInfo { hasNextPage endCursor }
      nodes {
        name description url stargazerCount forkCount pushedAt isArchived isPrivate
        primaryLanguage { name color }
        repositoryTopics(first: 6) { nodes { topic { name } } }
        languages(first: 25, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name color } }
        }
        defaultBranchRef {
          name
          target {
            ... on Commit {
              history(first: 6) {
                nodes {
                  oid committedDate messageHeadline url
                  author { name email user { login } }
                  committer { name email user { login } }
                }
              }
            }
          }
        }
        refs(refPrefix: "refs/heads/", first: 30, orderBy: {field: ALPHABETICAL, direction: ASC}) {
""" + BRANCH_PAGE + """
        }
      }
    }
  }
}
"""

BOT_TOKENS = ("[bot]", "dependabot", "renovate", "github-actions", "codecov", "snyk-bot")


def esc(text: str) -> str:
    return html.escape(str(text), quote=True)


def char_visual_width(ch: str) -> float:
    cp = ord(ch)
    if cp <= 127:
        return 1.0
    if 0x2000 <= cp <= 0x2BFF:
        return 1.25
    return 1.82


def truncate_visual(value: str, limit: float) -> str:
    clean = " ".join(str(value or "").split())
    width = 0.0
    out: list[str] = []
    for ch in clean:
        w = char_visual_width(ch)
        if width + w > limit - 1.5:
            return "".join(out).rstrip() + "…"
        out.append(ch)
        width += w
    return "".join(out)


def parse_iso_utc(ts: str) -> dt.datetime | None:
    if not ts:
        return None
    try:
        clean = ts.strip()
        if clean.endswith("Z"):
            clean = clean[:-1] + "+00:00"
        parsed = dt.datetime.fromisoformat(clean)
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=dt.timezone.utc)
        return parsed.astimezone(dt.timezone.utc)
    except ValueError:
        return None


def to_cst_str(ts: str, fmt: str = "%Y-%m-%d %H:%M") -> str:
    parsed = parse_iso_utc(ts)
    if not parsed:
        return "—"
    return parsed.astimezone(CST).strftime(fmt)


def to_cst_date(ts: str) -> str:
    return to_cst_str(ts, "%Y-%m-%d")


def infer_pillar_and_category(repo: dict[str, Any]) -> tuple[str, str]:
    name = repo.get("name", "")
    if name in CURATED_COPY:
        c = CURATED_COPY[name]
        return c["pillar"], c["category"]
    topics = [n["topic"]["name"].lower() for n in (repo.get("repositoryTopics") or {}).get("nodes", [])]
    text = f"{name} {repo.get('description', '')} {' '.join(topics)}".lower()
    if any(k in text for k in ("lean", "formal", "verify", "proof", "hallucination", "tautology", "mutation")):
        return "verify", "FORMAL VERIFY"
    if any(k in text for k in ("reverse", "disasm", "binary", "security", "mitre", "black hole", "lensing", "bioinfo", "genomics", "single-cell", "seurat", "mendelian", "cytoscape", "clusterprofiler")):
        if any(k in text for k in ("reverse", "disasm", "binary", "security", "mitre")):
            return "science", "REVERSE / SEC"
        return "science", "SCIENCE / BIO"
    if any(k in text for k in ("esp32", "openwrt", "luci", "embedded", "android", "hig", "wcag", "theme", "shader", "docker")):
        return "edge", "EDGE & UX"
    if any(k in text for k in ("dsh", "deepseek-harness", "agent", "mcp", "skill", "token")):
        return "agent", "AI AGENT"
    lang = ((repo.get("primaryLanguage") or {}).get("name") or "SYSTEMS").upper()
    return "agent", f"{lang} ENG"[:13]


def is_owner_commit(commit: dict[str, Any], login: str, owner_tokens: set[str]) -> bool:
    author = commit.get("author")
    if not author:
        return False

    a_name = (author.get("name") or "").strip()
    a_email = (author.get("email") or "").strip()
    a_login = ((author.get("user") or {}).get("login") or "").strip()

    committer = commit.get("committer") or {}
    c_name = (committer.get("name") or "").strip()
    c_login = ((committer.get("user") or {}).get("login") or "").strip()

    combined = f"{a_name} {a_email} {a_login} {c_name} {c_login}".lower()
    if any(bt in combined for bt in BOT_TOKENS):
        return False

    if a_login:
        return a_login.lower() == login.lower()

    if c_login and c_login.lower() not in (login.lower(), "web-flow"):
        return False

    ident = f"{a_name} {a_email}".lower()
    compact_ident = ident.replace(" ", "").replace("-", "").replace("_", "")
    return any(tok in ident or tok in compact_ident for tok in owner_tokens)


def extract_repo_commits(
    repo: dict[str, Any], login: str, owner_tokens: set[str]
) -> list[dict[str, Any]]:
    repo_name = repo["name"]
    default_branch_obj = repo.get("defaultBranchRef") or {}
    default_branch_name = default_branch_obj.get("name") or "main"

    branch_sources: list[tuple[str, list[dict[str, Any]]]] = []
    default_nodes = ((default_branch_obj.get("target") or {}).get("history") or {}).get("nodes") or []
    if default_nodes:
        branch_sources.append((default_branch_name, default_nodes))

    for ref in (repo.get("refs") or {}).get("nodes") or []:
        if not ref:
            continue
        b_name = ref.get("name") or default_branch_name
        nodes = ((ref.get("target") or {}).get("history") or {}).get("nodes") or []
        if nodes:
            branch_sources.append((b_name, nodes))

    by_oid: dict[str, dict[str, Any]] = {}
    for b_name, nodes in branch_sources:
        for c in nodes:
            if not c or not c.get("oid") or not c.get("committedDate"):
                continue
            if not is_owner_commit(c, login, owner_tokens):
                continue
            oid = c["oid"]
            if oid not in by_oid:
                by_oid[oid] = {
                    "oid": oid,
                    "committedDate": c["committedDate"],
                    "cst_date": to_cst_date(c["committedDate"]),
                    "cst_short": to_cst_str(c["committedDate"], "%m-%d %H:%M"),
                    "messageHeadline": " ".join((c.get("messageHeadline") or "").split()),
                    "url": c.get("url") or f"https://github.com/{login}/{repo_name}/commit/{oid}",
                    "repo": repo_name,
                    "branch": b_name,
                    "is_default_branch": b_name == default_branch_name,
                }
            elif b_name == default_branch_name and not by_oid[oid]["is_default_branch"]:
                by_oid[oid]["branch"] = default_branch_name
                by_oid[oid]["is_default_branch"] = True

    commits = list(by_oid.values())
    commits.sort(key=lambda item: item["committedDate"], reverse=True)
    return commits


def build_commission_item(repo: dict[str, Any], idx: int) -> dict[str, Any]:
    name = repo["name"]
    raw_lang = (repo.get("primaryLanguage") or {}).get("name") or "Code"
    _, category = infer_pillar_and_category(repo)
    summary = CURATED_COPY.get(name, {}).get("desc_1") or repo.get("description") or category
    return {
        "file": f"comm_{idx + 1}.svg",
        "file_t": f"comm_{idx + 1}_t.svg",
        "file_m": f"comm_{idx + 1}_m.svg",
        "code": f"{idx + 1:02d}",
        "repo": name,
        "url": repo.get("url") or f"https://github.com/cndoin/{name}",
        "category": category,
        "lang": "Lean 4" if raw_lang == "Lean" else raw_lang,
        "summary": summary,
    }


def assign_panels(items: list[dict[str, Any]]) -> None:
    # Reserve named illustrations first. New pins can use any remaining panel.
    free = set(range(1, 7)) - {STORIES[c["repo"]][0] for c in items if c["repo"] in STORIES}
    for item in items:
        if item["repo"] in STORIES:
            item["panel"], item["caption"], item["summary"] = STORIES[item["repo"]]
        else:
            item["panel"] = min(free)
            free.remove(item["panel"])
            item["caption"] = item["category"]


def graphql_request(query: str, variables: dict[str, Any], token: str) -> dict[str, Any]:
    payload = json.dumps({"query": query, "variables": variables}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "cndoin-comic",
        },
        method="POST",
    )
    data: dict[str, Any] = {}
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=40) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            break
        except urllib.error.HTTPError as exc:
            if exc.code not in (429, 500, 502, 503, 504) or attempt == 3:
                raise
            time.sleep(1.6 * (2 ** attempt))
        except (urllib.error.URLError, TimeoutError, ssl.SSLError, OSError):
            if attempt == 3:
                raise
            time.sleep(1.6 * (2 ** attempt))
    if data.get("errors"):
        raise RuntimeError(f"GitHub GraphQL errors: {data['errors']}")
    if not (data.get("data") or {}).get("node" if query == MORE_HISTORY else "user"):
        raise RuntimeError("GitHub GraphQL returned no user; refusing to replace the profile")
    return data


def fetch_github_stats(login: str, token: str) -> dict[str, Any]:
    captured = dt.datetime.now(CST)
    start = captured.date() - dt.timedelta(days=6)
    since = dt.datetime.combine(start, dt.time.min, CST).astimezone(dt.timezone.utc).isoformat()
    raw = graphql_request(GRAPHQL_QUERY, {"login": login}, token)
    raw["captured_at"] = captured.isoformat()
    user = raw["data"]["user"]
    nodes: list[dict[str, Any]] = []
    seen: set[str] = set()
    after: str | None = None
    count: int | None = None
    while True:
        page = graphql_request(
            REPOS_QUERY, {"login": login, "after": after, "since": since}, token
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
    if count is not None and len(nodes) != count:
        raise RuntimeError(f"Incomplete repository list: {len(nodes)} of {count}")
    for repo in nodes:
        if not repo["isArchived"] and repo["name"].lower() != login.lower():
            complete_week(repo, login, since, token)
    user["repositories"] = {"totalCount": count or len(nodes), "nodes": nodes}
    return raw


def select_featured_repos(
    pinned: list[dict[str, Any]],
    active_repos: list[dict[str, Any]],
    login: str,
    ref_date: dt.date,
) -> list[dict[str, Any]]:
    by_name = {r["name"].lower(): r for r in active_repos}
    chosen: list[dict[str, Any]] = []
    seen: set[str] = {login.lower()}
    pillar_counts: dict[str, int] = {}

    # Count distinct commits first, break ties by latest personal commit.
    active = sorted((r for r in active_repos if r.get("_week_count")),
                    key=lambda r: (r["_week_count"], r["_effective_ts"]), reverse=True)
    for p in [*active, *pinned]:
        key = p["name"].lower()
        if key not in seen and len(chosen) < 6:
            rich = by_name.get(key, p)
            pillar, _ = infer_pillar_and_category(rich)
            chosen.append(rich)
            seen.add(key)
            pillar_counts[pillar] = pillar_counts.get(pillar, 0) + 1

    def repo_score(r: dict[str, Any]) -> float:
        name = r["name"]
        base = float(CURATED_COPY.get(name, {}).get("weight", 64))
        stars = int(r.get("stargazerCount", 0))
        forks = int(r.get("forkCount", 0))
        recent_n = int(r.get("_recent_14d_commits", 0))
        latest_iso = r.get("_effective_cst_date") or ""
        age_bonus = 0.0
        if latest_iso:
            try:
                days_ago = max(0, (ref_date - dt.date.fromisoformat(latest_iso)).days)
                if days_ago <= 2:
                    age_bonus = 14.0
                elif days_ago <= 7:
                    age_bonus = 8.0
                elif days_ago <= 21:
                    age_bonus = 4.0
            except ValueError:
                pass
        return base + min(12.0, stars * 4.5 + forks * 2.5) + min(12.0, recent_n * 1.8) + age_bonus

    pool = [r for r in active_repos if r["name"].lower() not in seen]
    while len(chosen) < 6 and pool:
        def adjusted_score(r: dict[str, Any]) -> tuple[float, str]:
            p_cnt = pillar_counts.get(infer_pillar_and_category(r)[0], 0)
            bonus = 8.0 if p_cnt == 0 else (-16.0 * max(0, p_cnt - 1))
            return (repo_score(r) + bonus, r.get("_effective_ts") or "")

        best_repo = max(pool, key=adjusted_score)
        pool.remove(best_repo)
        pillar, _ = infer_pillar_and_category(best_repo)
        pillar_counts[pillar] = pillar_counts.get(pillar, 0) + 1
        chosen.append(best_repo)
        seen.add(best_repo["name"].lower())

    return chosen


def select_visual_commit_stream(
    all_commits: list[dict[str, Any]], limit: int = 7, max_per_repo: int = 2
) -> list[dict[str, Any]]:
    picked: list[dict[str, Any]] = []
    counts: dict[str, int] = {}
    overflow: list[dict[str, Any]] = []
    for c in all_commits:
        r = c["repo"]
        if counts.get(r, 0) < max_per_repo:
            picked.append(c)
            counts[r] = counts.get(r, 0) + 1
            if len(picked) >= limit:
                return picked
        else:
            overflow.append(c)
    for c in overflow:
        if len(picked) >= limit:
            break
        picked.append(c)
    picked.sort(key=lambda item: item["committedDate"], reverse=True)
    return picked


def parse_stats(raw: dict[str, Any], login: str) -> dict[str, Any]:
    user = raw["data"]["user"]
    profile_name = (user.get("name") or "").strip()
    owner_tokens = {login.lower(), "lindz", "dezhao"}
    if profile_name:
        clean_name = profile_name.lower()
        owner_tokens.add(clean_name)
        owner_tokens.add(clean_name.replace(" ", ""))
        for part in clean_name.split():
            if len(part) >= 3:
                owner_tokens.add(part)

    cc = user["contributionsCollection"]
    cal = cc["contributionCalendar"]
    raw_weeks = cal["weeks"]
    raw_all_days = [d for w in raw_weeks for d in w["contributionDays"]]

    calendar_total = int(cal["totalContributions"])
    calendar_commits = int(cc.get("totalCommitContributions", 0))
    total_prs = int(cc.get("totalPullRequestContributions", 0))

    repos_nodes = [r for r in user["repositories"]["nodes"] if not r.get("isPrivate")]
    active_repos = [
        dict(r)
        for r in repos_nodes
        if not r.get("isArchived") and r["name"].lower() != login.lower()
    ]

    all_commits_by_oid: dict[str, dict[str, Any]] = {}
    branch_total = 0
    cal_last_date = raw_all_days[-1]["date"] if raw_all_days else "2026-01-01"

    captured = parse_iso_utc(raw.get("captured_at", ""))
    for r in active_repos:
        b_total = int(((r.get("refs") or {}).get("totalCount")) or (1 if r.get("defaultBranchRef") else 0))
        branch_total += max(1, b_total)
        r_commits = extract_repo_commits(r, login, owner_tokens)
        if captured:
            r_commits = [c for c in r_commits if parse_iso_utc(c["committedDate"]) <= captured]
        r["_commits"] = r_commits
        for c in r_commits:
            all_commits_by_oid[c["oid"]] = c

        latest_commit = r_commits[0] if r_commits else None
        pushed_at = r.get("pushedAt") or ""
        r["_effective_ts"] = latest_commit["committedDate"] if latest_commit else pushed_at
        r["_effective_cst_date"] = to_cst_date(r["_effective_ts"]) if r["_effective_ts"] else ""
        r["_effective_cst_short"] = (
            to_cst_str(r["_effective_ts"], "%m-%d %H:%M") if r["_effective_ts"] else "—"
        )
        r["_active_branch"] = (
            latest_commit["branch"]
            if latest_commit
            else ((r.get("defaultBranchRef") or {}).get("name") or "main")
        )
        r["_latest_commit"] = latest_commit

    all_branch_commits = sorted(
        all_commits_by_oid.values(), key=lambda c: c["committedDate"], reverse=True
    )

    latest_commit_cst_date = all_branch_commits[0]["cst_date"] if all_branch_commits else cal_last_date
    # Live runs must roll over at midnight even if GitHub's calendar lags.
    today_iso = (captured.astimezone(CST).date().isoformat() if captured
                 else max(cal_last_date, latest_commit_cst_date))
    ref_date = dt.date.fromisoformat(today_iso)

    commits_by_cst_day: dict[str, int] = {}
    for c in all_branch_commits:
        d_key = c["cst_date"]
        commits_by_cst_day[d_key] = commits_by_cst_day.get(d_key, 0) + 1

    cutoff_7d = (ref_date - dt.timedelta(days=6)).isoformat()
    cutoff_14d = (ref_date - dt.timedelta(days=13)).isoformat()
    for r in active_repos:
        r["_week_count"] = sum(cutoff_7d <= c["cst_date"] <= today_iso for c in r["_commits"])
        r["_today_count"] = sum(c["cst_date"] == today_iso for c in r["_commits"])
        r["_recent_14d_commits"] = sum(
            1 for c in r["_commits"] if c["cst_date"] >= cutoff_14d
        )
        r["_is_hot"] = bool(r["_effective_cst_date"] and r["_effective_cst_date"] >= cutoff_7d)

    active_repos.sort(key=lambda r: r.get("_effective_ts") or "", reverse=True)

    reconciled_weeks: list[dict[str, Any]] = []
    unmerged_delta = 0
    existing_dates: set[str] = set()
    for w in raw_weeks:
        new_days = []
        for d in w.get("contributionDays", []):
            d_iso = d["date"]
            existing_dates.add(d_iso)
            cal_c = int(d.get("contributionCount", 0))
            br_c = commits_by_cst_day.get(d_iso, 0)
            eff_c = max(cal_c, br_c)
            unmerged_delta += eff_c - cal_c
            new_days.append({
                "date": d_iso,
                "calendarCount": cal_c,
                "branchCommitCount": br_c,
                "contributionCount": eff_c,
            })
        reconciled_weeks.append({"contributionDays": new_days})

    if today_iso not in existing_dates and reconciled_weeks:
        br_today = commits_by_cst_day.get(today_iso, 0)
        if br_today > 0:
            unmerged_delta += br_today
            today_wd_sun0 = (ref_date.weekday() + 1) % 7
            if today_wd_sun0 == 0 or len(reconciled_weeks[-1]["contributionDays"]) >= 7:
                reconciled_weeks.append({"contributionDays": []})
            reconciled_weeks[-1]["contributionDays"].append({
                "date": today_iso,
                "calendarCount": 0,
                "branchCommitCount": br_today,
                "contributionCount": br_today,
            })

    all_days = [d for w in reconciled_weeks for d in w["contributionDays"]]
    effective_total_contribs = calendar_total + unmerged_delta
    effective_total_commits = calendar_commits + unmerged_delta
    peak_day = max((int(d["contributionCount"]) for d in all_days), default=0)

    recent_weeks = reconciled_weeks[-16:]
    recent_days = [d for w in recent_weeks for d in w["contributionDays"]]
    active_days = sum(1 for d in recent_days if d["contributionCount"] > 0)
    recent_contributions = sum(int(d["contributionCount"]) for d in recent_days)
    last_7d_ops = sum(int(d["contributionCount"]) for d in all_days[-7:])
    weekly_totals = [
        sum(int(d["contributionCount"]) for d in w.get("contributionDays", []))
        for w in recent_weeks
    ]

    streak = 0
    for idx, d in enumerate(reversed(all_days)):
        if d["contributionCount"] > 0:
            streak += 1
        elif idx == 0:
            continue
        else:
            break

    orig_public_repos = len(active_repos)
    raw_repo_total = int(user["repositories"]["totalCount"])
    total_stars = sum(int(r.get("stargazerCount", 0)) for r in repos_nodes)

    lang_sizes: dict[str, int] = {}
    for r in active_repos:
        for edge in (r.get("languages") or {}).get("edges", []):
            raw_ln = edge["node"]["name"]
            lname = "Lean 4" if raw_ln == "Lean" else raw_ln
            lang_sizes[lname] = lang_sizes.get(lname, 0) + int(edge["size"])

    total_bytes = sum(lang_sizes.values()) or 1
    sorted_langs = sorted(lang_sizes.items(), key=lambda kv: kv[1], reverse=True)
    top5 = sorted_langs[:5]
    other_bytes = sum(v for _, v in sorted_langs[5:])
    lang_breakdown: list[tuple[str, float, str]] = []
    for lname, sz in top5:
        pct = round(sz * 100.0 / total_bytes, 1)
        lang_breakdown.append((lname, pct, LANG_COLORS.get(lname, "#94A3B8")))
    if other_bytes > 0:
        other_pct = max(0.1, round(100.0 - sum(p for _, p, _ in lang_breakdown), 1))
        lang_breakdown.append(("Other", other_pct, "#FB7185"))

    pillar_counts: dict[str, int] = {"agent": 0, "verify": 0, "science": 0, "edge": 0}
    for r in active_repos:
        p_key, _ = infer_pillar_and_category(r)
        pillar_counts[p_key] = pillar_counts.get(p_key, 0) + 1

    pinned = [
        r
        for r in (user.get("pinnedItems", {}).get("nodes") or [])
        if r and r.get("name") and not r.get("isArchived") and r.get("isPrivate") is False
    ]
    chosen_featured = select_featured_repos(pinned, active_repos, login, ref_date)
    commissions = [build_commission_item(r, i) for i, r in enumerate(chosen_featured)]

    assign_panels(commissions)
    shortcuts = [r for r in chosen_featured if r.get("_week_count")][:3]
    side_repos = active_repos[:8]
    visual_commits = select_visual_commit_stream(all_branch_commits, limit=7, max_per_repo=2)
    detail_commits = all_branch_commits[:15]

    if all_branch_commits:
        latest_signal_cst = to_cst_str(all_branch_commits[0]["committedDate"], "%Y-%m-%d %H:%M CST")
    elif active_repos and active_repos[0].get("pushedAt"):
        latest_signal_cst = to_cst_str(active_repos[0]["pushedAt"], "%Y-%m-%d %H:%M CST")
    else:
        latest_signal_cst = f"{today_iso} CST"

    return {
        "calendar_contributions": calendar_total,
        "calendar_commits": calendar_commits,
        "total_contributions": effective_total_contribs,
        "total_commits": effective_total_commits,
        "total_prs": total_prs,
        "unmerged_delta": unmerged_delta,
        "recent_contributions": recent_contributions,
        "weekly_totals": weekly_totals,
        "last_7d_ops": last_7d_ops,
        "streak": streak,
        "recent_commits": detail_commits,
        "visual_commits": visual_commits,
        "total_discovered_commits": len(all_branch_commits),
        "active_days": active_days,
        "peak_day": peak_day,
        "original_repos": orig_public_repos if orig_public_repos > 0 else raw_repo_total,
        "raw_public_repos": raw_repo_total,
        "total_branches": branch_total,
        "total_stars": total_stars,
        "recent_weeks": recent_weeks,
        "today_iso": today_iso,
        "today_count": commits_by_cst_day.get(today_iso, 0),
        "today_repos": sum(r["_today_count"] > 0 for r in active_repos),
        "week_count": sum(n for day, n in commits_by_cst_day.items() if cutoff_7d <= day <= today_iso),
        "shortcuts": shortcuts,
        "languages": lang_breakdown,
        "lang_count": len(lang_sizes),
        "pillar_counts": pillar_counts,
        "commissions": commissions,
        "side_repos": side_repos,
        "pinned_count": len(pinned),
        "latest_signal_cst": latest_signal_cst,
    }


def load_hero_art_b64() -> str:
    if not HERO_ART_PATH.exists():
        raise FileNotFoundError(f"Missing {HERO_ART_PATH}")
    return base64.b64encode(HERO_ART_PATH.read_bytes()).decode("ascii")


# A page is 824 units wide in print, two 408-unit panels plus a gutter.
# Phone and tablet use individually scaled single-column panels.
INK = "#261829"
PAPER = "#fff9e9"
LEMON = "#ffda37"
MINT = "#64e2d3"
SKY = "#85dcff"
PINK = "#ffacb8"
FONT = "Arial, 'PingFang SC', 'Microsoft YaHei', 'Noto Sans CJK SC', sans-serif"
STORIES = {
    "CortexDB": (1, "把记忆收进盒子", "为 AI 助手保存、检索和更新记忆"),
    "erdos-1108-certs": (2, "这一题，再想想！", "用 Lean 4 核验 Erdős #1108 的阶段性结果"),
    "re-perception": (3, "镜头拉近一点", "识别文件格式，分析二进制文件与 APK"),
    "routerdock": (4, "灯塔收到信号了", "用 ESP32 触控屏查看 OpenWrt 路由器状态"),
    "seekfleet": (5, "纸船小队，出发！", "编排多个 AI 助手，跟踪各自的任务进度"),
    "med-biostat-skill": (6, "日落前的最后一张图", "临床统计工具，复核生存分析结果"),
}


def label(x, y, value, size, weight=700, *, anchor="start", color=INK, width=None):
    """Keep arbitrary repository/commit text inside the available column."""
    value = " ".join(str(value).split())
    if width:
        used = 0
        for i, ch in enumerate(value):
            if ch in "il.,:;!'| ":
                em = .32
            elif ch in "MWmw@%":
                em = .94
            elif ch.isascii():
                em = .72 if ch.isupper() else .61
            else:
                em = 1.04
            used += size * em
            if used > width:
                value = value[:max(0, i - 2)].rstrip() + "…"
                break
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
            f'font-weight="{weight}" text-anchor="{anchor}">{esc(value)}</text>')


def box(x, y, w, h, color, stroke=0):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}" '
            f'stroke="{INK}" stroke-width="{stroke}"/>')


def page(variant, w, h, title, layers, paper=PAPER):
    width = {"desktop": w, "tablet": 1220, "mobile": 680}[variant]
    return "\n".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'width="{width}" height="{round(width*h/w, 2)}" viewBox="0 0 {w} {h}" '
        f'font-family="{FONT}" role="img">',
        f'<title>{esc(title)}</title>',
        '<defs><pattern id="tone" patternUnits="userSpaceOnUse" width="8" height="8">'
        f'<circle cx="2" cy="2" r="1.45" fill="{INK}" opacity=".22"/>'
        f'<circle cx="6" cy="6" r="1.45" fill="{INK}" opacity=".22"/></pattern></defs>',
        box(0, 0, w, h, paper), *layers, box(2, 2, w-4, h-4, "none", 4), "</svg>\n"
    ])


def art(data, w, h):
    return (f'<image width="{w}" height="{h}" preserveAspectRatio="xMidYMid slice" '
            f'xlink:href="data:image/jpeg;base64,{data}"/>')


def build_hero_svg(stats, hero_b64, variant="desktop"):
    small = variant == "mobile"
    w, h = (414, 138) if small else (824, 275)
    return page(variant, w, h, "CNDOIN · 海边的创作日记", [art(hero_b64, w, h)])


def chapter(variant, number, title, aside, tint):
    small = variant == "mobile"
    w, h = (414, 56) if small else (824, 64)
    x = 205 if small else 300
    return page(variant, w, h, title, [
        box(x, 0, w-x, h, "url(#tone)"),
        f'<path d="M0 0H85L60 {h}H0Z" fill="{INK}"/>',
        f'<path d="M{x} 0h10l-25 {h}h-10z" fill="{INK}"/>',
        label(34, h/2+9, number, 27, 900, anchor="middle", color=PAPER),
        label(88 if small else 104, h/2+9, title, 22 if small else 29, 900),
        f'<path d="M{w-188} 10H{w-13}V{h-10}H{w-199}Z" fill="{PAPER}" stroke="{INK}" stroke-width="2.5"/>',
        label(w-102, h/2+6, aside, 16, anchor="middle"),
    ], tint)


def build_commissions_header_svg(variant="desktop"):
    return chapter(variant, "01", "项目连载", "近 7 天提交优先", LEMON)


def build_signals_header_svg(stats, variant="desktop"):
    commits = stats["recent_commits"]
    aside = "提交 " + commits[0]["cst_short"] if commits else "最近的公开活动"
    return chapter(variant, "02", "创作手记", aside, MINT)


def build_commission_svg(item, variant="desktop"):
    tablet = variant == "tablet"
    w, h = (740, 190) if tablet else (408, 278)
    iw, ih = (354, h) if tablet else (w, 178)
    x, y = (iw+18, 36) if tablet else (16, ih+28)
    title = item["repo"]
    n = item["panel"]
    tint = [LEMON, MINT, PINK, SKY, LEMON, PINK][n-1]
    data = base64.b64encode((ROOT / "assets" / "manga" / f"{n}.jpg").read_bytes()).decode("ascii")
    layers = [art(data, iw, ih)]
    if tablet:
        layers.append(box(iw-2, 0, 4, h, INK))
    else:
        layers.append(box(0, ih-2, w, 4, INK))
    # Place a small caption opposite the focal point of each illustration.
    right = n in (1, 3, 5)
    tx = iw-73 if right else 10
    layers += [
        box(tx+3, 13, 61, 28, INK),
        box(tx, 10, 61, 28, tint, 2.5),
        label(tx+30, 30, "#" + item["code"], 19, 900, anchor="middle"),
        label(x, y, item["caption"], 17, 800, width=w-x-137),
        label(w-16, y, item["lang"], 15, anchor="end", width=112),
        label(x, y+(44 if tablet else 31), title, 26, 900, width=w-x-58),
        label(x, y+(83 if tablet else 56), item["summary"], 15, 500, width=w-x-14),
    ]
    ay = y+(35 if tablet else 22)
    layers.append(f'<g transform="translate({w-31} {ay})"><circle r="15" fill="{tint}" '
                  f'stroke="{INK}" stroke-width="2.5"/><path d="M-6 6L6 -6M-5 -6H6V5" '
                  f'fill="none" stroke="{INK}" stroke-width="3"/></g>')
    if tablet:
        layers.append(label(x, h-24, item["category"], 15, color="#694353"))
    return page(variant, w, h, title + " · " + item["summary"], layers)


def band(w, title, sub, color):
    return [box(0, 0, w, 46, color), box(0, 0, 42, 46, "url(#tone)"),
            box(0, 44, w, 3, INK),
            label(19, 31, title, 20, 900),
            label(w-17, 30, sub, 15, anchor="end", width=w-182)]


def build_telemetry_svg(stats, variant="desktop"):
    w = 548 if variant == "tablet" else 408
    layers = band(w, "这 16 周", f'活跃 {stats["active_days"]} 天', LEMON)
    pitch = (w-58)/16
    weeks = stats["recent_weeks"]
    peak = max((d["contributionCount"] for week in weeks for d in week["contributionDays"]), default=0)
    shades = ["#efe6d6", "#a7ebde", "#26bfae", "#137675", INK]
    for row, day in enumerate("日一二三四五六"):
        if row in (1, 3, 5):
            layers.append(label(15, 75+row*19, day, 13))
    for col, week in enumerate(weeks):
        for day in week["contributionDays"]:
            row = (dt.date.fromisoformat(day["date"]).weekday()+1) % 7
            count = day["contributionCount"]
            level = min(4, math.ceil(4 * math.sqrt(count/max(peak, 1))))
            layers.append(f'<g><title>{esc(day["date"])} · {count}</title>'
                          + box(round(41+pitch*col, 1), 60+19*row, round(pitch-4, 1), 15, shades[level])
                          + '</g>')
    layers.append(label(17, 218, f'{stats["recent_contributions"]:,} 次活动', 18))
    layers.append(label(w-163, 217, "少", 14))
    for i, shade in enumerate(shades):
        layers.append(box(w-140+20*i, 204, 16, 14, shade))
    layers += [label(w-36, 217, "多", 14), box(16, 233, w-32, 2, INK)]
    for i, (name, percent, _) in enumerate(stats["languages"][:6]):
        x, y = 17 + i % 2 * (w // 2), 253 + (i // 2) * 20
        layers.append(label(x, y, name, 14, width=w//2-92))
        layers.append(label(x+w//2-36, y, f"{percent:g}%", 14, anchor="end"))
    return page(variant, w, 303, "近期贡献与代码语言", layers)


def build_loadout_svg(stats, variant="desktop"):
    w = 548 if variant == "tablet" else 408
    layers = band(w, "我的工作台", f'{stats["original_repos"]} 个公开项目', PINK)
    for i, (key, title, tint) in enumerate([
        ("agent", "AI 助手与记忆", LEMON), ("verify", "数学证明与软件验证", MINT),
        ("science", "逆向工程与科学计算", SKY), ("edge", "嵌入式硬件与界面设计", PINK)
    ]):
        y = 78+i*42
        count = stats["pillar_counts"][key]
        layers += [box(20, y-17, 20, 20, tint, 2),
                   label(54, y, title, 17), label(w-21, y, f"{count} 个", 16, anchor="end")]
    layers.append(box(16, 233, w-32, 2, INK))
    for i, (title, key) in enumerate([("近一年活动", "total_contributions"),
                                     ("近七天活动", "last_7d_ops"), ("连续活跃", "streak")]):
        x = w*(1+2*i)/6
        value = f'{stats[key]:,}' + (" 天" if key == "streak" else "")
        layers += [label(x, 264, value, 22, 900, anchor="middle"),
                   label(x, 287, title, 14, anchor="middle")]
    return page(variant, w, 303, "项目方向与个人活动", layers)


def build_activity_svg(stats, kind, variant="desktop"):
    repos = kind == "repos"
    rows = stats.get("side_repos" if repos else "visual_commits", [])[:7]
    w = 600 if variant == "tablet" else 408
    title = "最近在做" if repos else "提交摘录"
    layers = band(w, title, "北京时间", SKY if repos else LEMON)
    if not rows:
        layers.append(label(20, 90, "暂无可见公开活动", 18))
    for i, row in enumerate(rows):
        y = 75+62*i
        if repos:
            name, stamp = row["name"], row["_effective_cst_short"]
            detail = (CURATED_COPY.get(name) or {}).get("summary") or row.get("description") or "—"
        else:
            name, stamp = row["repo"], row["cst_short"]
            detail = row["messageHeadline"]
        if i:
            layers.append(box(16, y-29, w-32, 1, "#c5b8ac"))
        layers += [label(17, y, name, 18, width=w-150),
                   label(w-16, y, stamp, 15, anchor="end", color="#714357"),
                   label(17, y+23, detail, 15, 500, width=w-34)]
    return page(variant, w, 54+62*max(1, len(rows)), title, layers)


def build_footer_svg(stats, variant="desktop"):
    small = variant == "mobile"
    w = 414 if small else 824
    x = w/2
    return page(variant, w, 84, "未完待续", [
        box(0, 0, w, 84, "url(#tone)"),
        f'<g transform="translate({x-123} 55)"><path d="M-48 30L-43 -37L-21 -19Q0 -23 21 -19L43 -37L48 30Z" fill="{INK}"/>'
        f'<circle cx="-19" r="9" fill="{LEMON}"/><circle cx="19" r="9" fill="{LEMON}"/>'
        f'<path d="M-17 -6v12M21 -6v12" stroke="{INK}" stroke-width="4"/>'
        '<path d="M-3 11l3 3 3-3" stroke="white" fill="none" stroke-width="2"/></g>',
        f'<path d="M{x-55} 11H{x+155}q24 0 24 24v14q0 24 -24 24H{x-55}q-23 0 -23 -23'
        f'l-20 -13 21 2Q{x-77} 11 {x-55} 11Z" fill="{PAPER}" stroke="{INK}" stroke-width="3"/>',
        label(x+51, 51, "未完待续，下回见！", 23, 900, anchor="middle"),
    ], LEMON)


THEATER = ROOT / "assets" / "theater"
PREMIERE = dt.date(2026, 12, 30)


@functools.lru_cache(maxsize=1)
def scene_catalog():
    with (THEATER / "scenes.tsv").open(encoding="utf-8", newline="") as stream:
        rows = tuple(csv.DictReader(stream, delimiter="\t"))
    for n, row in enumerate(rows, 1):
        if row["number"] != f"{n:03d}" or not row["source"].startswith("https://"):
            raise ValueError(f"Invalid scene {n}")
    if len(rows) != 368 or len({r["sha256"] for r in rows}) != len(rows):
        raise ValueError("Expected 368 distinct stills")
    return rows


def daily_story(day):
    """Use the same local date as the commit counter, including across leap years."""
    catalog = scene_catalog()
    offset = (dt.date.fromisoformat(day) - PREMIERE).days
    return catalog[offset % len(catalog)]


def scene_image(story):
    # Only embed the local JPEG payload, never external markup, scripts or URLs.
    path = THEATER / "stills" / (story["number"] + ".svg")
    image = ET.parse(path).find("{http://www.w3.org/2000/svg}image")
    prefix = "data:image/jpeg;base64,"
    href = image.attrib["{http://www.w3.org/1999/xlink}href"]
    if not href.startswith(prefix):
        raise ValueError(f"Expected an embedded still in {path}")
    encoded = href[len(prefix):]
    raw = base64.b64decode(encoded, validate=True)
    if not raw.startswith(b"\xff\xd8\xff") or hashlib.sha256(raw).hexdigest() != story["sha256"]:
        raise ValueError(f"Invalid JPEG or digest in {path}")
    return encoded, int(image.attrib["width"]), int(image.attrib["height"])


def build_today_svg(stats, variant):
    small = variant == "mobile"
    w, h = (414, 120) if small else (824, 112)
    split = 195 if small else 356
    count = stats["today_count"]
    today = stats["today_iso"]
    latest = stats["recent_commits"][0]["cst_short"][-5:] if count else "—"
    x = split + (w-split)/2
    title = f'{today} · 今日公开提交 {count} 次'
    size = (50 if small else 62) if count < 1000 else (37 if small else 48)
    layers = [
        box(0, 0, split, h, LEMON), box(0, 0, split, h, "url(#tone)"),
        box(split-2, 0, 4, h, INK),
        label(split/2, 28, "今日公开提交", 19 if small else 21, 900, anchor="middle"),
        label(split/2, 89, f"{count} 次", size, 900, anchor="middle"),
        label(x, 28, today[5:] + " · 北京时间", 16, anchor="middle"),
        label(x, 62, f'今日 {stats["today_repos"]} 个项目', 18, anchor="middle") if small else
        label(x, 63, f'今日 {stats["today_repos"]} 个项目   ·   最近提交 {latest}', 22, anchor="middle"),
        label(x, 94, f'近 7 天提交 {stats["week_count"]} 次', 17, anchor="middle"),
    ]
    return page(variant, w, h, title, layers)


def build_theater_svg(stats, variant):
    day = stats["today_iso"]
    story = daily_story(day)
    data, iw, ih = scene_image(story)
    small = variant == "mobile"
    w, h = (414, 444) if small else (824, 254)
    panel = w if small else 316
    top, bottom = (51, 292) if small else (0, h)
    scale = min((panel-36)/iw, (bottom-top-28)/ih)
    pw, ph = round(iw*scale), round(ih*scale)
    x, y = (panel-pw)//2, top+(bottom-top-ph)//2
    left = 0 if small else panel
    center = (w+left)//2
    tint = [MINT, PINK, SKY, LEMON][(int(story["number"])-1) % 4]
    text_y = 324 if small else 98
    title = f'第 {story["number"]} 话 · {story["series"]}'
    layers = [
        box(0, top, panel, bottom-top, tint),
        box(0, top, panel, bottom-top, "url(#tone)"),
        box(x+2, y+3, pw+5, ph+5, INK),
        box(x-3, y-3, pw+6, ph+6, INK),
        f'<image x="{x}" y="{y}" width="{pw}" height="{ph}" '
        f'preserveAspectRatio="xMidYMid meet" xlink:href="data:image/jpeg;base64,{data}"/>',
        box(left, 0, w-left, 51, LEMON),
        box(left, 48, w-left, 4, INK),
        box(left, 0, 168, 50, INK),
        label(left+84, 34, "每日名场面", 23, 900, anchor="middle", color=PAPER),
        label(w-18, 33, f'{day[5:].replace("-", " / ")}   第 {story["number"]} 话', 18, anchor="end"),
        label(center, text_y, story["series"], 20 if small else 23, 900, anchor="middle", color="#8b2044"),
        label(center, text_y+(38 if small else 54), story["setup"], 21 if small else 25, 600, anchor="middle"),
        label(center, text_y+(86 if small else 111), story["punch"], 24 if small else 30, 900, anchor="middle"),
    ]
    layers.append(box(0, bottom-2, w, 4, INK) if small else box(panel-2, 0, 4, h, INK))
    return page(variant, w, h, title + " · " + story["setup"] + " / " + story["punch"], layers)


def asset_url(login: str, filename: str) -> str:
    digest = hashlib.sha256((ASSETS_DIR / filename).read_bytes()).hexdigest()[:8]
    return f"https://raw.githubusercontent.com/{login}/{login}/main/assets/starlight/{filename}?v={digest}"


def picture_tag(login: str, desktop_file: str, tablet_file: str, mobile_file: str, alt: str, indent: str = "") -> str:
    """Emit GitHub-sanitized 3-breakpoint <picture> with intrinsic SVG sizing (zero fixed-px islands)."""
    u_m = asset_url(login, mobile_file)
    u_t = asset_url(login, tablet_file)
    u_d = asset_url(login, desktop_file)
    return (
        f'{indent}<picture>\n'
        f'{indent}  <source media="(max-width: 640px)" srcset="{u_m}" />\n'
        f'{indent}  <source media="(max-width: 1220px)" srcset="{u_t}" />\n'
        f'{indent}  <img src="{u_d}" alt="{esc(alt)}" />\n'
        f'{indent}</picture>'
    )


def build_readme(stats: dict[str, Any], login: str) -> str:
    today_pic = picture_tag(login, "today.svg", "today_t.svg", "today_m.svg",
                            f'{stats["today_iso"]} 北京时间 · 今日公开提交 {stats["today_count"]} 次')
    story = daily_story(stats["today_iso"])
    theater_pic = picture_tag(login, "theater.svg", "theater_t.svg", "theater_m.svg",
                              f'每日名场面 · {story["series"]} · 原创吐槽：{story["setup"]} / {story["punch"]}')
    index = f"https://github.com/{login}/{login}/tree/main/assets/theater"
    links = "　·　".join(
        f'<a href="{esc(r["url"])}"><b>{esc(r["name"])}</b>（{r["_week_count"]} 次）</a>'
        for r in stats["shortcuts"]
    )
    shortcuts = f'<p align="center">近 7 天提交最多　{links}</p>' if links else ""
    hero_pic = picture_tag(login, "hero.svg", "hero_t.svg", "hero_m.svg", "CNDOIN — DeZhao 的海边创作日记")
    tel_pic = picture_tag(login, "telemetry.svg", "telemetry_t.svg", "telemetry_m.svg", "CNDOIN — 近 16 周贡献与常用语言", "  ")
    load_pic = picture_tag(login, "loadout.svg", "loadout_t.svg", "loadout_m.svg", "CNDOIN — 公开项目方向与活动统计", "  ")
    comm_hdr_pic = picture_tag(login, "commissions_header.svg", "commissions_header_t.svg", "commissions_header_m.svg", "第一章 · 项目连载，点击画面打开仓库")
    sig_hdr_pic = picture_tag(login, "signals_header.svg", "signals_header_t.svg", "signals_header_m.svg", "第二章 · 创作手记")
    repos_pic = picture_tag(login, "activity_repos.svg", "activity_repos_t.svg", "activity_repos_m.svg", "最近活跃公开仓库", "    ")
    commits_pic = picture_tag(login, "activity_commits.svg", "activity_commits_t.svg", "activity_commits_m.svg", "多分支提交摘录", "    ")
    footer_pic = picture_tag(login, "footer.svg", "footer_t.svg", "footer_m.svg", "CNDOIN — 未完待续，下回见！")

    comm_blocks = []
    for c in stats["commissions"]:
        pic = picture_tag(login, c["file"], c["file_t"], c["file_m"], c["repo"] + " · " + c["summary"], "    ")
        comm_blocks.append(f'  <a href="{esc(c["url"])}">\n{pic}\n  </a>')
    comm_links = "\n".join(comm_blocks)

    def md_text(value: str) -> str:
        return (
            esc(value)
            .replace("|", "&#124;")
            .replace("`", "&#96;")
            .replace("[", "&#91;")
            .replace("]", "&#93;")
            .replace("*", "&#42;")
            .replace("_", "&#95;")
        )

    commit_rows = "\n".join(
        f'| `{c.get("cst_short") or to_cst_str(c["committedDate"], "%m-%d %H:%M")}` '
        f'| [**{md_text(c["repo"])}**](https://github.com/{login}/{esc(c["repo"])}) · `{md_text(c.get("branch") or "main")}` '
        f'| [`{c["oid"][:7]}`]({c["url"]}) '
        f'| {md_text(truncate_visual(c["messageHeadline"], 78))} |'
        for c in stats["recent_commits"]
    ) or "| `—` | 暂无可见提交 | `—` | — |"

    repo_rows = "\n".join(
        f'| `{r.get("_effective_cst_short") or to_cst_str(r.get("pushedAt") or "", "%m-%d %H:%M")}` '
        f'| [**{md_text(r["name"])}**]({r["url"]}) '
        f'| `{md_text(r.get("_active_branch") or "main")}` '
        f'| `{md_text(((r.get("primaryLanguage") or {}).get("name")) or "Code")}` '
        f'| {md_text(truncate_visual((CURATED_COPY.get(r["name"]) or {}).get("summary") or r.get("description") or "Open source", 56))} |'
        for r in stats["side_repos"]
    ) or "| `—` | 暂无公开仓库活动 | `—` | `—` | — |"

    return f'''<div align="center">

<p align="center">
{hero_pic}
</p>

<p align="center">
{today_pic}
</p>

{shortcuts}

<p align="center">
{comm_hdr_pic}
</p>

<p align="center">
{comm_links}
</p>

<p align="center">
{sig_hdr_pic}
</p>

<p align="center">
{tel_pic}
{load_pic}
</p>

<p align="center">
  <a href="https://github.com/{login}?tab=repositories">
{repos_pic}
  </a>
  <a href="https://github.com/{login}">
{commits_pic}
  </a>
</p>

<details>
<summary>翻看附录 · 提交记录与仓库直达链接（北京时间）</summary>

<br />

近一年约 {stats["total_commits"]:,} 次提交 · 单日最高 {stats["peak_day"]:,} 次活动 · {stats["total_branches"]:,} 个公开分支

| 时间 (CST) | 仓库 · 分支 | SHA | 提交说明 |
| :--- | :--- | :--- | :--- |
{commit_rows}

<br />

| 最近活跃 (CST) | 仓库 | 活跃分支 | 语言 | 项目简介 |
| :--- | :--- | :--- | :--- | :--- |
{repo_rows}

<br />

<sub>北京时间零点换日，每 5 分钟计划检查一次。今日和近 7 天按提交时间统计本人在公开、未归档、非 Fork 项目各分支上的提交，排除本主页和机器人，按 SHA 去重，含可识别的未绑定作者。近 7 天包括今天，项目按次数降序，同数时最近提交优先。16 周活动量另取贡献日历和采集到的每日提交数中的较大值。<a href="https://github.com/{login}/{login}/actions/workflows/update-profile.yml">查看更新记录</a></sub>

</details>

<br />

<p align="center">
{theater_pic}
<br />
<sub>配文为原创吐槽，画面归原权利人所有。　<a href="{esc(story['source'])}">本期图源</a>　·　<a href="{index}">查看 368 期目录</a></sub>
</p>

<p align="center">
{footer_pic}
</p>

</div>
'''


def write_if_changed(path: Path, content: str) -> bool:
    if path.exists() and path.read_text(encoding="utf-8") == content:
        return False
    path.write_text(content, encoding="utf-8")
    return True


def render_all_svg_assets(stats: dict[str, Any], hero_b64: str) -> dict[str, str]:
    """Generate the complete 3-breakpoint (Desktop / Tablet / Mobile) SVG suite."""
    outputs: dict[str, str] = {}
    for suffix, variant in (("", "desktop"), ("_t", "tablet"), ("_m", "mobile")):
        outputs[f"today{suffix}.svg"] = build_today_svg(stats, variant)
        outputs[f"theater{suffix}.svg"] = build_theater_svg(stats, variant)
        outputs[f"hero{suffix}.svg"] = build_hero_svg(stats, hero_b64, variant)
        outputs[f"telemetry{suffix}.svg"] = build_telemetry_svg(stats, variant)
        outputs[f"loadout{suffix}.svg"] = build_loadout_svg(stats, variant)
        outputs[f"commissions_header{suffix}.svg"] = build_commissions_header_svg(variant)
        outputs[f"signals_header{suffix}.svg"] = build_signals_header_svg(stats, variant)
        outputs[f"activity_repos{suffix}.svg"] = build_activity_svg(stats, "repos", variant)
        outputs[f"activity_commits{suffix}.svg"] = build_activity_svg(stats, "commits", variant)
        outputs[f"footer{suffix}.svg"] = build_footer_svg(stats, variant)

    for item in stats["commissions"]:
        outputs[item["file"]] = build_commission_svg(item, "desktop")
        outputs[item["file_t"]] = build_commission_svg(item, "tablet")
        outputs[item["file_m"]] = build_commission_svg(item, "mobile")

    return outputs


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

    svg_outputs = render_all_svg_assets(stats, hero_b64)

    changed_files: list[str] = []
    for fname, svg_content in svg_outputs.items():
        if write_if_changed(ASSETS_DIR / fname, svg_content):
            changed_files.append(fname)

    readme_content = build_readme(stats, args.login)
    if write_if_changed(README_PATH, readme_content):
        changed_files.append("README.md")

    old_dossier = ASSETS_DIR / "dossier.svg"
    if old_dossier.exists():
        old_dossier.unlink()

    names = [c["repo"] for c in stats["commissions"]]
    print(
        f"Synced comic profile (3-breakpoint suite, {len(svg_outputs)} SVGs): "
        f"total_ops={stats['total_contributions']} "
        f"(cal={stats['calendar_contributions']} + branch_delta={stats['unmerged_delta']}), "
        f"commits={stats['total_commits']}, 16w={stats['recent_contributions']}, "
        f"7d={stats['last_7d_ops']}, repos={stats['original_repos']}, "
        f"signal='{stats['latest_signal_cst']}', changed={len(changed_files)}, "
        f"commissions={names}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
