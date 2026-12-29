#!/usr/bin/env python3
"""
Celestial Observatory // Starlight Archive — Zero-maintenance, deterministic,
multi-branch real-time GitHub profile generator for github.com/cndoin.

Design & Engineering Highlights:
- Multi-branch commit discovery across all active branches (refs/heads/*),
  capturing research/*, feature/*, release/*, and fix/* branches in real time.
- Smart owner attribution across linked GitHub commits AND unlinked local git
  author configs in owner-created repositories while filtering out bots.
- Reconciled UTC+8 (CST) contribution calendar & 7-day rolling velocity so
  unmerged active branch commits light up today's heatmap immediately.
- Pure deterministic output (zero useless hourly git commits when idle) +
  content-hash cache busting for instant GitHub Camo & Fastly refresh.
- Pixel-aligned 820px Bento Grid (820px banners / 2 x 410px padded half-cards)
  eliminating zig-zag misalignment across Repo view, Profile view, and Mobile.
"""

from __future__ import annotations

import argparse
import base64
import datetime as dt
import hashlib
import html
import json
import os
import ssl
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

CST = dt.timezone(dt.timedelta(hours=8), name="CST")

FONT_SANS = (
    "'Inter', 'Segoe UI', -apple-system, BlinkMacSystemFont, 'Helvetica Neue', "
    "'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', sans-serif"
)
FONT_MONO = (
    "'JetBrains Mono', 'Cascadia Code', 'SFMono-Regular', Consolas, "
    "'Liberation Mono', Menlo, monospace"
)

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

CARD_STYLES = [
    {"rank": "EX", "badge_bg": "#39C5BB", "badge_fg": "#041214", "accent": "#39C5BB", "glow": "#67E8F9"},
    {"rank": "EX", "badge_bg": "#A78BFA", "badge_fg": "#100720", "accent": "#C4B5FD", "glow": "#A78BFA"},
    {"rank": "S+", "badge_bg": "#38BDF8", "badge_fg": "#04131D", "accent": "#67E8F9", "glow": "#38BDF8"},
    {"rank": "S+", "badge_bg": "#FF8EC4", "badge_fg": "#1F0714", "accent": "#FF8EC4", "glow": "#FFB3D9"},
    {"rank": "S",  "badge_bg": "#FDE68A", "badge_fg": "#1C1504", "accent": "#FDE68A", "glow": "#FCD34D"},
    {"rank": "S",  "badge_bg": "#FB7185", "badge_fg": "#1F060C", "accent": "#FDA4AF", "glow": "#FB7185"},
]

# Handcrafted bilingual architectural summaries & flagship weights across portfolio
CURATED_COPY: dict[str, dict[str, Any]] = {
    "erdos-1108-certs": {
        "category": "FORMAL PROOF",
        "pillar": "verify",
        "weight": 98,
        "summary": "Erdős #1108 形式化证明与确定性计算搜索证书",
        "desc_1": "Erdős #1108 Lean 4 形式化证明与谱界证书",
        "desc_2": "Lean 4 tactic proofs · sieve & radical certs",
        "tags": ["LEAN 4", "ERDOS #1108", "FORMAL CERT"],
    },
    "CortexDB": {
        "category": "AI MEMORY",
        "pillar": "agent",
        "weight": 99,
        "summary": "确定性 MCP 记忆引擎 · 双时态因果图扩散与 0.74ms 求解器",
        "desc_1": "确定性 AI 记忆引擎 · 双时态失效与因果图扩散",
        "desc_2": "0.74ms CSR solver · local ONNX · MCP native",
        "tags": ["MCP ENGINE", "0.74ms CSR", "CAUSAL GRAPH"],
    },
    "re-perception": {
        "category": "REVERSE ENG",
        "pillar": "science",
        "weight": 96,
        "summary": "零依赖 AI 全平台逆向工程工具箱 · 38 个子命令",
        "desc_1": "AI 全平台逆向工程套件 · 识别/反汇编/符号还原",
        "desc_2": "38 subcommands · zero deps · pure Python stdlib",
        "tags": ["38 SUBCMDS", "ZERO DEPS", "BINARY/APK"],
    },
    "seekfleet": {
        "category": "AGENT FLEET",
        "pillar": "agent",
        "weight": 93,
        "summary": "跨平台多 Agent 编队控制面 · MCP 策略守卫与局域网面板",
        "desc_1": "跨平台 AI Agent 编队控制面 · 策略守卫与编排",
        "desc_2": "MCP fleet control · LAN dashboard · metrics",
        "tags": ["FLEET CTRL", "MULTI-AGENT", "MCP"],
    },
    "photon-ring": {
        "category": "ASTROPHYSICS",
        "pillar": "science",
        "weight": 92,
        "summary": "纯标准库广义相对论黑洞引力透镜与测地线光线追踪",
        "desc_1": "广义相对论黑洞引力透镜 · 纯标准库与 WebGL",
        "desc_2": "Geodesic ray tracing · published constants",
        "tags": ["BLACK HOLE", "WEBGL", "STDLIB"],
    },
    "routerdock": {
        "category": "EMBEDDED HW",
        "pillar": "edge",
        "weight": 91,
        "summary": "OpenWrt 触控优先 ESP32 伴侣屏 · 实时指标与节点测速",
        "desc_1": "OpenWrt 触控 ESP32 硬件伴侣 · 流量与节点控制",
        "desc_2": "LovyanGFX touch HUD · OpenClash · probe",
        "tags": ["ESP32 HUD", "OPENWRT", "LOVYANGFX"],
    },
    "touchstone": {
        "category": "ANTI-HALLUC",
        "pillar": "verify",
        "weight": 89,
        "summary": "反幻觉工程套件 · 可执行核查、证据账本与稳定性闸门",
        "desc_1": "反幻觉工程套件 · 可执行核查与可溯源证据闸门",
        "desc_2": "Executable verification · evidence ledger",
        "tags": ["EVIDENCE", "LEDGER", "VERIFY GATE"],
    },
    "loupe": {
        "category": "DESIGN AUDIT",
        "pillar": "edge",
        "weight": 88,
        "summary": "AI 循证设计审查放大镜 · Apple HIG / M3 / Fluent / WCAG",
        "desc_1": "给设计用的循证放大镜 · 多规范量化审查与溯源",
        "desc_2": "Apple HIG · Material 3 · Fluent · WCAG 2.1",
        "tags": ["HIG / M3", "WCAG AUDIT", "DSH PLUGIN"],
    },
    "mr-agent-skills": {
        "category": "BIOSTAT / MR",
        "pillar": "science",
        "weight": 87,
        "summary": "可复核孟德尔随机化与 GWAS 因果推断多语种 Agent 套件",
        "desc_1": "可审计孟德尔随机化工作流 · GWAS 因果推断",
        "desc_2": "Reviewable Mendelian randomization toolkit",
        "tags": ["GWAS / MR", "CAUSAL BIO", "AGENT SKILL"],
    },
    "vacuity": {
        "category": "STATIC VERIFY",
        "pillar": "verify",
        "weight": 86,
        "summary": "空洞测试猎手 · AST 永真断言静态检测与作用域变异测试",
        "desc_1": "揪出永真无效测试 · AST 重言式与作用域变异测试",
        "desc_2": "Static tautology AST & scoped mutation CI",
        "tags": ["AST CHECK", "MUTATION", "TEST GUARD"],
    },
    "dsh-lean4": {
        "category": "FORMAL IDE",
        "pillar": "verify",
        "weight": 85,
        "summary": "DeepSeek Harness × Lean 4 常驻 LSP 与证明目标实时监控",
        "desc_1": "DeepSeek Harness × Lean 4 形式化验证工作台",
        "desc_2": "Resident Lean LSP · tactic goals · Lake HUD",
        "tags": ["LEAN 4 LSP", "TACTIC HUD", "DSH PLUGIN"],
    },
    "dsh-custom-theme": {
        "category": "SHADER & UI",
        "pillar": "edge",
        "weight": 84,
        "summary": "DSH 全能视觉引擎 · WebGL 着色器、菲涅尔液态玻璃与 42 预设",
        "desc_1": "DSH 视觉引擎 · 菲涅尔液态玻璃与 WebGL 着色器",
        "desc_2": "42 presets · WCAG guard · shader wallpapers",
        "tags": ["WEBGL", "LIQUID GLASS", "42 THEMES"],
    },
    "dsh-agent-meeting": {
        "category": "MULTI-AGENT",
        "pillar": "agent",
        "weight": 83,
        "summary": "独立子 Agent 主持式圆桌议事厅与可溯源纪要生成插件",
        "desc_1": "多子 Agent 主持式圆桌研讨与引文纪要指挥中心",
        "desc_2": "Moderated subagent council · cited summary",
        "tags": ["SUBAGENTS", "COUNCIL", "DSH PLUGIN"],
    },
    "med-biostat-skill": {
        "category": "BIOINFORMATICS",
        "pillar": "science",
        "weight": 85,
        "summary": "循证医学与生物统计引擎 · 涵盖单细胞/WGCNA/因果推断等 41 法",
        "desc_1": "循证医学与生信研究引擎 · 内置 41 种统计算法",
        "desc_2": "Single-cell · WGCNA · causal & meta-analysis",
        "tags": ["41 METHODS", "SINGLE-CELL", "BIOSTAT"],
    },
    "packwrt": {
        "category": "OPENWRT SDK",
        "pillar": "edge",
        "weight": 82,
        "summary": "零依赖 OpenWrt 软件包脚手架、静态校验与自动化构建工具",
        "desc_1": "零依赖 OpenWrt 软件包工程脚手架、校验与构建套件",
        "desc_2": "Zero-dep OpenWrt Makefile/APK validator & builder",
        "tags": ["OPENWRT", "ZERO DEPS", "PACKAGING"],
    },
    "luci-app-fluxora": {
        "category": "NETWORK HUD",
        "pillar": "edge",
        "weight": 81,
        "summary": "Fluxora 流光 · 轻量持久化 OpenWrt LuCI 广域网流量观测台",
        "desc_1": "Fluxora 流光 · 轻量持久化 OpenWrt WAN 流量观测台",
        "desc_2": "ARM & x86 LuCI observatory · EN / 中文 / 日本語",
        "tags": ["LUCI APP", "WAN TRAFFIC", "ARM / X86"],
    },
    "cytoscape-agent-skill": {
        "category": "BIO NETWORK",
        "pillar": "science",
        "weight": 80,
        "summary": "通过 CyREST / Commands API / MCP 驱动 Cytoscape 网络拓扑引擎",
        "desc_1": "AI 驱动 Cytoscape Desktop 生物网络拓扑分析引擎",
        "desc_2": "CyREST · Commands API · MCP bridge for Cytoscape",
        "tags": ["CYTOSCAPE", "MCP BRIDGE", "BIO GRAPH"],
    },
    "gitpilot": {
        "category": "RELEASE OPS",
        "pillar": "agent",
        "weight": 79,
        "summary": "可核验 GitHub 发版指挥官 · 提交审计、开源就绪检查与自动发布",
        "desc_1": "AI 驱动 GitHub 发版指挥官 · 开源就绪度核查与发布",
        "desc_2": "Verifiable commits · release readiness gates · CLI",
        "tags": ["RELEASE OPS", "GIT AUDIT", "AUTOMATION"],
    },
    "dsh-douyin-cli": {
        "category": "AGENT PLUGIN",
        "pillar": "agent",
        "weight": 78,
        "summary": "抖音开放平台官方 CLI 的 DSH 插件 · 一键扫码授权与 7 项工具",
        "desc_1": "抖音开放平台 DSH 插件 · 扫码授权面板与 7 项工具",
        "desc_2": "7 Agent tools · QR auth UI · live execution monitor",
        "tags": ["DOUYIN API", "7 TOOLS", "DSH PLUGIN"],
    },
    "dsh-service-check": {
        "category": "HARNESS SDK",
        "pillar": "agent",
        "weight": 77,
        "summary": "基于运行时真实服务目录校验 DSH 插件 Host Service 调用契约",
        "desc_1": "DSH 插件宿主服务契约静态校验器与合规脚手架生成器",
        "desc_2": "Host service catalog verifier & bundle scaffolder",
        "tags": ["CONTRACT CHECK", "CORDIS", "DSH SDK"],
    },
    "dsh-token-insight": {
        "category": "TELEMETRY UI",
        "pillar": "agent",
        "weight": 76,
        "summary": "DSH 精细化 Token 用量与账单投影面板 · 分时段/分模型统计",
        "desc_1": "DSH 实时 Token 消耗洞察 · 分时段/分模型账单对齐",
        "desc_2": "Hourly/7d/30d token telemetry & billing projection",
        "tags": ["TOKEN METER", "ANALYTICS", "DSH PANEL"],
    },
    "seurat-sc": {
        "category": "SINGLE-CELL",
        "pillar": "science",
        "weight": 76,
        "summary": "面向单细胞与空间转录组学的 API 感知型 Seurat v5 分析套件",
        "desc_1": "API 感知型 Seurat v5 单细胞与空间转录组学工作流",
        "desc_2": "Seurat v5 single-cell & spatial transcriptomics",
        "tags": ["SEURAT V5", "SPATIAL OMICS", "BIO SKILL"],
    },
    "clusterprofiler-skill": {
        "category": "R GENOMICS",
        "pillar": "science",
        "weight": 75,
        "summary": "横跨 38 个 YuLab-SMU 生态包的可靠 R 富集分析与生信工作流",
        "desc_1": "覆盖 38 个 YuLab 生态包的可靠 R 富集与组学工作流",
        "desc_2": "38 YuLab-SMU R bioinformatics packages · enrichment",
        "tags": ["R / YULAB", "38 PACKAGES", "OMICS"],
    },
    "OpenForge-30": {
        "category": "SELF-HOSTED",
        "pillar": "edge",
        "weight": 73,
        "summary": "30 款付费 SaaS 的自托管开源平替工程集",
        "desc_1": "30 款主流付费 SaaS 的可自托管全栈开源替代方案",
        "desc_2": "30 self-hosted full-stack open-source tools",
        "tags": ["FULL-STACK", "DOCKER", "OPEN SOURCE"],
    },
    "sectest-atlas": {
        "category": "SEC HANDBOOK",
        "pillar": "science",
        "weight": 72,
        "summary": "基于攻击路径驱动的授权网络与服务安全测试实战图谱",
        "desc_1": "攻击路径驱动的授权网络安全测试与 MITRE 实战图谱",
        "desc_2": "Attack-path security testing handbook · MITRE ATT&CK",
        "tags": ["MITRE ATT&CK", "SECURITY", "ATLAS"],
    },
    "minimax-studio-android": {
        "category": "MOBILE AI",
        "pillar": "edge",
        "weight": 71,
        "summary": "基于 Jetpack Compose 的 MiniMax 多模态生成式 AI 原生安卓客户端",
        "desc_1": "Jetpack Compose 原生 MiniMax 多模态 AI 移动客户端",
        "desc_2": "Kotlin · Jetpack Compose · multimodal AI studio",
        "tags": ["KOTLIN", "COMPOSE", "MULTIMODAL"],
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

REPOS_QUERY = """
query($login: String!, $after: String) {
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
        refs(refPrefix: "refs/heads/", first: 10, orderBy: {field: TAG_COMMIT_DATE, direction: DESC}) {
          totalCount
          nodes {
            name
            target {
              ... on Commit {
                history(first: 8) {
                  nodes {
                    oid committedDate messageHeadline url
                    author { name email user { login } }
                    committer { name email user { login } }
                  }
                }
              }
            }
          }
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
    """Truncate cleanly by visual width BEFORE XML/HTML escaping."""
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


def wrap_two_lines(text: str, max_w1: float = 39.0, max_w2: float = 45.0) -> tuple[str, str]:
    clean = " ".join((text or "Open-source engineering project on GitHub.").split())
    line1: list[str] = []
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
        if last_sp > len(s1) * 0.45:
            idx -= len(s1) - last_sp
            s1 = s1[:last_sp]
    s1 = s1.strip()

    rest = clean[idx:].strip()
    if not rest:
        return s1, "Open-source architecture · auto-synced live"

    # Prefer word-boundary truncation on line 2 for Latin words
    s2 = truncate_visual(rest, max_w2)
    if s2.endswith("…") and " " in s2[:-1]:
        raw_cut = s2[:-1]
        if raw_cut and ord(raw_cut[-1]) < 128 and len(rest) > len(raw_cut):
            last_sp = raw_cut.rfind(" ")
            if last_sp > len(raw_cut) * 0.62:
                s2 = raw_cut[:last_sp].rstrip(" ,;:-") + "…"
    return s1, s2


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
    """Accurately attribute commits authored by the owner across linked & local git configs."""
    author = commit.get("author")
    if not author:
        # Backwards compatibility for legacy minimal test fixtures without author block
        return True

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

    # Unlinked local git email (author.user is None):
    # Reject if committed by a different linked GitHub user (excluding GitHub web-flow).
    if c_login and c_login.lower() not in (login.lower(), "web-flow"):
        return False

    ident = f"{a_name} {a_email}".lower()
    compact_ident = ident.replace(" ", "").replace("-", "").replace("_", "")
    return any(tok in ident or tok in compact_ident for tok in owner_tokens)


def extract_repo_commits(
    repo: dict[str, Any], login: str, owner_tokens: set[str]
) -> list[dict[str, Any]]:
    """Collect and deduplicate owner commits across defaultBranchRef and all active branches."""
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
                # Prefer canonical default branch label if commit has already been merged
                by_oid[oid]["branch"] = default_branch_name
                by_oid[oid]["is_default_branch"] = True

    commits = list(by_oid.values())
    commits.sort(key=lambda item: item["committedDate"], reverse=True)
    return commits


def build_commission_item(repo: dict[str, Any], idx: int) -> dict[str, Any]:
    style = CARD_STYLES[idx % len(CARD_STYLES)]
    name = repo["name"]
    raw_lang = (repo.get("primaryLanguage") or {}).get("name") or "Code"
    lang = "Lean 4" if raw_lang == "Lean" else raw_lang
    stars = int(repo.get("stargazerCount", 0))
    forks = int(repo.get("forkCount", 0))
    curated = CURATED_COPY.get(name)
    _, category = infer_pillar_and_category(repo)

    if curated:
        desc_1 = curated["desc_1"]
        desc_2 = curated["desc_2"]
        tags = list(curated["tags"])
    else:
        desc_1, desc_2 = wrap_two_lines(repo.get("description") or "")
        raw_topics = [
            n["topic"]["name"].upper().replace("-", " ")
            for n in (repo.get("repositoryTopics") or {}).get("nodes", [])
            if n and n.get("topic")
        ]
        short_topics = [t for t in raw_topics if len(t) <= 13 and t != lang.upper()]
        tags = (short_topics + [t[:12].rstrip() for t in raw_topics if t not in short_topics])[:3]
        if not tags:
            tags = [lang.upper(), "OPEN SOURCE", "VERIFIED"]

    latest_ts = repo.get("_effective_ts") or repo.get("pushedAt") or ""
    active_mmdd = to_cst_str(latest_ts, "%m-%d") if latest_ts else ""
    active_branch = repo.get("_active_branch") or ""

    return {
        "file": f"comm_{idx + 1}.svg",
        "code": f"0{idx + 1}",
        "rank": style["rank"],
        "badge_bg": style["badge_bg"],
        "badge_fg": style["badge_fg"],
        "accent": style["accent"],
        "glow": style["glow"],
        "repo": name,
        "url": repo.get("url") or f"https://github.com/cndoin/{name}",
        "category": category,
        "lang": lang,
        "lang_color": LANG_COLORS.get(lang, LANG_COLORS.get(raw_lang, "#39C5BB")),
        "stars": stars,
        "forks": forks,
        "desc_1": desc_1,
        "desc_2": desc_2,
        "tags": tags[:3],
        "active_mmdd": active_mmdd,
        "active_branch": active_branch,
        "is_hot": bool(repo.get("_is_hot")),
    }


def graphql_request(query: str, variables: dict[str, Any], token: str) -> dict[str, Any]:
    payload = json.dumps({"query": query, "variables": variables}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "cndoin-starlight-observatory",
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
    if not (data.get("data") or {}).get("user"):
        raise RuntimeError("GitHub GraphQL returned no user; refusing to replace the profile")
    return data


def fetch_github_stats(login: str, token: str) -> dict[str, Any]:
    raw = graphql_request(GRAPHQL_QUERY, {"login": login}, token)
    user = raw["data"]["user"]
    nodes: list[dict[str, Any]] = []
    seen: set[str] = set()
    after: str | None = None
    count: int | None = None
    while True:
        page = graphql_request(
            REPOS_QUERY, {"login": login, "after": after}, token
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
    user["repositories"] = {"totalCount": count or len(nodes), "nodes": nodes}
    return raw


def select_featured_repos(
    pinned: list[dict[str, Any]],
    active_repos: list[dict[str, Any]],
    login: str,
    ref_date: dt.date,
) -> list[dict[str, Any]]:
    """Select 6 flagship repositories: explicit GitHub pins first, then domain-balanced live scoring."""
    by_name = {r["name"].lower(): r for r in active_repos}
    chosen: list[dict[str, Any]] = []
    seen: set[str] = {login.lower()}
    pillar_counts: dict[str, int] = {}

    for p in pinned:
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
        latest_iso = (r.get("_effective_cst_date") or "")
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
        # Encourage full 4-pillar representation while preventing any pillar >2 cards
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
    """Keep the 7-row visual commit stream fresh AND diverse so one burst doesn't hide sibling repos."""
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

    # Extract multi-branch owner commits across all active public non-fork repos
    all_commits_by_oid: dict[str, dict[str, Any]] = {}
    branch_total = 0

    # Determine reference "today" in CST deterministically from calendar + commits
    cal_last_date = raw_all_days[-1]["date"] if raw_all_days else "2026-01-01"

    for r in active_repos:
        b_total = int(((r.get("refs") or {}).get("totalCount")) or (1 if r.get("defaultBranchRef") else 0))
        branch_total += max(1, b_total)
        r_commits = extract_repo_commits(r, login, owner_tokens)
        r["_commits"] = r_commits
        for c in r_commits:
            all_commits_by_oid[c["oid"]] = c

        latest_commit = r_commits[0] if r_commits else None
        pushed_at = r.get("pushedAt") or ""
        # Prefer verified owner commit timestamp so bot branch pushes (e.g. dependabot)
        # never falsely bump a repository ahead of real authored engineering work.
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
    today_iso = max(cal_last_date, latest_commit_cst_date)
    ref_date = dt.date.fromisoformat(today_iso)

    # Count branch commits per CST date for reconciliation with GitHub contributionCalendar
    commits_by_cst_day: dict[str, int] = {}
    for c in all_branch_commits:
        d_key = c["cst_date"]
        commits_by_cst_day[d_key] = commits_by_cst_day.get(d_key, 0) + 1

    # Annotate per-repo 14-day commit momentum & hotness
    cutoff_7d = (ref_date - dt.timedelta(days=6)).isoformat()
    cutoff_14d = (ref_date - dt.timedelta(days=13)).isoformat()
    for r in active_repos:
        r["_recent_14d_commits"] = sum(
            1 for c in r["_commits"] if c["cst_date"] >= cutoff_14d
        )
        r["_is_hot"] = bool(r["_effective_cst_date"] and r["_effective_cst_date"] >= cutoff_7d)

    active_repos.sort(key=lambda r: r.get("_effective_ts") or "", reverse=True)

    # Reconcile calendar weeks (never undercount active feature/research branch days!)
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

    # If a brand-new CST day just rolled over in commits before calendar rolled over, append it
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

    # Compute current active streak (allowing today=0 if yesterday was active)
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

    # Language spectrum by byte volume across active original repos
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

    # Domain counts for dynamic Starlight Grimoire
    pillar_Counts: dict[str, int] = {"agent": 0, "verify": 0, "science": 0, "edge": 0}
    for r in active_repos:
        p_key, _ = infer_pillar_and_category(r)
        pillar_Counts[p_key] = pillar_Counts.get(p_key, 0) + 1

    pinned = [
        r
        for r in (user.get("pinnedItems", {}).get("nodes") or [])
        if r and r.get("name") and not r.get("isArchived") and r.get("isPrivate") is False
    ]
    chosen_featured = select_featured_repos(pinned, active_repos, login, ref_date)
    commissions = [build_commission_item(r, i) for i, r in enumerate(chosen_featured)]

    side_repos = active_repos[:8]
    visual_commits = select_visual_commit_stream(all_branch_commits, limit=7, max_per_repo=2)
    detail_commits = all_branch_commits[:15]

    # Deterministic latest signal timestamp (CST) from verified owner commits first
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
        "languages": lang_breakdown,
        "lang_count": len(lang_sizes),
        "pillar_counts": pillar_Counts,
        "commissions": commissions,
        "side_repos": side_repos,
        "pinned_count": len(pinned),
        "latest_signal_cst": latest_signal_cst,
    }


def load_hero_art_b64() -> str:
    if not HERO_ART_PATH.exists():
        raise FileNotFoundError(f"Missing {HERO_ART_PATH}")
    return base64.b64encode(HERO_ART_PATH.read_bytes()).decode("ascii")


def corner_reticles(x: float, y: float, w: float, h: float, color: str, op: float = 0.42) -> str:
    """Delicate astronomical HUD corner ticks inside a card."""
    pad = 10
    arm = 7
    x0, y0 = x + pad, y + pad
    x1, y1 = x + w - pad, y + h - pad
    return (
        f'<g stroke="{color}" stroke-opacity="{op}" stroke-width="1.2" fill="none" stroke-linecap="round">'
        f'<path d="M{x0},{y0 + arm} V{y0} H{x0 + arm}"/>'
        f'<path d="M{x1 - arm},{y0} H{x1} V{y0 + arm}"/>'
        f'<path d="M{x0},{y1 - arm} V{y1} H{x0 + arm}"/>'
        f'<path d="M{x1 - arm},{y1} H{x1} V{y1 - arm}"/>'
        f"</g>"
    )


def starfield_dots(seed: int, w: int, h: int, count: int = 14) -> str:
    """Deterministic subtle starlight dust so obsidian glass feels deep and celestial."""
    els: list[str] = []
    palette = ("#67E8F9", "#C4B5FD", "#FF9ED2", "#FDE68A", "#E2E8F0")
    for i in range(count):
        hx = ((seed * 131 + i * 197 + 43) % (w - 36)) + 18
        hy = ((seed * 89 + i * 149 + 29) % (h - 28)) + 14
        r = 0.7 + ((i * 37 + seed) % 4) * 0.25
        op = 0.10 + ((i * 23) % 5) * 0.045
        col = palette[(i + seed) % len(palette)]
        if i < 2:
            dur = 3.4 + (i + seed % 3) * 0.9
            els.append(
                f'<circle cx="{hx}" cy="{hy}" r="{r:.2f}" fill="{col}" opacity="{op:.2f}">'
                f'<animate attributeName="opacity" values="{op:.2f};{min(0.65, op * 2.8):.2f};{op:.2f}" dur="{dur:.1f}s" repeatCount="indefinite"/>'
                f"</circle>"
            )
        else:
            els.append(f'<circle cx="{hx}" cy="{hy}" r="{r:.2f}" fill="{col}" opacity="{op:.2f}"/>')
    return "".join(els)


def build_hero_svg(stats: dict[str, Any], hero_b64: str) -> str:
    """820x384 Astral Observatory Hero — razor-sharp typography, rotating astrolabe, 4 live HUD modules."""
    total_ops = f"{stats['total_contributions']:,}"
    commits_sub = f"{stats['total_commits']:,} COMMITS"
    pulse_16w = f"{stats['recent_contributions']:,}"
    active_sub = f"{stats['active_days']}D ACTIVE"
    repos_n = stats["original_repos"]
    branches_sub = f"{stats['total_branches']} BRANCHES"
    peak_n = stats["peak_day"]
    vel_7d = f"7D +{stats['last_7d_ops']} OPS"

    motes = [
        (488, 336, 2.3, "#67E8F9", "6.8s", "-1.2s"),
        (535, 352, 1.9, "#FF8EC4", "7.8s", "-3.5s"),
        (586, 320, 2.5, "#39C5BB", "6.2s", "-0.8s"),
        (648, 348, 2.1, "#FDE68A", "7.4s", "-4.1s"),
        (718, 326, 2.4, "#C4B5FD", "6.9s", "-2.3s"),
        (774, 340, 2.0, "#FF8EC4", "8.2s", "-5.0s"),
    ]
    mote_els = [
        f'<circle cx="{x}" cy="{y}" r="{r}" fill="{col}" filter="url(#heroSoftGlow)" opacity="0">'
        f'<animate attributeName="cy" values="{y};{y - 165};{y - 260}" dur="{dur}" begin="{beg}" repeatCount="indefinite"/>'
        f'<animate attributeName="cx" values="{x};{x + 14};{x - 8}" dur="{dur}" begin="{beg}" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values="0;0.88;0.52;0" dur="{dur}" begin="{beg}" repeatCount="indefinite"/>'
        f"</circle>"
        for x, y, r, col, dur, beg in motes
    ]

    petals = [
        (536, -10, "9.8s", "-2.0s", "0.72"),
        (688, -14, "11.4s", "-5.5s", "0.66"),
        (780, -8,  "10.5s", "-1.2s", "0.60"),
    ]
    petal_els = [
        f'<g opacity="{op}">'
        f'<path d="M 0,0 C 4,-5 10,-4 10,1 C 10,5 4,7 0,3 C -3,5 -6,2 0,0 Z" fill="#FF9ED2">'
        f'<animateTransform attributeName="transform" type="translate" values="{px},{py}; {px - 38},{py + 195}; {px - 72},{py + 402}" dur="{dur}" begin="{beg}" repeatCount="indefinite"/>'
        f"</path></g>"
        for px, py, dur, beg, op in petals
    ]

    art_el = (
        f'<image href="data:image/jpeg;base64,{hero_b64}" x="0" y="0" width="820" height="384" preserveAspectRatio="xMaxYMid slice"/>'
        if hero_b64
        else ""
    )

    hud_cards = [
        (0,   "1Y IMPACT",  total_ops,   commits_sub,  "#39C5BB", "#67E8F9"),
        (117, "16W PULSE",  pulse_16w,   active_sub,   "#38BDF8", "#A5F3FC"),
        (234, "PORTFOLIO",  str(repos_n), branches_sub, "#C4B5FD", "#DDD6FE"),
        (351, "PEAK BURST", str(peak_n), vel_7d,       "#FF8EC4", "#FDE68A"),
    ]
    hud_els = []
    for hx, label, big_val, sub_val, stroke_col, val_col in hud_cards:
        hud_els.append(
            f'<g transform="translate({hx}, 0)">'
            f'<rect width="109" height="76" rx="11" fill="#0A1120" fill-opacity="0.86" stroke="{stroke_col}" stroke-opacity="0.44" stroke-width="1"/>'
            f'<rect x="12" y="0" width="34" height="2" rx="1" fill="{stroke_col}" opacity="0.85"/>'
            f'<text x="13" y="20" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" fill="#94A3B8" letter-spacing="0.8">{esc(label)}</text>'
            f'<text x="13" y="47" font-family="{FONT_MONO}" font-size="22" font-weight="800" fill="{val_col}">{esc(big_val)}</text>'
            f'<text x="13" y="64" font-family="{FONT_MONO}" font-size="9.2" font-weight="600" fill="{stroke_col}" opacity="0.92">{esc(sub_val)}</text>'
            f"</g>"
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="820" height="384" viewBox="0 0 820 384" role="img" aria-label="Cndoin — Starlight Observatory Developer Profile">
  <title>CNDOIN // CELESTIAL OBSERVATORY</title>
  <defs>
    <clipPath id="heroClip"><rect width="820" height="384" rx="18"/></clipPath>
    <linearGradient id="heroScrim" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#060A14" stop-opacity="0.98"/>
      <stop offset="42%" stop-color="#080E1C" stop-opacity="0.94"/>
      <stop offset="61%" stop-color="#080E1C" stop-opacity="0.52"/>
      <stop offset="78%" stop-color="#080E1C" stop-opacity="0.10"/>
      <stop offset="100%" stop-color="#080E1C" stop-opacity="0.04"/>
    </linearGradient>
    <linearGradient id="heroVignette" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#060A14" stop-opacity="0.18"/>
      <stop offset="72%" stop-color="#060A14" stop-opacity="0.06"/>
      <stop offset="100%" stop-color="#060A14" stop-opacity="0.78"/>
    </linearGradient>
    <linearGradient id="heroPrism" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#39C5BB"/>
      <stop offset="38%" stop-color="#67E8F9"/>
      <stop offset="72%" stop-color="#C4B5FD"/>
      <stop offset="100%" stop-color="#FF8EC4"/>
    </linearGradient>
    <linearGradient id="heroRim" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#67E8F9" stop-opacity="0.52"/>
      <stop offset="48%" stop-color="#1E2D4A" stop-opacity="0.45"/>
      <stop offset="100%" stop-color="#FF8EC4" stop-opacity="0.42"/>
    </linearGradient>
    <linearGradient id="wordmarkFill" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#FFFFFF"/>
      <stop offset="52%" stop-color="#ECFEFF"/>
      <stop offset="100%" stop-color="#7DD3FC">
        <animate attributeName="stop-color" values="#7DD3FC;#C4B5FD;#FF9ED2;#7DD3FC" dur="9s" repeatCount="indefinite"/>
      </stop>
    </linearGradient>
    <filter id="heroSoftGlow" x="-60%" y="-60%" width="220%" height="220%">
      <feGaussianBlur stdDeviation="2.4" result="blur"/>
      <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <filter id="auraOnly" x="-25%" y="-50%" width="150%" height="200%">
      <feGaussianBlur stdDeviation="9"/>
    </filter>
  </defs>

  <g clip-path="url(#heroClip)">
    <rect width="820" height="384" fill="#060A14"/>
    {art_el}
    <rect width="820" height="384" fill="url(#heroScrim)"/>
    <rect width="820" height="384" fill="url(#heroVignette)"/>

    <!-- Slowly Rotating Celestial Astrolabe Ring -->
    <g transform="translate(632, 190)" opacity="0.75">
      <circle r="172" fill="none" stroke="#67E8F9" stroke-opacity="0.14" stroke-width="1"/>
      <g>
        <animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="84s" repeatCount="indefinite"/>
        <circle r="196" fill="none" stroke="#C4B5FD" stroke-opacity="0.16" stroke-width="1" stroke-dasharray="4 10 18 10"/>
        <circle cx="0" cy="-196" r="2.4" fill="#67E8F9" opacity="0.7"/>
        <circle cx="196" cy="0" r="2.2" fill="#FF8EC4" opacity="0.6"/>
        <circle cx="0" cy="196" r="2.4" fill="#C4B5FD" opacity="0.7"/>
      </g>
    </g>

    {''.join(mote_els)}
    {''.join(petal_els)}

    <!-- Luminous Cyan Butterfly -->
    <g transform="translate(474, 74)" opacity="0.92">
      <g filter="url(#heroSoftGlow)">
        <animateTransform attributeName="transform" type="translate" values="0,0; 12,-13; -4,-21; 8,-7; 0,0" dur="8.4s" repeatCount="indefinite"/>
        <path d="M 0,0 C -11,-12 -20,-6 -13,3 C -17,8 -10,13 0,4 Z" fill="#39C5BB" opacity="0.86">
          <animateTransform attributeName="transform" type="scale" values="1,1; 0.32,1; 1,1" dur="0.95s" repeatCount="indefinite"/>
        </path>
        <path d="M 0,0 C 11,-12 20,-6 13,3 C 17,8 10,13 0,4 Z" fill="#A5F3FC" opacity="0.92">
          <animateTransform attributeName="transform" type="scale" values="1,1; 0.32,1; 1,1" dur="0.95s" repeatCount="indefinite"/>
        </path>
        <circle cx="0" cy="1" r="1.3" fill="#FFFFFF"/>
      </g>
    </g>

    <!-- Top Observatory Status Bar -->
    <g transform="translate(34, 26)">
      <rect width="174" height="26" rx="13" fill="#39C5BB" fill-opacity="0.15" stroke="#39C5BB" stroke-opacity="0.58"/>
      <circle cx="15" cy="13" r="3.8" fill="#39C5BB">
        <animate attributeName="opacity" values="1;0.28;1" dur="2.1s" repeatCount="indefinite"/>
      </circle>
      <text x="27" y="17" font-family="{FONT_MONO}" font-size="10.8" font-weight="800" fill="#A5F3FC" letter-spacing="0.8">OBSERVATORY · LIVE</text>

      <rect x="184" y="0" width="154" height="26" rx="13" fill="#0E172B" fill-opacity="0.86" stroke="#283A5E"/>
      <text x="261" y="17" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.8" font-weight="700" fill="#E2E8F0" letter-spacing="0.7">DEZHAO · LINDZ</text>

      <rect x="348" y="0" width="92" height="26" rx="13" fill="#0E172B" fill-opacity="0.78" stroke="#283A5E"/>
      <text x="394" y="17" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" fill="#C4B5FD" letter-spacing="0.6">UTC+8 · CN</text>
    </g>

    <!-- Crisp Display Wordmark (Soft Aura Underneath, Unblurred Sharp Glyphs On Top) -->
    <g transform="translate(34, 84)">
      <text x="2" y="0" font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="#FF8EC4" letter-spacing="2.3">✦ STARLIGHT ARCHIVE // ASTRAL DOSSIER</text>
      <text x="0" y="58" font-family="{FONT_SANS}" font-size="60" font-weight="900" fill="#39C5BB" opacity="0.26" filter="url(#auraOnly)" letter-spacing="3.5">CNDOIN</text>
      <text x="0" y="58" font-family="{FONT_SANS}" font-size="60" font-weight="900" fill="url(#wordmarkFill)" letter-spacing="3.5">CNDOIN</text>
      <rect x="282" y="24" width="56" height="22" rx="6" fill="#C4B5FD" fill-opacity="0.16" stroke="#C4B5FD" stroke-opacity="0.5"/>
      <text x="310" y="39" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.5" font-weight="800" fill="#DDD6FE" letter-spacing="0.8">LV.EX</text>
      <text x="2" y="83" font-family="{FONT_MONO}" font-size="11.8" font-weight="700" fill="#67E8F9" letter-spacing="1.05">AI AGENT INFRA · LEAN 4 PROOF · REVERSE ENG · COSMOS</text>
    </g>

    <!-- Frosted Glass Manifesto Card -->
    <g transform="translate(34, 190)">
      <rect width="460" height="62" rx="11" fill="#0B1324" fill-opacity="0.82" stroke="#243656"/>
      <rect x="0" y="9" width="3.5" height="44" rx="1.75" fill="url(#heroPrism)"/>
      <text x="17" y="26" font-family="{FONT_SANS}" font-size="14" font-weight="700" fill="#F8FAFC" letter-spacing="0.4">「技術は誰の手にも届くために」</text>
      <text x="236" y="25.5" font-family="{FONT_MONO}" font-size="10" font-weight="600" fill="#C4B5FD" opacity="0.88">// ENGINEERING MANIFESTO</text>
      <text x="17" y="47" font-family="{FONT_MONO}" font-size="11.2" fill="#94A3B8">Technology is never out of reach — built with rigor for everyone.</text>
    </g>

    <!-- 4 Precision Live Telemetry Modules -->
    <g transform="translate(34, 272)">
      {''.join(hud_els)}
    </g>

    {corner_reticles(0, 0, 820, 384, "#67E8F9", 0.35)}
    <rect x="0" y="0" width="820" height="3" fill="url(#heroPrism)"/>
    <rect x="0.75" y="0.75" width="818.5" height="382.5" rx="18" fill="none" stroke="url(#heroRim)" stroke-width="1.5"/>
  </g>
</svg>
'''


def build_telemetry_svg(stats: dict[str, Any]) -> str:
    """410x336 padded Bento card (inner 406x328): 16-week reconciled heatmap with axes & today pulse + language spectrum."""
    weeks = stats["recent_weeks"]
    today_iso = stats.get("today_iso", "")
    cell_size = 15
    cell_gap = 6
    step = cell_size + cell_gap  # 21px -> 16 cols = 330px
    start_x = 46
    start_y = 74

    month_names = ("", "JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC")
    month_els: list[str] = []
    last_month = -1
    last_label_x = -999
    cells: list[str] = []

    for w_idx, w in enumerate(weeks):
        days = w.get("contributionDays", [])
        cx = start_x + w_idx * step
        if days:
            first_dt = dt.date.fromisoformat(days[0]["date"])
            # Find if month changes within this week or at week start
            m_num = first_dt.month
            for d_item in days:
                dd = dt.date.fromisoformat(d_item["date"])
                if dd.day <= 7:
                    m_num = dd.month
                    break
            if m_num != last_month and cx - last_label_x >= 36:
                month_els.append(
                    f'<text x="{cx}" y="{start_y - 8}" font-family="{FONT_MONO}" font-size="9.2" font-weight="700" fill="#64748B" letter-spacing="0.6">{month_names[m_num]}</text>'
                )
                last_label_x = cx
            last_month = m_num

        present_slots: set[int] = set()
        for day in days[:7]:
            d_obj = dt.date.fromisoformat(day["date"])
            d_idx = (d_obj.weekday() + 1) % 7
            present_slots.add(d_idx)
            cnt = int(day.get("contributionCount", 0))
            if cnt == 0:
                fill = "#131C30"
            elif cnt <= 3:
                fill = "#174E5A"
            elif cnt <= 10:
                fill = "#2BC0B4"
            elif cnt <= 25:
                fill = "#67E8F9"
            else:
                fill = "#FF8EC4"
            cy = start_y + d_idx * step
            cells.append(
                f'<rect x="{cx}" y="{cy}" width="{cell_size}" height="{cell_size}" rx="3.6" fill="{fill}">'
                f'<title>{esc(day["date"])}: {cnt} contributions</title></rect>'
            )
            if day["date"] == today_iso:
                cells.append(
                    f'<rect x="{cx - 1.2:.1f}" y="{cy - 1.2:.1f}" width="{cell_size + 2.4:.1f}" height="{cell_size + 2.4:.1f}" rx="4.6" fill="none" stroke="#FFFFFF" stroke-width="1.4">'
                    f'<animate attributeName="stroke-opacity" values="0.95;0.25;0.95" dur="2.2s" repeatCount="indefinite"/>'
                    f"</rect>"
                )

        # Render subtle upcoming slots in current incomplete week
        if w_idx == len(weeks) - 1 and len(present_slots) < 7:
            for d_idx in range(7):
                if d_idx not in present_slots:
                    cy = start_y + d_idx * step
                    cells.append(
                        f'<rect x="{cx}" y="{cy}" width="{cell_size}" height="{cell_size}" rx="3.6" fill="#0D1424" stroke="#1B2842" stroke-width="0.8" stroke-dasharray="2 2" opacity="0.55"/>'
                    )

    weekday_els = [
        f'<text x="26" y="{start_y + row * step + 11}" font-family="{FONT_MONO}" font-size="9" font-weight="600" fill="#64748B">{lbl}</text>'
        for row, lbl in ((1, "M"), (3, "W"), (5, "F"))
    ]

    bar_x = 26
    bar_y = 250
    bar_w = 358
    bar_segs: list[str] = []
    cur_x = float(bar_x)
    langs = stats["languages"]
    total_pct = sum(p for _, p, _ in langs) or 100.0
    for idx, (_, pct, col) in enumerate(langs):
        seg_w = (pct / total_pct) * bar_w
        if idx == len(langs) - 1:
            seg_w = max(3.0, bar_x + bar_w - cur_x)
        bar_segs.append(
            f'<rect x="{cur_x:.1f}" y="{bar_y}" width="{max(2.5, seg_w - 2.2):.1f}" height="9.5" rx="3" fill="{col}"/>'
        )
        cur_x += seg_w

    legend_els: list[str] = []
    for idx, (lname, pct, col) in enumerate(langs[:6]):
        row = idx // 3
        c = idx % 3
        lx = 26 + c * 122
        ly = 281 + row * 21
        pct_str = f"{pct:.1f}%" if pct < 10 else f"{pct:.0f}%"
        legend_els.append(
            f'<circle cx="{lx + 4}" cy="{ly - 3.6}" r="3.5" fill="{col}"/>'
            f'<text x="{lx + 12}" y="{ly}" font-family="{FONT_MONO}" font-size="9.6" font-weight="600" fill="#E2E8F0">{esc(lname)}</text>'
            f'<text x="{lx + 112}" y="{ly}" text-anchor="end" font-family="{FONT_MONO}" font-size="9.4" font-weight="700" fill="#94A3B8">{pct_str}</text>'
        )

    streak_n = stats.get("streak", 0)
    right_stat = f"{stats['active_days']} DAYS · {stats['recent_contributions']} OPS"
    if streak_n >= 2:
        right_stat = f"🔥 {streak_n}D · {stats['active_days']} DAYS · {stats['recent_contributions']} OPS"

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="410" height="336" viewBox="0 0 410 336" role="img" aria-label="Cndoin 16-Week Reconciled Activity Matrix and Languages">
  <title>SIGNAL MATRIX &amp; LANGUAGES // CNDOIN</title>
  <defs>
    <clipPath id="telClip"><rect x="2" y="4" width="406" height="328" rx="16"/></clipPath>
    <linearGradient id="telBg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#0C1324"/>
      <stop offset="100%" stop-color="#080D19"/>
    </linearGradient>
    <linearGradient id="telTop" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#39C5BB"/>
      <stop offset="65%" stop-color="#67E8F9"/>
      <stop offset="100%" stop-color="#C4B5FD"/>
    </linearGradient>
    <linearGradient id="telRim" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#39C5BB" stop-opacity="0.46"/>
      <stop offset="50%" stop-color="#1E2D4A" stop-opacity="0.5"/>
      <stop offset="100%" stop-color="#67E8F9" stop-opacity="0.32"/>
    </linearGradient>
    <radialGradient id="telNebula" cx="0.12" cy="0.1" r="0.7">
      <stop offset="0%" stop-color="#39C5BB" stop-opacity="0.11"/>
      <stop offset="100%" stop-color="#39C5BB" stop-opacity="0"/>
    </radialGradient>
  </defs>

  <g clip-path="url(#telClip)">
    <rect x="2" y="4" width="406" height="328" fill="url(#telBg)"/>
    <rect x="2" y="4" width="406" height="328" fill="url(#telNebula)"/>
    {starfield_dots(11, 406, 328, 10)}
    <rect x="2" y="4" width="406" height="3" fill="url(#telTop)"/>

    <rect x="24" y="22" width="148" height="24" rx="12" fill="#39C5BB" fill-opacity="0.15" stroke="#39C5BB" stroke-opacity="0.52"/>
    <text x="98" y="38" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.8" font-weight="800" fill="#67E8F9" letter-spacing="0.9">ACTIVITY // 16W</text>
    <text x="386" y="38" text-anchor="end" font-family="{FONT_MONO}" font-size="10.4" font-weight="700" fill="#94A3B8">{esc(right_stat)}</text>

    {''.join(month_els)}
    {''.join(weekday_els)}
    {''.join(cells)}

    <line x1="26" y1="228" x2="384" y2="228" stroke="#1B2842" stroke-width="1"/>
    <text x="26" y="243" font-family="{FONT_MONO}" font-size="10" font-weight="700" fill="#94A3B8" letter-spacing="0.9">LANGUAGE SPECTRUM</text>
    <g transform="translate(278, 234)">
      <text x="-6" y="8.5" text-anchor="end" font-family="{FONT_MONO}" font-size="8.6" font-weight="600" fill="#64748B">TODAY ◎</text>
      <rect x="2" y="0" width="9" height="9" rx="2.2" fill="#131C30"/>
      <rect x="14" y="0" width="9" height="9" rx="2.2" fill="#174E5A"/>
      <rect x="26" y="0" width="9" height="9" rx="2.2" fill="#2BC0B4"/>
      <rect x="38" y="0" width="9" height="9" rx="2.2" fill="#67E8F9"/>
      <rect x="50" y="0" width="9" height="9" rx="2.2" fill="#FF8EC4"/>
      <text x="64" y="8.5" font-family="{FONT_MONO}" font-size="8.8" font-weight="700" fill="#FF9ED2">PEAK</text>
    </g>

    {''.join(bar_segs)}
    {''.join(legend_els)}

    {corner_reticles(2, 4, 406, 328, "#39C5BB", 0.28)}
  </g>
  <rect x="2.75" y="4.75" width="404.5" height="326.5" rx="16" fill="none" stroke="url(#telRim)" stroke-width="1.5"/>
</svg>
'''


def build_loadout_svg(stats: dict[str, Any] | None = None) -> str:
    """410x336 padded Bento card (inner 406x328): Dynamic 4-pillar Starlight Grimoire with custom vector glyphs."""
    pc = (stats or {}).get("pillar_counts") or {"agent": 10, "verify": 4, "science": 7, "edge": 5}
    total_repos = (stats or {}).get("original_repos") or sum(pc.values())

    # Custom geometric SVG micro-emblems centered at (16, 16)
    icon_agent = (
        '<polygon points="16,4 26,10 26,22 16,28 6,22 6,10" fill="none" stroke="#39C5BB" stroke-width="1.5"/>'
        '<circle cx="16" cy="16" r="3.2" fill="#67E8F9"/>'
        '<line x1="16" y1="4" x2="16" y2="12.8" stroke="#39C5BB" stroke-width="1.2"/>'
        '<line x1="26" y1="22" x2="18.8" y2="17.6" stroke="#39C5BB" stroke-width="1.2"/>'
        '<line x1="6" y1="22" x2="13.2" y2="17.6" stroke="#39C5BB" stroke-width="1.2"/>'
    )
    icon_verify = (
        '<polygon points="16,3 28,16 16,29 4,16" fill="none" stroke="#C4B5FD" stroke-width="1.5"/>'
        '<polygon points="16,8.5 22.5,16 16,23.5 9.5,16" fill="#C4B5FD" fill-opacity="0.25" stroke="#DDD6FE" stroke-width="1.1"/>'
    )
    icon_science = (
        '<circle cx="16" cy="16" r="4.2" fill="#09101F" stroke="#67E8F9" stroke-width="1.5"/>'
        '<ellipse cx="16" cy="16" rx="12" ry="5.2" transform="rotate(-24 16 16)" fill="none" stroke="#67E8F9" stroke-width="1.3"/>'
        '<circle cx="25" cy="12" r="1.8" fill="#FDE68A"/>'
    )
    icon_edge = (
        '<rect x="8" y="8" width="16" height="16" rx="3.5" fill="none" stroke="#FF8EC4" stroke-width="1.5"/>'
        '<rect x="12.5" y="12.5" width="7" height="7" rx="1.5" fill="#FF8EC4" fill-opacity="0.45"/>'
        '<path d="M12,4 V8 M20,4 V8 M12,24 V28 M20,24 V28 M4,12 H8 M4,20 H8 M24,12 H28 M24,20 H28" stroke="#FF9ED2" stroke-width="1.2" stroke-linecap="round"/>'
    )

    domains = [
        ("01", "AI AGENTS & MEMORY", "#39C5BB", pc.get("agent", 0), icon_agent,
         "CortexDB 确定性记忆 · SeekFleet 控制面 · DSH 插件矩阵"),
        ("02", "FORMAL PROOF & VERIFY", "#C4B5FD", pc.get("verify", 0), icon_verify,
         "Erdős #1108 Lean 4 证明 · Touchstone 反幻觉 · Vacuity"),
        ("03", "REVERSE & ASTRO / BIO", "#67E8F9", pc.get("science", 0), icon_science,
         "re-perception 38 命令逆向 · 黑洞引力透镜 · 41 法循证生信"),
        ("04", "EDGE HW & DESIGN UX", "#FF8EC4", pc.get("edge", 0), icon_edge,
         "RouterDock ESP32 触控 · Fluxora 流光 · Loupe 规范审查"),
    ]

    rows: list[str] = []
    for i, (num, title, col, cnt, icon_svg, desc) in enumerate(domains):
        dy = 58 + i * 64
        cnt_lbl = f"{cnt:02d} REPOS"
        rows.append(
            f'<g transform="translate(22, {dy})">'
            f'<rect width="366" height="56" rx="11" fill="#0F182B" fill-opacity="0.9" stroke="#1E2E4A" stroke-width="1"/>'
            f'<rect x="0" y="9" width="3.5" height="38" rx="1.75" fill="{col}"/>'
            f'<g transform="translate(12, 12)">'
            f'<rect width="32" height="32" rx="8" fill="{col}" fill-opacity="0.12" stroke="{col}" stroke-opacity="0.35"/>'
            f"{icon_svg}"
            f"</g>"
            f'<text x="54" y="22.5" font-family="{FONT_MONO}" font-size="11.8" font-weight="800" fill="#F8FAFC" letter-spacing="0.5">{num} · {esc(title)}</text>'
            f'<rect x="292" y="9" width="62" height="18" rx="9" fill="{col}" fill-opacity="0.14" stroke="{col}" stroke-opacity="0.4"/>'
            f'<text x="323" y="21.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="9.2" font-weight="800" fill="{col}">{cnt_lbl}</text>'
            f'<text x="54" y="42.5" font-family="{FONT_SANS}" font-size="11.4" font-weight="500" fill="#9EB0C9">{esc(desc)}</text>'
            f"</g>"
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="410" height="336" viewBox="0 0 410 336" role="img" aria-label="Cndoin Core Engineering Domains">
  <title>ASTRAL GRIMOIRE // CORE DOMAINS</title>
  <defs>
    <clipPath id="loadClip"><rect x="2" y="4" width="406" height="328" rx="16"/></clipPath>
    <linearGradient id="loadBg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#0C1324"/>
      <stop offset="100%" stop-color="#080D19"/>
    </linearGradient>
    <linearGradient id="loadTop" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#C4B5FD"/>
      <stop offset="55%" stop-color="#FF8EC4"/>
      <stop offset="100%" stop-color="#39C5BB"/>
    </linearGradient>
    <linearGradient id="loadRim" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#C4B5FD" stop-opacity="0.46"/>
      <stop offset="50%" stop-color="#1E2D4A" stop-opacity="0.5"/>
      <stop offset="100%" stop-color="#FF8EC4" stop-opacity="0.36"/>
    </linearGradient>
    <radialGradient id="loadNebula" cx="0.88" cy="0.12" r="0.72">
      <stop offset="0%" stop-color="#FF8EC4" stop-opacity="0.10"/>
      <stop offset="100%" stop-color="#FF8EC4" stop-opacity="0"/>
    </radialGradient>
  </defs>

  <g clip-path="url(#loadClip)">
    <rect x="2" y="4" width="406" height="328" fill="url(#loadBg)"/>
    <rect x="2" y="4" width="406" height="328" fill="url(#loadNebula)"/>
    {starfield_dots(23, 406, 328, 10)}
    <rect x="2" y="4" width="406" height="3" fill="url(#loadTop)"/>

    <rect x="22" y="22" width="152" height="24" rx="12" fill="#C4B5FD" fill-opacity="0.15" stroke="#C4B5FD" stroke-opacity="0.52"/>
    <text x="98" y="38" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.8" font-weight="800" fill="#DDD6FE" letter-spacing="0.9">GRIMOIRE // 04</text>
    <text x="386" y="38" text-anchor="end" font-family="{FONT_MONO}" font-size="10.4" font-weight="700" fill="#94A3B8">{total_repos} ORIGINAL REPOS</text>

    {''.join(rows)}
    {corner_reticles(2, 4, 406, 328, "#C4B5FD", 0.28)}
  </g>
  <rect x="2.75" y="4.75" width="404.5" height="326.5" rx="16" fill="none" stroke="url(#loadRim)" stroke-width="1.5"/>
</svg>
'''


def build_section_header_svg(
    badge_text: str,
    subtitle: str,
    right_label: str,
    accent: str = "#39C5BB",
    dot_color: str = "#FF8EC4",
) -> str:
    """820x44 unified astronomical HUD section divider."""
    dot_cx = 802 - len(right_label) * 7.2 - 10
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="820" height="44" viewBox="0 0 820 44" role="img" aria-label="{esc(badge_text)}">
  <title>{esc(badge_text)}</title>
  <defs>
    <linearGradient id="secRim" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{accent}" stop-opacity="0.45"/>
      <stop offset="50%" stop-color="#1E2D4A" stop-opacity="0.55"/>
      <stop offset="100%" stop-color="{dot_color}" stop-opacity="0.45"/>
    </linearGradient>
  </defs>
  <rect x="0.75" y="4.75" width="818.5" height="34.5" rx="12" fill="#0A101E" stroke="url(#secRim)" stroke-width="1.2"/>
  <rect x="10" y="10" width="224" height="24" rx="12" fill="{accent}" fill-opacity="0.16" stroke="{accent}" stroke-opacity="0.55"/>
  <text x="122" y="26" text-anchor="middle" font-family="{FONT_MONO}" font-size="11.2" font-weight="800" fill="#E0F2FE" letter-spacing="0.8">{esc(badge_text)}</text>
  <text x="248" y="26" font-family="{FONT_MONO}" font-size="11" font-weight="600" fill="#94A3B8" letter-spacing="0.7">{esc(subtitle)}</text>
  <circle cx="{dot_cx:.1f}" cy="22" r="3.6" fill="{dot_color}">
    <animate attributeName="opacity" values="1;0.25;1" dur="2.2s" repeatCount="indefinite"/>
  </circle>
  <text x="802" y="26" text-anchor="end" font-family="{FONT_MONO}" font-size="11" font-weight="800" fill="#F8FAFC" letter-spacing="0.6">{esc(right_label)}</text>
</svg>
'''


def build_commissions_header_svg(pinned_count: int) -> str:
    mode = "PINNED + LIVE TELEMETRY · CLICK CARD TO OPEN" if pinned_count > 0 else "FLAGSHIP & LIVE MOMENTUM · CLICK CARD TO OPEN"
    return build_section_header_svg("✦ 精选架构 · COMMISSIONS", mode, "06 UNITS", "#39C5BB", "#FF8EC4")


def build_signals_header_svg(total_commits_found: int) -> str:
    sub = f"ALL ACTIVE BRANCHES · SHA-DEDUPED · UTC+8 ({total_commits_found} COMMITS)"
    return build_section_header_svg("✦ 星轨遥测 · LIVE SIGNALS", sub, "REAL-TIME", "#C4B5FD", "#39C5BB")


def build_commission_svg(item: dict[str, Any]) -> str:
    """410x172 padded Bento card (inner 406x164) — luxury specular glass flagship project card."""
    accent = item["accent"]
    lang = item["lang"]
    lang_col = item["lang_color"]
    tags = item["tags"]
    stars = int(item["stars"])
    forks = int(item.get("forks", 0))

    tag_els: list[str] = []
    tx = 20.0
    for tag in tags:
        tw = max(52.0, min(106.0, len(tag) * 6.8 + 14.0))
        if tx + tw > 316:
            break
        tag_els.append(
            f'<rect x="{tx:.1f}" y="124" width="{tw:.1f}" height="21" rx="6" fill="#121C31" stroke="#243554" stroke-width="1"/>'
            f'<text x="{tx + tw / 2:.1f}" y="138.2" text-anchor="middle" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" fill="#CBD5E1">{esc(tag)}</text>'
        )
        tx += tw + 6.5

    if stars > 0 and forks > 0:
        cta = f"★ {stars} · ⑂ {forks} ↗"
    elif stars > 0:
        cta = f"★ {stars} · OPEN ↗"
    else:
        cta = "EXPLORE ↗"

    lang_pill_w = max(78, min(114, len(lang) * 7.4 + 30))
    lang_pill_x = 390 - lang_pill_w

    fresh_chip = ""
    if item.get("active_mmdd"):
        dot_c = "#39C5BB" if item.get("is_hot") else "#64748B"
        txt_c = "#A5F3FC" if item.get("is_hot") else "#94A3B8"
        fresh_chip = (
            f'<g transform="translate(332, 54)">'
            f'<rect width="58" height="19" rx="9.5" fill="#10192D" stroke="#233453"/>'
            f'<circle cx="11" cy="9.5" r="2.6" fill="{dot_c}"/>'
            f'<text x="34" y="13" text-anchor="middle" font-family="{FONT_MONO}" font-size="9.2" font-weight="700" fill="{txt_c}">{esc(item["active_mmdd"])}</text>'
            f"</g>"
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="410" height="172" viewBox="0 0 410 172" role="img" aria-label="{esc(item['repo'])}">
  <title>{esc(item['code'])} // {esc(item['repo'])}</title>
  <defs>
    <clipPath id="cardClip"><rect x="2" y="4" width="406" height="164" rx="15"/></clipPath>
    <linearGradient id="cardBg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#0D1527"/>
      <stop offset="100%" stop-color="#080D19"/>
    </linearGradient>
    <linearGradient id="accentWash" x1="0" y1="0" x2="0.9" y2="1">
      <stop offset="0%" stop-color="{accent}" stop-opacity="0.16"/>
      <stop offset="48%" stop-color="{accent}" stop-opacity="0.03"/>
      <stop offset="100%" stop-color="{accent}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="cardRim" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{accent}" stop-opacity="0.52"/>
      <stop offset="52%" stop-color="#1E2D4A" stop-opacity="0.48"/>
      <stop offset="100%" stop-color="{accent}" stop-opacity="0.25"/>
    </linearGradient>
  </defs>

  <g clip-path="url(#cardClip)">
    <rect x="2" y="4" width="406" height="164" fill="url(#cardBg)"/>
    <rect x="2" y="4" width="406" height="92" fill="url(#accentWash)"/>
    <rect x="2" y="4" width="4" height="164" fill="{accent}"/>

    <!-- Top Row: Tier Emblem + Category + Language Pill -->
    <rect x="20" y="18" width="38" height="21" rx="6" fill="{item['badge_bg']}"/>
    <text x="39" y="32.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="11" font-weight="900" fill="{item['badge_fg']}">{esc(item['rank'])}</text>
    <text x="67" y="32.5" font-family="{FONT_MONO}" font-size="10.8" font-weight="800" fill="{accent}" letter-spacing="0.7">{esc(item['code'])} · {esc(item['category'])}</text>

    <rect x="{lang_pill_x:.1f}" y="18" width="{lang_pill_w:.1f}" height="21" rx="10.5" fill="#111A2E" stroke="#253655"/>
    <circle cx="{lang_pill_x + 13:.1f}" cy="28.5" r="3.8" fill="{lang_col}"/>
    <text x="{lang_pill_x + 23:.1f}" y="32.3" font-family="{FONT_MONO}" font-size="10.2" font-weight="700" fill="#E2E8F0">{esc(lang)}</text>

    <!-- Repository Title + Live Activity Date -->
    <text x="20" y="70" font-family="{FONT_SANS}" font-size="21" font-weight="800" fill="#F8FAFC" letter-spacing="0.2">{esc(truncate_visual(item['repo'], 25))}</text>
    {fresh_chip}

    <!-- Curated 2-Line Bilingual Architecture Summary -->
    <text x="20" y="93" font-family="{FONT_SANS}" font-size="12.5" font-weight="600" fill="#DBE4F3">{esc(truncate_visual(item['desc_1'], 48))}</text>
    <text x="20" y="111" font-family="{FONT_MONO}" font-size="10.5" fill="#8FA1C0">{esc(truncate_visual(item['desc_2'], 52))}</text>

    <!-- Spec Tags + CTA -->
    {''.join(tag_els)}
    <text x="390" y="138.2" text-anchor="end" font-family="{FONT_MONO}" font-size="10.6" font-weight="800" fill="{accent}">{esc(cta)}</text>

    <!-- Starlight Bottom Sweep -->
    <line x1="6" y1="167" x2="404" y2="167" stroke="{accent}" stroke-width="1.8" stroke-dasharray="64 360" opacity="0.82">
      <animate attributeName="stroke-dashoffset" values="424;0" dur="5.2s" repeatCount="indefinite"/>
    </line>
  </g>
  <rect x="2.75" y="4.75" width="404.5" height="162.5" rx="15" fill="none" stroke="url(#cardRim)" stroke-width="1.4"/>
</svg>
'''


def short_branch_label(branch: str, limit: int = 19) -> str:
    b = (branch or "main").strip()
    for prefix in ("feature/", "research/", "release/", "hotfix/"):
        if b.startswith(prefix) and len(b) > limit:
            b = prefix[:4].rstrip("/") + "/" + b[len(prefix):]
            break
    if len(b) > limit:
        return b[: limit - 1] + "…"
    return b


def build_activity_svg(stats: dict[str, Any], kind: str) -> str:
    """410x438 padded Bento card (inner 406x430): Unified Starlight Repo Pulse & Timeline Commit Stream."""
    is_commits = kind == "commits"
    accent = "#FF8EC4" if is_commits else "#39C5BB"
    accent2 = "#C4B5FD" if is_commits else "#67E8F9"
    pill_label = "COMMIT STREAM // 07" if is_commits else "REPO PULSE // 07"
    header_right = "ALL BRANCHES · UTC+8" if is_commits else "LATEST ACTIVITY · UTC+8"
    title_cn = "实时提交星轨" if is_commits else "最近活跃仓库"

    raw_items = (
        (stats.get("visual_commits") if "visual_commits" in stats else stats.get("recent_commits"))
        if is_commits
        else stats.get("side_repos")
    ) or []
    items = raw_items[:7]

    rows: list[str] = []
    if is_commits and items:
        # Continuous vertical timeline spine connecting the 7 commit nodes
        y_first = 88 + 22
        y_last = 88 + (len(items) - 1) * 47 + 22
        if len(items) > 1:
            rows.append(
                f'<line x1="29" y1="{y_first}" x2="29" y2="{y_last}" stroke="#243554" stroke-width="1.5" stroke-dasharray="3 3"/>'
            )

    for i, item in enumerate(items):
        ry = 86 + i * 47
        if is_commits:
            repo_name = item["repo"]
            branch = short_branch_label(item.get("branch") or "main", 18)
            ts_lbl = item.get("cst_short") or to_cst_str(item["committedDate"], "%m-%d %H:%M")
            sha7 = item["oid"][:7]
            headline = item.get("messageHeadline") or "Update"
            node_col = "#FF8EC4" if i == 0 else ("#C4B5FD" if i < 3 else "#67E8F9")
            pulse = (
                f'<circle cx="29" cy="{ry + 21}" r="6.5" fill="none" stroke="{node_col}" stroke-width="1.2">'
                f'<animate attributeName="r" values="4;8;4" dur="2.4s" repeatCount="indefinite"/>'
                f'<animate attributeName="stroke-opacity" values="0.9;0.1;0.9" dur="2.4s" repeatCount="indefinite"/>'
                f"</circle>"
                if i == 0
                else ""
            )
            repo_disp = truncate_visual(repo_name, 19)
            bx = 48 + len(repo_disp) * 7.3 + 8
            bw = min(132.0, max(44.0, len(branch) * 6.0 + 14.0))
            rows.append(
                f"{pulse}"
                f'<circle cx="29" cy="{ry + 21}" r="3.4" fill="{node_col}"/>'
                f'<g transform="translate(42, {ry})">'
                f'<rect width="346" height="41" rx="9" fill="#0F182B" fill-opacity="0.92" stroke="#1E2F4D" stroke-width="0.9"/>'
                f'<text x="10" y="16.5" font-family="{FONT_MONO}" font-size="11.6" font-weight="800" fill="#F8FAFC">{esc(repo_disp)}</text>'
                f'<rect x="{bx - 42:.1f}" y="4.5" width="{bw:.1f}" height="15" rx="5" fill="{node_col}" fill-opacity="0.13" stroke="{node_col}" stroke-opacity="0.35" stroke-width="0.8"/>'
                f'<text x="{bx - 42 + bw / 2:.1f}" y="14.8" text-anchor="middle" font-family="{FONT_MONO}" font-size="8.8" font-weight="700" fill="{node_col}">@{esc(branch)}</text>'
                f'<text x="336" y="16" text-anchor="end" font-family="{FONT_MONO}" font-size="9.6" font-weight="700" fill="{accent2}">{esc(ts_lbl)}</text>'
                f'<text x="10" y="33" font-family="{FONT_MONO}" font-size="9.8" font-weight="700" fill="{accent}">{esc(sha7)}</text>'
                f'<text x="64" y="33" font-family="{FONT_SANS}" font-size="10.6" fill="#9FB0CA">{esc(truncate_visual(headline, 41))}</text>'
                f"</g>"
            )
        else:
            repo_name = item["name"]
            raw_lang = (item.get("primaryLanguage") or {}).get("name") or "Code"
            lang = "Lean 4" if raw_lang == "Lean" else raw_lang
            l_col = LANG_COLORS.get(lang, LANG_COLORS.get(raw_lang, "#39C5BB"))
            branch = short_branch_label(item.get("_active_branch") or "main", 17)
            ts_lbl = item.get("_effective_cst_short") or to_cst_str(item.get("pushedAt") or "", "%m-%d %H:%M")
            curated_sum = (CURATED_COPY.get(repo_name) or {}).get("summary")
            desc_line = f"{lang} · {curated_sum or (item.get('description') or 'Open-source project')}"
            repo_disp = truncate_visual(repo_name, 20)
            bx = 14 + len(repo_disp) * 7.3 + 8
            bw = min(126.0, max(42.0, len(branch) * 6.0 + 14.0))
            rows.append(
                f'<g transform="translate(22, {ry})">'
                f'<rect width="366" height="41" rx="9" fill="#0F182B" fill-opacity="0.92" stroke="#1E2F4D" stroke-width="0.9"/>'
                f'<rect x="0" y="7" width="3.2" height="27" rx="1.6" fill="{l_col}"/>'
                f'<text x="13" y="16.5" font-family="{FONT_MONO}" font-size="11.6" font-weight="800" fill="#F8FAFC">{esc(repo_disp)}</text>'
                f'<rect x="{bx:.1f}" y="4.5" width="{bw:.1f}" height="15" rx="5" fill="{l_col}" fill-opacity="0.13" stroke="{l_col}" stroke-opacity="0.36" stroke-width="0.8"/>'
                f'<text x="{bx + bw / 2:.1f}" y="14.8" text-anchor="middle" font-family="{FONT_MONO}" font-size="8.8" font-weight="700" fill="{l_col}">@{esc(branch)}</text>'
                f'<text x="355" y="16" text-anchor="end" font-family="{FONT_MONO}" font-size="9.6" font-weight="700" fill="#67E8F9">{esc(ts_lbl)}</text>'
                f'<text x="13" y="33" font-family="{FONT_SANS}" font-size="10.6" fill="#9FB0CA">{esc(truncate_visual(desc_line, 51))}</text>'
                f"</g>"
            )

    if not rows:
        rows.append(
            f'<text x="205" y="232" text-anchor="middle" font-family="{FONT_SANS}" font-size="13" fill="#94A3B8">暂无可见公开活动</text>'
        )

    foot_left = "跨分支去重 · 含未合并特性/研究分支提交" if is_commits else "按全分支最新提交与推送时间实时排序"
    foot_right = "DEDUPED · CST" if is_commits else "LIVE REPOS · CST"

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="410" height="442" viewBox="0 0 410 442" role="img" aria-label="{title_cn}">
  <title>{title_cn} // {pill_label}</title>
  <defs>
    <clipPath id="actClip"><rect x="2" y="4" width="406" height="434" rx="16"/></clipPath>
    <linearGradient id="actBg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#0C1324"/>
      <stop offset="100%" stop-color="#080D19"/>
    </linearGradient>
    <linearGradient id="actTop" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{accent}"/>
      <stop offset="100%" stop-color="{accent2}"/>
    </linearGradient>
    <linearGradient id="actRim" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{accent}" stop-opacity="0.46"/>
      <stop offset="52%" stop-color="#1E2D4A" stop-opacity="0.48"/>
      <stop offset="100%" stop-color="{accent2}" stop-opacity="0.32"/>
    </linearGradient>
  </defs>

  <g clip-path="url(#actClip)">
    <rect x="2" y="4" width="406" height="434" fill="url(#actBg)"/>
    {starfield_dots(37 if is_commits else 29, 406, 434, 12)}
    <rect x="2" y="4" width="406" height="3" fill="url(#actTop)"/>

    <rect x="22" y="20" width="158" height="23" rx="11.5" fill="{accent}" fill-opacity="0.15" stroke="{accent}" stroke-opacity="0.52"/>
    <text x="101" y="35" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.2" font-weight="800" fill="#F8FAFC" letter-spacing="0.8">{pill_label}</text>
    <text x="386" y="35" text-anchor="end" font-family="{FONT_MONO}" font-size="9.6" font-weight="700" fill="#94A3B8">{header_right}</text>

    <text x="22" y="66" font-family="{FONT_SANS}" font-size="17.5" font-weight="800" fill="#F8FAFC" letter-spacing="0.4">{title_cn}</text>
    <line x1="138" y1="60" x2="386" y2="60" stroke="#1C2A44" stroke-width="1"/>

    {''.join(rows)}

    <text x="22" y="425" font-family="{FONT_SANS}" font-size="9.8" fill="#64748B">{foot_left}</text>
    <text x="386" y="425" text-anchor="end" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" fill="{accent}">{foot_right}</text>
    {corner_reticles(2, 4, 406, 434, accent, 0.25)}
  </g>
  <rect x="2.75" y="4.75" width="404.5" height="432.5" rx="16" fill="none" stroke="url(#actRim)" stroke-width="1.5"/>
</svg>
'''


def build_footer_svg(stats: dict[str, Any] | None = None) -> str:
    """820x108 refined Astral Grimoire footer with deterministic LATEST SIGNAL timestamp."""
    signal_str = (stats or {}).get("latest_signal_cst") or "LIVE · UTC+8"

    eq_bars: list[str] = []
    heights = [13, 27, 19, 36, 23, 42, 29, 17, 38, 31, 21, 34, 18]
    palette = ("#39C5BB", "#67E8F9", "#C4B5FD", "#FF8EC4")
    for i, h in enumerate(heights):
        bx = 26 + i * 10.5
        h2 = max(8, (h * 7 + 19) % 38 + 8)
        h3 = max(8, (h * 5 + 11) % 36 + 8)
        dur = 1.2 + (i % 4) * 0.25
        beg = -((i * 0.19) % 1.4)
        base_y = 79
        col = palette[i % len(palette)]
        eq_bars.append(
            f'<rect x="{bx:.1f}" y="{base_y - h}" width="6" height="{h}" rx="3" fill="{col}" opacity="0.9">'
            f'<animate attributeName="height" values="{h};{h2};{h3};{h}" dur="{dur:.2f}s" begin="{beg:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="y" values="{base_y - h};{base_y - h2};{base_y - h3};{base_y - h}" dur="{dur:.2f}s" begin="{beg:.2f}s" repeatCount="indefinite"/>'
            f"</rect>"
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="820" height="108" viewBox="0 0 820 108" role="img" aria-label="Cndoin Starlight Footer">
  <title>CNDOIN // STARLIGHT GRIMOIRE</title>
  <defs>
    <clipPath id="footerClip"><rect width="820" height="108" rx="16"/></clipPath>
    <linearGradient id="footerBg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#0C1324"/>
      <stop offset="100%" stop-color="#080D19"/>
    </linearGradient>
    <linearGradient id="footerPrism" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#39C5BB"/>
      <stop offset="50%" stop-color="#C4B5FD"/>
      <stop offset="100%" stop-color="#FF8EC4"/>
    </linearGradient>
    <linearGradient id="footerRim" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#39C5BB" stop-opacity="0.4"/>
      <stop offset="50%" stop-color="#1E2D4A" stop-opacity="0.5"/>
      <stop offset="100%" stop-color="#FF8EC4" stop-opacity="0.4"/>
    </linearGradient>
  </defs>

  <g clip-path="url(#footerClip)">
    <rect width="820" height="108" fill="url(#footerBg)"/>
    {starfield_dots(53, 820, 108, 12)}

    {''.join(eq_bars)}
    <line x1="24" y1="83" x2="164" y2="83" stroke="#22324F" stroke-width="1.4"/>

    <text x="404" y="40" text-anchor="middle" font-family="{FONT_SANS}" font-size="15" font-weight="700" fill="#F8FAFC" letter-spacing="0.5">
      「壁の向こうへ、星海の果てへ、蒼月草の咲く場所へ。」
    </text>
    <text x="404" y="63" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.8" font-weight="700" fill="#67E8F9" letter-spacing="1.1">
      NEW ERIDU · RHODES ISLAND · ASTRAL EXPRESS · FRIEREN
    </text>
    <text x="404" y="84" text-anchor="middle" font-family="{FONT_MONO}" font-size="10" fill="#64748B">
      Multi-branch real-time telemetry · Zero-churn GitHub Actions sync (UTC+8)
    </text>

    <g transform="translate(632, 23)">
      <rect width="164" height="60" rx="11" fill="#0F182B" stroke="#253757"/>
      <circle cx="15" cy="21" r="3.8" fill="#39C5BB">
        <animate attributeName="opacity" values="1;0.24;1" dur="2.2s" repeatCount="indefinite"/>
      </circle>
      <text x="26" y="24.5" font-family="{FONT_MONO}" font-size="10" font-weight="800" fill="#67E8F9" letter-spacing="0.6">LATEST SIGNAL</text>
      <text x="14" y="45" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" fill="#E2E8F0">{esc(signal_str)}</text>
    </g>

    <rect x="0" y="105" width="820" height="3" fill="url(#footerPrism)"/>
    <rect x="0.75" y="0.75" width="818.5" height="106.5" rx="16" fill="none" stroke="url(#footerRim)" stroke-width="1.5"/>
  </g>
</svg>
'''


def asset_url(login: str, filename: str) -> str:
    """Use explicit raw URL + SHA-256 content hash so GitHub Camo & browsers bust cache immediately."""
    digest = hashlib.sha256((ASSETS_DIR / filename).read_bytes()).hexdigest()[:8]
    return f"https://raw.githubusercontent.com/{login}/{login}/main/assets/starlight/{filename}?v={digest}"


def build_readme(stats: dict[str, Any], login: str) -> str:
    comm_links = "\n".join(
        f'  <a href="{esc(c["url"])}"><img src="{asset_url(login, c["file"])}" alt="{esc(c["repo"])}" width="406" /></a>'
        for c in stats["commissions"]
    )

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

<!-- HERO // CELESTIAL OBSERVATORY & LIVE TELEMETRY -->
<img src="{asset_url(login, 'hero.svg')}" alt="CNDOIN — Starlight Observatory" width="816" />

<!-- BENTO ROW 1 // 16-WEEK RECONCILED MATRIX & 4-PILLAR GRIMOIRE -->
<p align="center">
  <img src="{asset_url(login, 'telemetry.svg')}" alt="CNDOIN — 16-Week Reconciled Activity & Language Spectrum" width="406" />
  <img src="{asset_url(login, 'loadout.svg')}" alt="CNDOIN — Astral Grimoire Core Domains" width="406" />
</p>

<!-- FEATURED COMMISSIONS -->
<img src="{asset_url(login, 'commissions_header.svg')}" alt="Featured Commissions" width="816" />

<p align="center">
{comm_links}
</p>

<!-- LIVE TELEMETRY SIGNALS // MULTI-BRANCH REPOS & COMMIT STREAM -->
<img src="{asset_url(login, 'signals_header.svg')}" alt="Live Starlight Signals" width="816" />

<p align="center">
  <a href="https://github.com/{login}?tab=repositories"><img src="{asset_url(login, 'activity_repos.svg')}" alt="最近活跃公开仓库 · Repo Pulse" width="406" /></a>
  <a href="https://github.com/{login}"><img src="{asset_url(login, 'activity_commits.svg')}" alt="实时提交星轨 · Commit Stream" width="406" /></a>
</p>

<details>
<summary><code>✦ 展开查看全分支实时提交索引与仓库直达链接 (UTC+8)</code></summary>

<br />

| 时间 (CST) | 仓库 · 分支 | SHA | 提交说明 |
| :--- | :--- | :--- | :--- |
{commit_rows}

<br />

| 最近活跃 (CST) | 仓库 | 活跃分支 | 语言 | 架构摘要 |
| :--- | :--- | :--- | :--- | :--- |
{repo_rows}

<br />

<sub>遥测口径说明：全站统一使用北京时间 (`UTC+8 / CST`)；提交流与 16 周热力图自动扫描所有活跃公开非 Fork 仓库的全部活跃分支 (`refs/heads/*`) 并按 Commit SHA 去重，同时归并 GitHub 官方贡献日历与尚未合并至默认分支的特性/研究分支实时提交（避免多分支研发期间热力图与提交列表滞后）。私有仓库仅计入官方匿名贡献总数，不泄露私有仓库名或提交信息。<a href="https://github.com/{login}/{login}/actions/workflows/update-profile.yml">查看自动同步工作流</a></sub>

</details>

<br />

<!-- ANIMATED STARLIGHT FOOTER -->
<img src="{asset_url(login, 'footer.svg')}" alt="CNDOIN — Starlight Grimoire Footer" width="816" />

</div>
'''


def write_if_changed(path: Path, content: str) -> bool:
    if path.exists() and path.read_text(encoding="utf-8") == content:
        return False
    path.write_text(content, encoding="utf-8")
    return True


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

    svg_outputs: dict[str, str] = {
        "hero.svg": build_hero_svg(stats, hero_b64),
        "telemetry.svg": build_telemetry_svg(stats),
        "loadout.svg": build_loadout_svg(stats),
        "commissions_header.svg": build_commissions_header_svg(stats["pinned_count"]),
        "signals_header.svg": build_signals_header_svg(stats["total_discovered_commits"]),
        "activity_repos.svg": build_activity_svg(stats, "repos"),
        "activity_commits.svg": build_activity_svg(stats, "commits"),
        "footer.svg": build_footer_svg(stats),
    }
    for item in stats["commissions"]:
        svg_outputs[item["file"]] = build_commission_svg(item)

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
        f"Synced Starlight Observatory: total_ops={stats['total_contributions']} "
        f"(cal={stats['calendar_contributions']} + branch_delta={stats['unmerged_delta']}), "
        f"commits={stats['total_commits']}, 16w={stats['recent_contributions']}, "
        f"7d={stats['last_7d_ops']}, repos={stats['original_repos']}, "
        f"signal='{stats['latest_signal_cst']}', changed={len(changed_files)}, "
        f"commissions={names}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
