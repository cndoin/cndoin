#!/usr/bin/env python3
"""
Astral Grimoire: Celestial Symphony — Ultra-responsive (Desktop / Tablet / Mobile
art-directed <picture> suite) & holographic anime GitHub profile generator for
github.com/cndoin.

Visual & Engineering Architecture:
1. True 3-Breakpoint Adaptive Art Direction via GitHub-sanitized <picture>:
   - Desktop (>1220px): Razor-aligned 844px Bento Grid (844px banners + 2x420px cards)
   - Tablet & Split-Screen (641px..1220px): 100%-fluid full-bleed widescreen cards
     (intrinsic width=1220, viewBox 760xH — zero floating islands on iPad/narrow screens)
   - Phone (<=640px): 100%-fluid native portrait poster & large-typography mobile feed
     (intrinsic width=680, viewBox 540xH — zero microscopic scaled-down text)
2. Holographic Liquid-Glass & Celestial Astrolabe Artistry:
   - Dual counter-rotating 36-tick trigonometric astrolabe rings, shooting meteors,
     twinkling 4-point stars, sakura petals, dual glowing butterflies, aurora borealis
     ribbons, cubic-Bezier 16-week contribution wave, crystal heatmap cells, and
     domain-specific sacred-geometry watermarks on collectible SSR/EX cards.
3. 100% Real-Time Multi-Branch + Multi-Identity + UTC+8 (CST) Deterministic Sync:
   - Scans refs/heads/* across all active original public repos, attributes linked &
     unlinked owner commits while excluding bots, reconciles daily heatmap counts,
     and guarantees zero idle git churn.
"""

from __future__ import annotations

import argparse
import base64
import datetime as dt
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
    {"rank": "EX", "badge_bg": "#39C5BB", "badge_fg": "#031315", "accent": "#39C5BB", "accent2": "#67E8F9"},
    {"rank": "EX", "badge_bg": "#A78BFA", "badge_fg": "#100622", "accent": "#C4B5FD", "accent2": "#F0ABFC"},
    {"rank": "S+", "badge_bg": "#38BDF8", "badge_fg": "#04131E", "accent": "#67E8F9", "accent2": "#39C5BB"},
    {"rank": "S+", "badge_bg": "#FF8EC4", "badge_fg": "#1F0613", "accent": "#FF8EC4", "accent2": "#FDE68A"},
    {"rank": "S",  "badge_bg": "#FDE68A", "badge_fg": "#1D1504", "accent": "#FDE68A", "accent2": "#38BDF8"},
    {"rank": "S",  "badge_bg": "#FB7185", "badge_fg": "#1F060C", "accent": "#FDA4AF", "accent2": "#C4B5FD"},
]

CURATED_COPY: dict[str, dict[str, Any]] = {
    "erdos-1108-certs": {
        "category": "FORMAL PROOF",
        "pillar": "verify",
        "watermark": "crystal",
        "weight": 98,
        "summary": "Erdős #1108 形式化证明与确定性计算搜索证书",
        "desc_1": "Erdős #1108 Lean 4 形式化证明与谱界证书",
        "desc_2": "Lean 4 tactic proofs · sieve & radical certs",
        "tags": ["LEAN 4", "ERDOS #1108", "FORMAL CERT"],
    },
    "CortexDB": {
        "category": "AI MEMORY",
        "pillar": "agent",
        "watermark": "neural",
        "weight": 99,
        "summary": "确定性 MCP 记忆引擎 · 双时态因果图扩散与 0.74ms 求解器",
        "desc_1": "确定性 AI 记忆引擎 · 双时态失效与因果图扩散",
        "desc_2": "0.74ms CSR solver · local ONNX · MCP native",
        "tags": ["MCP ENGINE", "0.74ms CSR", "CAUSAL GRAPH"],
    },
    "re-perception": {
        "category": "REVERSE ENG",
        "pillar": "science",
        "watermark": "radar",
        "weight": 96,
        "summary": "零依赖 AI 全平台逆向工程工具箱 · 38 个子命令",
        "desc_1": "AI 全平台逆向工程套件 · 识别/反汇编/符号还原",
        "desc_2": "38 subcommands · zero deps · pure Python stdlib",
        "tags": ["38 SUBCMDS", "ZERO DEPS", "BINARY/APK"],
    },
    "seekfleet": {
        "category": "AGENT FLEET",
        "pillar": "agent",
        "watermark": "fleet",
        "weight": 93,
        "summary": "跨平台多 Agent 编队控制面 · MCP 策略守卫与局域网面板",
        "desc_1": "跨平台 AI Agent 编队控制面 · 策略守卫与编排",
        "desc_2": "MCP fleet control · LAN dashboard · metrics",
        "tags": ["FLEET CTRL", "MULTI-AGENT", "MCP"],
    },
    "photon-ring": {
        "category": "ASTROPHYSICS",
        "pillar": "science",
        "watermark": "cosmos",
        "weight": 92,
        "summary": "纯标准库广义相对论黑洞引力透镜与测地线光线追踪",
        "desc_1": "广义相对论黑洞引力透镜 · 纯标准库与 WebGL",
        "desc_2": "Geodesic ray tracing · published constants",
        "tags": ["BLACK HOLE", "WEBGL", "STDLIB"],
    },
    "routerdock": {
        "category": "EMBEDDED HW",
        "pillar": "edge",
        "watermark": "chip",
        "weight": 91,
        "summary": "OpenWrt 触控优先 ESP32 伴侣屏 · 实时指标与节点测速",
        "desc_1": "OpenWrt 触控 ESP32 硬件伴侣 · 流量与节点控制",
        "desc_2": "LovyanGFX touch HUD · OpenClash · probe",
        "tags": ["ESP32 HUD", "OPENWRT", "LOVYANGFX"],
    },
    "touchstone": {
        "category": "ANTI-HALLUC",
        "pillar": "verify",
        "watermark": "crystal",
        "weight": 89,
        "summary": "反幻觉工程套件 · 可执行核查、证据账本与稳定性闸门",
        "desc_1": "反幻觉工程套件 · 可执行核查与可溯源证据闸门",
        "desc_2": "Executable verification · evidence ledger",
        "tags": ["EVIDENCE", "LEDGER", "VERIFY GATE"],
    },
    "loupe": {
        "category": "DESIGN AUDIT",
        "pillar": "edge",
        "watermark": "radar",
        "weight": 88,
        "summary": "AI 循证设计审查放大镜 · Apple HIG / M3 / Fluent / WCAG",
        "desc_1": "给设计用的循证放大镜 · 多规范量化审查与溯源",
        "desc_2": "Apple HIG · Material 3 · Fluent · WCAG 2.1",
        "tags": ["HIG / M3", "WCAG AUDIT", "DSH PLUGIN"],
    },
    "mr-agent-skills": {
        "category": "BIOSTAT / MR",
        "pillar": "science",
        "watermark": "helix",
        "weight": 87,
        "summary": "可复核孟德尔随机化与 GWAS 因果推断多语种 Agent 套件",
        "desc_1": "可审计孟德尔随机化工作流 · GWAS 因果推断",
        "desc_2": "Reviewable Mendelian randomization toolkit",
        "tags": ["GWAS / MR", "CAUSAL BIO", "AGENT SKILL"],
    },
    "vacuity": {
        "category": "STATIC VERIFY",
        "pillar": "verify",
        "watermark": "crystal",
        "weight": 86,
        "summary": "空洞测试猎手 · AST 永真断言静态检测与作用域变异测试",
        "desc_1": "揪出永真无效测试 · AST 重言式与作用域变异测试",
        "desc_2": "Static tautology AST & scoped mutation CI",
        "tags": ["AST CHECK", "MUTATION", "TEST GUARD"],
    },
    "dsh-lean4": {
        "category": "FORMAL IDE",
        "pillar": "verify",
        "watermark": "crystal",
        "weight": 85,
        "summary": "DeepSeek Harness × Lean 4 常驻 LSP 与证明目标实时监控",
        "desc_1": "DeepSeek Harness × Lean 4 形式化验证工作台",
        "desc_2": "Resident Lean LSP · tactic goals · Lake HUD",
        "tags": ["LEAN 4 LSP", "TACTIC HUD", "DSH PLUGIN"],
    },
    "dsh-custom-theme": {
        "category": "SHADER & UI",
        "pillar": "edge",
        "watermark": "cosmos",
        "weight": 84,
        "summary": "DSH 全能视觉引擎 · WebGL 着色器、菲涅尔液态玻璃与 42 预设",
        "desc_1": "DSH 视觉引擎 · 菲涅尔液态玻璃与 WebGL 着色器",
        "desc_2": "42 presets · WCAG guard · shader wallpapers",
        "tags": ["WEBGL", "LIQUID GLASS", "42 THEMES"],
    },
    "dsh-agent-meeting": {
        "category": "MULTI-AGENT",
        "pillar": "agent",
        "watermark": "fleet",
        "weight": 83,
        "summary": "独立子 Agent 主持式圆桌议事厅与可溯源纪要生成插件",
        "desc_1": "多子 Agent 主持式圆桌研讨与引文纪要指挥中心",
        "desc_2": "Moderated subagent council · cited summary",
        "tags": ["SUBAGENTS", "COUNCIL", "DSH PLUGIN"],
    },
    "med-biostat-skill": {
        "category": "BIOINFORMATICS",
        "pillar": "science",
        "watermark": "helix",
        "weight": 85,
        "summary": "循证医学与生物统计引擎 · 涵盖单细胞/WGCNA/因果推断等 41 法",
        "desc_1": "循证医学与生信研究引擎 · 内置 41 种统计算法",
        "desc_2": "Single-cell · WGCNA · causal & meta-analysis",
        "tags": ["41 METHODS", "SINGLE-CELL", "BIOSTAT"],
    },
    "packwrt": {
        "category": "OPENWRT SDK",
        "pillar": "edge",
        "watermark": "chip",
        "weight": 82,
        "summary": "零依赖 OpenWrt 软件包脚手架、静态校验与自动化构建工具",
        "desc_1": "零依赖 OpenWrt 软件包脚手架、校验与构建套件",
        "desc_2": "Zero-dep OpenWrt Makefile/APK validator",
        "tags": ["OPENWRT", "ZERO DEPS", "PACKAGING"],
    },
    "luci-app-fluxora": {
        "category": "NETWORK HUD",
        "pillar": "edge",
        "watermark": "chip",
        "weight": 81,
        "summary": "Fluxora 流光 · 轻量持久化 OpenWrt LuCI 广域网流量观测台",
        "desc_1": "Fluxora 流光 · 轻量持久化 OpenWrt 流量观测台",
        "desc_2": "ARM & x86 LuCI observatory · EN / 中文 / 日本語",
        "tags": ["LUCI APP", "WAN TRAFFIC", "ARM / X86"],
    },
    "cytoscape-agent-skill": {
        "category": "BIO NETWORK",
        "pillar": "science",
        "watermark": "neural",
        "weight": 80,
        "summary": "通过 CyREST / Commands API / MCP 驱动 Cytoscape 网络拓扑引擎",
        "desc_1": "AI 驱动 Cytoscape Desktop 生物网络拓扑引擎",
        "desc_2": "CyREST · Commands API · MCP bridge",
        "tags": ["CYTOSCAPE", "MCP BRIDGE", "BIO GRAPH"],
    },
    "gitpilot": {
        "category": "RELEASE OPS",
        "pillar": "agent",
        "watermark": "fleet",
        "weight": 79,
        "summary": "可核验 GitHub 发版指挥官 · 提交审计、开源就绪检查与自动发布",
        "desc_1": "AI 驱动 GitHub 发版指挥官 · 开源就绪度核查",
        "desc_2": "Verifiable commits · release readiness gates",
        "tags": ["RELEASE OPS", "GIT AUDIT", "CLI"],
    },
    "dsh-douyin-cli": {
        "category": "AGENT PLUGIN",
        "pillar": "agent",
        "watermark": "fleet",
        "weight": 78,
        "summary": "抖音开放平台官方 CLI 的 DSH 插件 · 一键扫码授权与 7 项工具",
        "desc_1": "抖音开放平台 DSH 插件 · 扫码授权与 7 项工具",
        "desc_2": "7 Agent tools · QR auth UI · live monitor",
        "tags": ["DOUYIN API", "7 TOOLS", "DSH PLUGIN"],
    },
    "dsh-service-check": {
        "category": "HARNESS SDK",
        "pillar": "agent",
        "watermark": "crystal",
        "weight": 77,
        "summary": "基于运行时真实服务目录校验 DSH 插件 Host Service 调用契约",
        "desc_1": "DSH 插件宿主服务契约校验器与合规脚手架",
        "desc_2": "Host service catalog verifier & scaffolder",
        "tags": ["CONTRACT", "CORDIS", "DSH SDK"],
    },
    "dsh-token-insight": {
        "category": "TELEMETRY UI",
        "pillar": "agent",
        "watermark": "cosmos",
        "weight": 76,
        "summary": "DSH 精细化 Token 用量与账单投影面板 · 分时段/分模型统计",
        "desc_1": "DSH 实时 Token 消耗洞察 · 分时段/分模型账单",
        "desc_2": "Hourly/7d/30d token telemetry & projection",
        "tags": ["TOKEN METER", "ANALYTICS", "DSH PANEL"],
    },
    "seurat-sc": {
        "category": "SINGLE-CELL",
        "pillar": "science",
        "watermark": "helix",
        "weight": 76,
        "summary": "面向单细胞与空间转录组学的 API 感知型 Seurat v5 分析套件",
        "desc_1": "API 感知型 Seurat v5 单细胞与空间转录组工作流",
        "desc_2": "Seurat v5 single-cell & spatial omics",
        "tags": ["SEURAT V5", "SPATIAL", "BIO SKILL"],
    },
    "clusterprofiler-skill": {
        "category": "R GENOMICS",
        "pillar": "science",
        "watermark": "helix",
        "weight": 75,
        "summary": "横跨 38 个 YuLab-SMU 生态包的可靠 R 富集分析与生信工作流",
        "desc_1": "覆盖 38 个 YuLab 生态包的可靠 R 富集与组学流",
        "desc_2": "38 YuLab-SMU R bioinformatics packages",
        "tags": ["R / YULAB", "38 PKGS", "OMICS"],
    },
    "OpenForge-30": {
        "category": "SELF-HOSTED",
        "pillar": "edge",
        "watermark": "fleet",
        "weight": 73,
        "summary": "30 款付费 SaaS 的自托管开源平替工程集",
        "desc_1": "30 款主流付费 SaaS 的可自托管全栈开源替代集",
        "desc_2": "30 self-hosted full-stack open-source tools",
        "tags": ["FULL-STACK", "DOCKER", "OPEN SOURCE"],
    },
    "sectest-atlas": {
        "category": "SEC HANDBOOK",
        "pillar": "science",
        "watermark": "radar",
        "weight": 72,
        "summary": "基于攻击路径驱动的授权网络与服务安全测试实战图谱",
        "desc_1": "攻击路径驱动的授权网络安全测试与 MITRE 图谱",
        "desc_2": "Attack-path security handbook · MITRE ATT&CK",
        "tags": ["MITRE", "SECURITY", "ATLAS"],
    },
    "minimax-studio-android": {
        "category": "MOBILE AI",
        "pillar": "edge",
        "watermark": "chip",
        "weight": 71,
        "summary": "基于 Jetpack Compose 的 MiniMax 多模态生成式 AI 原生安卓客户端",
        "desc_1": "Jetpack Compose 原生 MiniMax 多模态客户端",
        "desc_2": "Kotlin · Jetpack Compose · multimodal AI",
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


# Backwards-compatible helper alias
activity_text = truncate_visual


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
    author = commit.get("author")
    if not author:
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
    style = CARD_STYLES[idx % len(CARD_STYLES)]
    name = repo["name"]
    raw_lang = (repo.get("primaryLanguage") or {}).get("name") or "Code"
    lang = "Lean 4" if raw_lang == "Lean" else raw_lang
    stars = int(repo.get("stargazerCount", 0))
    forks = int(repo.get("forkCount", 0))
    curated = CURATED_COPY.get(name)
    pillar, category = infer_pillar_and_category(repo)

    if curated:
        desc_1 = curated["desc_1"]
        desc_2 = curated["desc_2"]
        tags = list(curated["tags"])
        watermark = curated.get("watermark", "crystal")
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
        wm_map = {"agent": "neural", "verify": "crystal", "science": "helix", "edge": "chip"}
        watermark = wm_map.get(pillar, "cosmos")

    latest_ts = repo.get("_effective_ts") or repo.get("pushedAt") or ""
    active_mmdd = to_cst_str(latest_ts, "%m-%d") if latest_ts else ""

    return {
        "file": f"comm_{idx + 1}.svg",
        "file_t": f"comm_{idx + 1}_t.svg",
        "file_m": f"comm_{idx + 1}_m.svg",
        "code": f"0{idx + 1}",
        "rank": style["rank"],
        "badge_bg": style["badge_bg"],
        "badge_fg": style["badge_fg"],
        "accent": style["accent"],
        "accent2": style["accent2"],
        "watermark": watermark,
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
        "active_branch": repo.get("_active_branch") or "main",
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
            "User-Agent": "cndoin-astral-symphony",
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

    for r in active_repos:
        b_total = int(((r.get("refs") or {}).get("totalCount")) or (1 if r.get("defaultBranchRef") else 0))
        branch_total += max(1, b_total)
        r_commits = extract_repo_commits(r, login, owner_tokens)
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
    today_iso = max(cal_last_date, latest_commit_cst_date)
    ref_date = dt.date.fromisoformat(today_iso)

    commits_by_cst_day: dict[str, int] = {}
    for c in all_branch_commits:
        d_key = c["cst_date"]
        commits_by_cst_day[d_key] = commits_by_cst_day.get(d_key, 0) + 1

    cutoff_7d = (ref_date - dt.timedelta(days=6)).isoformat()
    cutoff_14d = (ref_date - dt.timedelta(days=13)).isoformat()
    for r in active_repos:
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


# ============================================================================
# SACRED ASTROLABE, HOLOGRAPHIC FOIL & GENERATIVE VECTOR ART PRIMITIVES
# ============================================================================

def four_point_star(cx: float, cy: float, r: float, fill: str, op: float = 0.9, pulse_dur: str = "") -> str:
    """Crisp 4-pointed celestial star glyph (✦)."""
    ri = r * 0.28
    d = (
        f"M {cx:.1f},{cy - r:.1f} "
        f"Q {cx + ri:.1f},{cy - ri:.1f} {cx + r:.1f},{cy:.1f} "
        f"Q {cx + ri:.1f},{cy + ri:.1f} {cx:.1f},{cy + r:.1f} "
        f"Q {cx - ri:.1f},{cy + ri:.1f} {cx - r:.1f},{cy:.1f} "
        f"Q {cx - ri:.1f},{cy - ri:.1f} {cx:.1f},{cy - r:.1f} Z"
    )
    if pulse_dur:
        return (
            f'<path d="{d}" fill="{fill}" opacity="{op:.2f}">'
            f'<animate attributeName="opacity" values="{op:.2f};{max(0.12, op * 0.25):.2f};{op:.2f}" dur="{pulse_dur}" repeatCount="indefinite"/>'
            f"</path>"
        )
    return f'<path d="{d}" fill="{fill}" opacity="{op:.2f}"/>'


def sacred_corner_filigree(x: float, y: float, w: float, h: float, col1: str = "#67E8F9", col2: str = "#FF8EC4", op: float = 0.48) -> str:
    """Frieren / Astral Express inspired corner filigree ticks + miniature 4-point star studs."""
    p = 11
    arm = 11
    x0, y0 = x + p, y + p
    x1, y1 = x + w - p, y + h - p
    return (
        f'<g fill="none" stroke-width="1.2" stroke-linecap="round">'
        f'<path d="M{x0},{y0 + arm} V{y0} H{x0 + arm}" stroke="{col1}" stroke-opacity="{op}"/>'
        f'<path d="M{x1 - arm},{y0} H{x1} V{y0 + arm}" stroke="{col2}" stroke-opacity="{op}"/>'
        f'<path d="M{x0},{y1 - arm} V{y1} H{x0 + arm}" stroke="{col2}" stroke-opacity="{op}"/>'
        f'<path d="M{x1 - arm},{y1} H{x1} V{y1 - arm}" stroke="{col1}" stroke-opacity="{op}"/>'
        f"</g>"
        f"{four_point_star(x0 + 3.5, y0 + 3.5, 2.3, col1, op * 1.1)}"
        f"{four_point_star(x1 - 3.5, y1 - 3.5, 2.3, col2, op * 1.1)}"
    )


def starfield_constellation(seed: int, w: int, h: int, count: int = 16) -> str:
    """Deterministic cosmic stardust + twinkling 4-point stars + faint constellation threads."""
    els: list[str] = []
    palette = ("#67E8F9", "#C4B5FD", "#FF9ED2", "#FDE68A", "#E0F2FE")
    pts: list[tuple[int, int]] = []
    for i in range(count):
        hx = ((seed * 137 + i * 193 + 47) % max(40, w - 44)) + 22
        hy = ((seed * 97 + i * 151 + 31) % max(30, h - 32)) + 16
        pts.append((hx, hy))
        col = palette[(i + seed) % len(palette)]
        if i < 3:
            dur = f"{3.1 + (i + seed % 3) * 0.85:.1f}s"
            els.append(four_point_star(hx, hy, 2.8 + (i % 2) * 0.9, col, 0.65, dur))
        else:
            r = 0.75 + ((i * 37 + seed) % 4) * 0.24
            op = 0.12 + ((i * 23) % 5) * 0.045
            els.append(f'<circle cx="{hx}" cy="{hy}" r="{r:.2f}" fill="{col}" opacity="{op:.2f}"/>')
    # Connect 2 faint constellation lines
    if len(pts) >= 5:
        els.insert(
            0,
            f'<path d="M{pts[0][0]},{pts[0][1]} L{pts[2][0]},{pts[2][1]} L{pts[4][0]},{pts[4][1]}" '
            f'fill="none" stroke="#67E8F9" stroke-opacity="0.06" stroke-width="0.8" stroke-dasharray="2 4"/>'
        )
    return "".join(els)


def astrolabe_wheel_svg(cx: float, cy: float, r_outer: float) -> str:
    """Dual counter-rotating trigonometric sacred astrolabe wheel with 36 degree ticks & orbital pearls."""
    ticks: list[str] = []
    for deg in range(0, 360, 10):
        rad = math.radians(deg)
        inner_r = r_outer - (9 if deg % 30 == 0 else 4.5)
        x1 = cx + inner_r * math.cos(rad)
        y1 = cy + inner_r * math.sin(rad)
        x2 = cx + r_outer * math.cos(rad)
        y2 = cy + r_outer * math.sin(rad)
        op = 0.34 if deg % 30 == 0 else 0.16
        ticks.append(
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#7DD3FC" stroke-opacity="{op}" stroke-width="1"/>'
        )
    r_mid = r_outer * 0.84
    r_in = r_outer * 0.68
    # Inscribed sacred diamond/compass points on inner counter-rotating ring
    d_pts = " ".join(
        f"{cx + r_mid * math.cos(math.radians(a)):.1f},{cy + r_mid * math.sin(math.radians(a)):.1f}"
        for a in (0, 90, 180, 270)
    )
    return (
        f"<g>"
        f'<circle cx="{cx}" cy="{cy}" r="{r_in:.1f}" fill="none" stroke="#67E8F9" stroke-opacity="0.14" stroke-width="1"/>'
        f"<g>"
        f'<animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="92s" repeatCount="indefinite"/>'
        f'<circle cx="{cx}" cy="{cy}" r="{r_outer:.1f}" fill="none" stroke="#67E8F9" stroke-opacity="0.18" stroke-width="1"/>'
        f"{''.join(ticks)}"
        f"{four_point_star(cx, cy - r_outer, 4.6, '#67E8F9', 0.85)}"
        f"{four_point_star(cx + r_outer, cy, 4.0, '#FF8EC4', 0.80)}"
        f"{four_point_star(cx, cy + r_outer, 4.6, '#C4B5FD', 0.85)}"
        f"{four_point_star(cx - r_outer, cy, 4.0, '#FDE68A', 0.80)}"
        f"</g>"
        f"<g>"
        f'<animateTransform attributeName="transform" type="rotate" from="360 {cx} {cy}" to="0 {cx} {cy}" dur="64s" repeatCount="indefinite"/>'
        f'<circle cx="{cx}" cy="{cy}" r="{r_mid:.1f}" fill="none" stroke="#FF8EC4" stroke-opacity="0.18" stroke-width="1.1" stroke-dasharray="5 9 22 9"/>'
        f'<polygon points="{d_pts}" fill="none" stroke="#C4B5FD" stroke-opacity="0.12" stroke-width="0.9"/>'
        f'<circle cx="{cx + r_mid:.1f}" cy="{cy:.1f}" r="2.6" fill="#FDE68A" opacity="0.8"/>'
        f'<circle cx="{cx - r_mid:.1f}" cy="{cy:.1f}" r="2.6" fill="#39C5BB" opacity="0.8"/>'
        f"</g>"
        f"</g>"
    )


def shooting_meteors_svg(grad_id: str, coords: list[tuple[int, int, str, str]]) -> str:
    """Animated shooting stars streaking gracefully across the upper cosmos."""
    els: list[str] = []
    for sx, sy, dur, beg in coords:
        els.append(
            f'<g opacity="0">'
            f'<line x1="0" y1="0" x2="68" y2="-24" stroke="url(#{grad_id})" stroke-width="1.8" stroke-linecap="round"/>'
            f'<circle cx="0" cy="0" r="1.8" fill="#FFFFFF"/>'
            f'<animateTransform attributeName="transform" type="translate" '
            f'values="{sx},{sy}; {sx - 190},{sy + 68}; {sx - 190},{sy + 68}" keyTimes="0;0.24;1" dur="{dur}" begin="{beg}" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;0.92;0;0" keyTimes="0;0.08;0.24;1" dur="{dur}" begin="{beg}" repeatCount="indefinite"/>'
            f"</g>"
        )
    return "".join(els)


def bezier_sparkline_svg(
    values: list[int], x: float, y: float, w: float, h: float, stroke_col: str, fill_grad_id: str
) -> str:
    """Smooth Catmull-Rom / cubic Bezier area curve for real 16-week contribution velocity."""
    vals = values if len(values) >= 2 else [0, 1, 0, 1]
    vmax = max(max(vals), 1)
    n = len(vals)
    pts: list[tuple[float, float]] = []
    for i, v in enumerate(vals):
        px = x + (i / (n - 1)) * w
        py = y + h - (v / vmax) * (h - 6) - 3
        pts.append((px, py))

    path_d = [f"M {pts[0][0]:.1f},{pts[0][1]:.1f}"]
    for i in range(n - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        cx1 = x0 + (x1 - x0) * 0.45
        cx2 = x1 - (x1 - x0) * 0.45
        path_d.append(f"C {cx1:.1f},{y0:.1f} {cx2:.1f},{y1:.1f} {x1:.1f},{y1:.1f}")
    line_d = " ".join(path_d)
    area_d = f"{line_d} L {pts[-1][0]:.1f},{y + h:.1f} L {pts[0][0]:.1f},{y + h:.1f} Z"
    peak_idx = max(range(n), key=lambda idx: vals[idx])
    pkx, pky = pts[peak_idx]
    lx, ly = pts[-1]
    return (
        f'<path d="{area_d}" fill="url(#{fill_grad_id})"/>'
        f'<path d="{line_d}" fill="none" stroke="{stroke_col}" stroke-width="1.8" stroke-linecap="round"/>'
        f'<circle cx="{pkx:.1f}" cy="{pky:.1f}" r="2.5" fill="#FF8EC4"/>'
        f'<circle cx="{lx:.1f}" cy="{ly:.1f}" r="2.6" fill="#FFFFFF">'
        f'<animate attributeName="r" values="2;3.6;2" dur="2.2s" repeatCount="indefinite"/>'
        f"</circle>"
    )


def domain_watermark_svg(kind: str, cx: float, cy: float, color: str, scale: float = 1.0) -> str:
    """Subtle sacred-geometry watermark emblem on the right background of collectible SSR/EX cards."""
    if kind == "neural":
        body = (
            '<circle cx="0" cy="0" r="36" stroke-dasharray="4 6"/>'
            '<polygon points="0,-28 24,-14 24,14 0,28 -24,14 -24,-14"/>'
            '<line x1="0" y1="-28" x2="0" y2="28"/><line x1="-24" y1="-14" x2="24" y2="14"/><line x1="24" y1="-14" x2="-24" y2="14"/>'
            '<circle cx="0" cy="0" r="6" fill="currentColor" fill-opacity="0.3"/>'
        )
    elif kind == "crystal":
        body = (
            '<polygon points="0,-36 32,0 0,36 -32,0"/>'
            '<polygon points="0,-26 26,0 0,26 -26,0" transform="rotate(45)"/>'
            '<circle cx="0" cy="0" r="14"/>'
        )
    elif kind == "radar":
        body = (
            '<circle cx="0" cy="0" r="34"/><circle cx="0" cy="0" r="22" stroke-dasharray="5 5"/><circle cx="0" cy="0" r="10"/>'
            '<line x1="-38" y1="0" x2="38" y2="0"/><line x1="0" y1="-38" x2="0" y2="38"/>'
        )
    elif kind == "chip":
        body = (
            '<rect x="-22" y="-22" width="44" height="44" rx="7"/>'
            '<rect x="-11" y="-11" width="22" height="22" rx="3"/>'
            '<path d="M-12,-32 V-22 M0,-32 V-22 M12,-32 V-22 M-12,22 V32 M0,22 V32 M12,22 V32 '
            'M-32,-12 H-22 M-32,0 H-22 M-32,12 H-22 M22,-12 H32 M22,0 H32 M22,12 H32"/>'
        )
    elif kind == "helix":
        body = (
            '<ellipse cx="0" cy="0" rx="34" ry="13" transform="rotate(28)"/>'
            '<ellipse cx="0" cy="0" rx="34" ry="13" transform="rotate(-28)"/>'
            '<circle cx="0" cy="0" r="28" stroke-dasharray="3 7"/>'
        )
    else:  # fleet / cosmos
        body = (
            '<circle cx="0" cy="0" r="32" stroke-dasharray="8 5"/>'
            '<ellipse cx="0" cy="0" rx="38" ry="14" transform="rotate(-22)"/>'
            '<polygon points="0,-18 16,10 -16,10"/>'
        )
    return (
        f'<g transform="translate({cx:.1f},{cy:.1f}) scale({scale:.2f})" '
        f'stroke="{color}" color="{color}" stroke-opacity="0.11" stroke-width="1.35" fill="none">'
        f"{body}</g>"
    )


def holographic_surface_defs(prefix: str, accent1: str, accent2: str, accent3: str = "#C4B5FD") -> str:
    """Shared holographic obsidian-aurora surface + pearlescent specular rim gradients."""
    return f'''
    <linearGradient id="{prefix}Bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#0C1428"/>
      <stop offset="52%" stop-color="#080D1B"/>
      <stop offset="100%" stop-color="#0D0B1E"/>
    </linearGradient>
    <radialGradient id="{prefix}OrbA" cx="0.12" cy="0.08" r="0.68">
      <stop offset="0%" stop-color="{accent1}" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="{accent1}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="{prefix}OrbB" cx="0.90" cy="0.92" r="0.65">
      <stop offset="0%" stop-color="{accent2}" stop-opacity="0.13"/>
      <stop offset="100%" stop-color="{accent2}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="{prefix}Foil" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{accent1}"/>
      <stop offset="50%" stop-color="{accent3}"/>
      <stop offset="100%" stop-color="{accent2}"/>
    </linearGradient>
    <linearGradient id="{prefix}Rim" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{accent1}" stop-opacity="0.62"/>
      <stop offset="36%" stop-color="#FFFFFF" stop-opacity="0.22"/>
      <stop offset="68%" stop-color="{accent3}" stop-opacity="0.32"/>
      <stop offset="100%" stop-color="{accent2}" stop-opacity="0.54"/>
    </linearGradient>
    <linearGradient id="{prefix}Glint" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>
      <stop offset="28%" stop-color="#FFFFFF" stop-opacity="0.38"/>
      <stop offset="72%" stop-color="#E0F2FE" stop-opacity="0.20"/>
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>
    </linearGradient>'''


# ============================================================================
# 1. HERO KEY VISUAL (DESKTOP 844x424 / TABLET 760x412 / MOBILE 540x688)
# ============================================================================

def build_hero_svg(stats: dict[str, Any], hero_b64: str, variant: str = "desktop") -> str:
    total_ops = f"{stats['total_contributions']:,}"
    commits_sub = f"{stats['total_commits']:,} COMMITS"
    pulse_16w = f"{stats['recent_contributions']:,}"
    streak_n = stats.get("streak", 0)
    active_sub = f"🔥 {streak_n}D · {stats['active_days']}D ACTIVE" if streak_n >= 2 else f"{stats['active_days']}D ACTIVE"
    repos_n = str(stats["original_repos"])
    branches_sub = f"{stats['total_branches']} BRANCHES"
    peak_n = str(stats["peak_day"])
    vel_7d = f"7D +{stats['last_7d_ops']} OPS"
    weekly = stats.get("weekly_totals") or [2, 6, 12, 8, 22, 4, 2, 5, 18, 45, 38, 16, 28, 65, 82, 54]

    if variant == "mobile":
        # Bespoke Vertical Anime Poster for Phones (intrinsic width=680 -> 100% phone bleed, viewBox 540x692)
        art_el = (
            f'<image href="data:image/jpeg;base64,{hero_b64}" x="0" y="0" width="540" height="350" preserveAspectRatio="xMaxYMid slice"/>'
            if hero_b64
            else ""
        )
        mini_wave = bezier_sparkline_svg(weekly, 134, 22, 96, 36, "#67E8F9", "hmWave")
        cards_m = [
            (28,  496, "1Y IMPACT",  total_ops, commits_sub,  "#39C5BB", "#67E8F9", ""),
            (276, 496, "16W PULSE",  pulse_16w, active_sub,   "#38BDF8", "#E0F2FE", mini_wave),
            (28,  588, "PORTFOLIO",  repos_n,   branches_sub, "#C4B5FD", "#EDE9FE", ""),
            (276, 588, "PEAK BURST", peak_n,    vel_7d,       "#FF8EC4", "#FDE68A", ""),
        ]
        hud_m = []
        for hx, hy, lbl, big, sub, sc, vc, extra in cards_m:
            hud_m.append(
                f'<g transform="translate({hx},{hy})">'
                f'<rect width="236" height="80" rx="13" fill="#0B1326" fill-opacity="0.90" stroke="{sc}" stroke-opacity="0.52" stroke-width="1.2"/>'
                f'<rect x="14" y="0" width="54" height="2.4" rx="1.2" fill="{sc}"/>'
                f"{extra}"
                f'<text x="16" y="23" font-family="{FONT_MONO}" font-size="11" font-weight="800" fill="#94A3B8" letter-spacing="1">{esc(lbl)}</text>'
                f'<text x="16" y="53" font-family="{FONT_MONO}" font-size="27" font-weight="900" fill="{vc}">{esc(big)}</text>'
                f'<text x="16" y="70" font-family="{FONT_MONO}" font-size="10.8" font-weight="700" fill="{sc}">{esc(sub)}</text>'
                f"</g>"
            )

        return f'''<svg xmlns="http://www.w3.org/2000/svg" width="680" height="871" viewBox="0 0 540 692" role="img" aria-label="Cndoin — Starlight Observatory Mobile Poster">
  <title>CNDOIN // CELESTIAL OBSERVATORY</title>
  <defs>
    <clipPath id="hmClip"><rect width="540" height="692" rx="20"/></clipPath>
    <linearGradient id="hmFade" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#050812" stop-opacity="0.22"/>
      <stop offset="46%" stop-color="#060B18" stop-opacity="0.35"/>
      <stop offset="78%" stop-color="#060B18" stop-opacity="0.96"/>
      <stop offset="100%" stop-color="#070B17" stop-opacity="1"/>
    </linearGradient>
    <linearGradient id="hmLeft" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#050812" stop-opacity="0.86"/>
      <stop offset="48%" stop-color="#050812" stop-opacity="0.20"/>
      <stop offset="100%" stop-color="#050812" stop-opacity="0.05"/>
    </linearGradient>
    <linearGradient id="hmPrism" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#39C5BB"/><stop offset="50%" stop-color="#C4B5FD"/><stop offset="100%" stop-color="#FF8EC4"/>
    </linearGradient>
    <linearGradient id="hmWord" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#FFFFFF"/><stop offset="55%" stop-color="#E0F2FE"/>
      <stop offset="100%" stop-color="#7DD3FC">
        <animate attributeName="stop-color" values="#7DD3FC;#C4B5FD;#FF9ED2;#7DD3FC" dur="8s" repeatCount="indefinite"/>
      </stop>
    </linearGradient>
    <linearGradient id="hmMeteor" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#FFFFFF"/><stop offset="40%" stop-color="#67E8F9" stop-opacity="0.7"/><stop offset="100%" stop-color="#FF8EC4" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="hmWave" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#67E8F9" stop-opacity="0.28"/><stop offset="100%" stop-color="#67E8F9" stop-opacity="0"/>
    </linearGradient>
    <radialGradient id="hmAurora" cx="0.15" cy="0.85" r="0.75">
      <stop offset="0%" stop-color="#39C5BB" stop-opacity="0.16"/><stop offset="100%" stop-color="#39C5BB" stop-opacity="0"/>
    </radialGradient>
    <filter id="hmAura" x="-25%" y="-50%" width="150%" height="200%"><feGaussianBlur stdDeviation="10"/></filter>
  </defs>
  <g clip-path="url(#hmClip)">
    <rect width="540" height="692" fill="#060A16"/>
    {art_el}
    <rect width="540" height="356" fill="url(#hmLeft)"/>
    <rect width="540" height="365" fill="url(#hmFade)"/>
    <rect width="540" height="692" fill="url(#hmAurora)"/>
    {astrolabe_wheel_svg(390, 155, 138)}
    {shooting_meteors_svg("hmMeteor", [(260, 42, "7.5s", "-1s"), (450, 28, "10.5s", "-4s")])}
    {starfield_constellation(7, 540, 692, 16)}

    <g transform="translate(28, 24)">
      <rect width="188" height="30" rx="15" fill="#091224" fill-opacity="0.84" stroke="#39C5BB" stroke-opacity="0.65"/>
      <circle cx="17" cy="15" r="4.2" fill="#39C5BB"><animate attributeName="opacity" values="1;0.25;1" dur="2s" repeatCount="indefinite"/></circle>
      <text x="30" y="19.5" font-family="{FONT_MONO}" font-size="11.8" font-weight="800" fill="#A5F3FC" letter-spacing="0.8">OBSERVATORY · LIVE</text>
      <rect x="198" y="0" width="138" height="30" rx="15" fill="#091224" fill-opacity="0.82" stroke="#C4B5FD" stroke-opacity="0.45"/>
      <text x="267" y="19.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" fill="#EDE9FE">DEZHAO · LINDZ</text>
    </g>

    <g transform="translate(28, 286)">
      <text x="2" y="0" font-family="{FONT_MONO}" font-size="12" font-weight="800" fill="#FF8EC4" letter-spacing="2.2">✦ STARLIGHT ARCHIVE // UTC+8</text>
      <text x="0" y="64" font-family="{FONT_SANS}" font-size="64" font-weight="900" fill="#39C5BB" opacity="0.28" filter="url(#hmAura)" letter-spacing="3">CNDOIN</text>
      <text x="0" y="64" font-family="{FONT_SANS}" font-size="64" font-weight="900" fill="url(#hmWord)" letter-spacing="3">CNDOIN</text>
      <rect x="302" y="26" width="84" height="26" rx="8" fill="#C4B5FD" fill-opacity="0.18" stroke="#C4B5FD" stroke-opacity="0.58"/>
      <text x="344" y="43.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="11.8" font-weight="800" fill="#F3E8FF">EX · ARCH</text>
      <text x="2" y="92" font-family="{FONT_MONO}" font-size="12.4" font-weight="700" fill="#67E8F9" letter-spacing="0.9">AI AGENTS ✦ LEAN 4 PROOF ✦ REVERSE ENG ✦ COSMOS</text>
    </g>

    <g transform="translate(28, 404)">
      <rect width="484" height="72" rx="13" fill="#0B1326" fill-opacity="0.88" stroke="#25395C"/>
      <rect x="0" y="10" width="4" height="52" rx="2" fill="url(#hmPrism)"/>
      <text x="18" y="30" font-family="{FONT_SANS}" font-size="16" font-weight="700" fill="#F8FAFC">「技術は誰の手にも届くために」</text>
      <text x="18" y="54" font-family="{FONT_MONO}" font-size="12.2" fill="#9EB0C9">Technology is never out of reach — built for everyone.</text>
    </g>

    {''.join(hud_m)}
    {sacred_corner_filigree(0, 0, 540, 692)}
    <rect width="540" height="3.5" fill="url(#hmPrism)"/>
    <rect x="0.75" y="0.75" width="538.5" height="690.5" rx="20" fill="none" stroke="url(#hmPrism)" stroke-opacity="0.55" stroke-width="1.5"/>
  </g>
</svg>
'''

    # Desktop (844x424) & Tablet Widescreen (intrinsic 1220, viewBox 780x416)
    is_tab = variant == "tablet"
    vw = 780 if is_tab else 844
    vh = 416 if is_tab else 424
    out_w = 1220 if is_tab else 824
    out_h = round(out_w * vh / vw)
    astro_cx = 602 if is_tab else 652
    left_x = 34 if is_tab else 38
    box_w = 452 if is_tab else 472

    art_el = (
        f'<image href="data:image/jpeg;base64,{hero_b64}" x="0" y="0" width="{vw}" height="{vh}" preserveAspectRatio="xMaxYMid slice"/>'
        if hero_b64
        else ""
    )

    motes = [
        (astro_cx - 140, vh - 46, 2.4, "#67E8F9", "6.8s", "-1.2s"),
        (astro_cx - 88,  vh - 30, 2.0, "#FF8EC4", "7.8s", "-3.5s"),
        (astro_cx - 32,  vh - 60, 2.6, "#39C5BB", "6.2s", "-0.8s"),
        (astro_cx + 35,  vh - 34, 2.2, "#FDE68A", "7.4s", "-4.1s"),
        (astro_cx + 95,  vh - 54, 2.5, "#C4B5FD", "6.9s", "-2.3s"),
        (astro_cx + 145, vh - 40, 2.0, "#FF8EC4", "8.2s", "-5.0s"),
    ]
    mote_els = [
        f'<circle cx="{x}" cy="{y}" r="{r}" fill="{col}" filter="url(#hdGlow)" opacity="0">'
        f'<animate attributeName="cy" values="{y};{y - 180};{y - 290}" dur="{dur}" begin="{beg}" repeatCount="indefinite"/>'
        f'<animate attributeName="cx" values="{x};{x + 15};{x - 9}" dur="{dur}" begin="{beg}" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values="0;0.9;0.55;0" dur="{dur}" begin="{beg}" repeatCount="indefinite"/>'
        f"</circle>"
        for x, y, r, col, dur, beg in motes
    ]

    petals = [
        (astro_cx - 95, -10, "9.8s", "-2.0s", "0.76"),
        (astro_cx + 55, -14, "11.4s", "-5.5s", "0.68"),
        (astro_cx + 145, -8, "10.5s", "-1.2s", "0.62"),
    ]
    petal_els = [
        f'<g opacity="{op}">'
        f'<path d="M 0,0 C 4,-5 10,-4 10,1 C 10,5 4,7 0,3 C -3,5 -6,2 0,0 Z" fill="#FF9ED2">'
        f'<animateTransform attributeName="transform" type="translate" values="{px},{py}; {px - 42},{py + 210}; {px - 78},{py + 435}" dur="{dur}" begin="{beg}" repeatCount="indefinite"/>'
        f"</path></g>"
        for px, py, dur, beg, op in petals
    ]

    card_w = 107 if is_tab else 112
    card_gap = 8
    mini_wave = f'<g opacity="0.72">{bezier_sparkline_svg(weekly, 75, 16, card_w - 85, 26, "#67E8F9", "hdWave")}</g>'
    hud_specs = [
        (0,                    "1Y IMPACT",  total_ops, commits_sub,  "#39C5BB", "#67E8F9", ""),
        (card_w + card_gap,    "16W PULSE",  pulse_16w, active_sub,   "#38BDF8", "#E0F2FE", mini_wave),
        ((card_w + card_gap)*2,"PORTFOLIO",  repos_n,   branches_sub, "#C4B5FD", "#EDE9FE", ""),
        ((card_w + card_gap)*3,"PEAK BURST", peak_n,    vel_7d,       "#FF8EC4", "#FDE68A", ""),
    ]
    hud_els = []
    for hx, label, big_val, sub_val, sc, vc, extra in hud_specs:
        hud_els.append(
            f'<g transform="translate({hx}, 0)">'
            f'<rect width="{card_w}" height="82" rx="12" fill="#091122" fill-opacity="0.86" stroke="{sc}" stroke-opacity="0.48" stroke-width="1.1"/>'
            f'<line x1="12" y1="0.8" x2="{card_w - 12}" y2="0.8" stroke="url(#hdGlint)" stroke-width="1.2"/>'
            f'<rect x="13" y="0" width="32" height="2.2" rx="1.1" fill="{sc}"/>'
            f"{extra}"
            f'<text x="13" y="21" font-family="{FONT_MONO}" font-size="9.5" font-weight="800" fill="#94A3B8" letter-spacing="0.8">{esc(label)}</text>'
            f'<text x="13" y="50" font-family="{FONT_MONO}" font-size="22.5" font-weight="900" fill="{vc}">{esc(big_val)}</text>'
            f'<text x="13" y="69" font-family="{FONT_MONO}" font-size="9.1" font-weight="700" fill="{sc}">{esc(sub_val)}</text>'
            f"</g>"
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{out_w}" height="{out_h}" viewBox="0 0 {vw} {vh}" role="img" aria-label="Cndoin — Astral Symphony Developer Profile">
  <title>CNDOIN // ASTRAL SYMPHONY OBSERVATORY</title>
  <defs>
    <clipPath id="hdClip"><rect width="{vw}" height="{vh}" rx="20"/></clipPath>
    <linearGradient id="hdScrim" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#050812" stop-opacity="0.98"/>
      <stop offset="44%" stop-color="#070D1C" stop-opacity="0.94"/>
      <stop offset="63%" stop-color="#080F20" stop-opacity="0.54"/>
      <stop offset="80%" stop-color="#080F20" stop-opacity="0.10"/>
      <stop offset="100%" stop-color="#080F20" stop-opacity="0.03"/>
    </linearGradient>
    <linearGradient id="hdVig" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#050812" stop-opacity="0.24"/>
      <stop offset="68%" stop-color="#050812" stop-opacity="0.04"/>
      <stop offset="100%" stop-color="#050812" stop-opacity="0.82"/>
    </linearGradient>
    <radialGradient id="hdAuroraL" cx="0.08" cy="0.18" r="0.62">
      <stop offset="0%" stop-color="#39C5BB" stop-opacity="0.15"/>
      <stop offset="60%" stop-color="#A78BFA" stop-opacity="0.06"/>
      <stop offset="100%" stop-color="#39C5BB" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="hdAuroraB" cx="0.42" cy="0.96" r="0.52">
      <stop offset="0%" stop-color="#FF8EC4" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="#FF8EC4" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="hdPrism" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#39C5BB"/>
      <stop offset="34%" stop-color="#67E8F9"/>
      <stop offset="68%" stop-color="#C4B5FD"/>
      <stop offset="100%" stop-color="#FF8EC4"/>
    </linearGradient>
    <linearGradient id="hdRim" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#39C5BB" stop-opacity="0.65"/>
      <stop offset="35%" stop-color="#FFFFFF" stop-opacity="0.25"/>
      <stop offset="70%" stop-color="#C4B5FD" stop-opacity="0.40"/>
      <stop offset="100%" stop-color="#FF8EC4" stop-opacity="0.60"/>
    </linearGradient>
    <linearGradient id="hdGlint" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>
      <stop offset="50%" stop-color="#FFFFFF" stop-opacity="0.35"/>
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="hdWord" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#FFFFFF"/>
      <stop offset="48%" stop-color="#ECFEFF"/>
      <stop offset="100%" stop-color="#7DD3FC">
        <animate attributeName="stop-color" values="#7DD3FC;#C4B5FD;#FF9ED2;#FDE68A;#7DD3FC" dur="10s" repeatCount="indefinite"/>
      </stop>
    </linearGradient>
    <linearGradient id="hdMeteor" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#FFFFFF"/>
      <stop offset="38%" stop-color="#67E8F9" stop-opacity="0.72"/>
      <stop offset="100%" stop-color="#FF8EC4" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="hdWave" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#67E8F9" stop-opacity="0.30"/>
      <stop offset="100%" stop-color="#67E8F9" stop-opacity="0"/>
    </linearGradient>
    <filter id="hdGlow" x="-60%" y="-60%" width="220%" height="220%">
      <feGaussianBlur stdDeviation="2.4" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <filter id="hdAura" x="-25%" y="-50%" width="150%" height="200%">
      <feGaussianBlur stdDeviation="11"/>
    </filter>
  </defs>

  <g clip-path="url(#hdClip)">
    <rect width="{vw}" height="{vh}" fill="#050812"/>
    {art_el}
    <rect width="{vw}" height="{vh}" fill="url(#hdScrim)"/>
    <rect width="{vw}" height="{vh}" fill="url(#hdVig)"/>
    <rect width="{vw}" height="{vh}" fill="url(#hdAuroraL)"/>
    <rect width="{vw}" height="{vh}" fill="url(#hdAuroraB)"/>

    <!-- Background Poster Outline Watermark -->
    <text x="{left_x - 4}" y="138" font-family="{FONT_SANS}" font-size="88" font-weight="900" fill="none" stroke="#67E8F9" stroke-opacity="0.045" stroke-width="1.2" letter-spacing="6">ASTRAL</text>

    <!-- Dual Counter-Rotating Sacred Astrolabe Wheel -->
    {astrolabe_wheel_svg(astro_cx, 198, 192)}

    <!-- Shooting Meteors, Stardust, Mana Motes & Sakura Petals -->
    {shooting_meteors_svg("hdMeteor", [(430, 52, "8.2s", "-1.4s"), (660, 38, "11.5s", "-5.2s"), (540, 86, "14.0s", "-8.6s")])}
    {starfield_constellation(13, vw, vh, 14)}
    {''.join(mote_els)}
    {''.join(petal_els)}

    <!-- Dual Luminous Cyan Butterflies -->
    <g transform="translate({astro_cx - 158}, 82)" opacity="0.94">
      <g filter="url(#hdGlow)">
        <animateTransform attributeName="transform" type="translate" values="0,0; 13,-14; -5,-23; 9,-8; 0,0" dur="8.4s" repeatCount="indefinite"/>
        <path d="M 0,0 C -11,-12 -20,-6 -13,3 C -17,8 -10,13 0,4 Z" fill="#39C5BB" opacity="0.88">
          <animateTransform attributeName="transform" type="scale" values="1,1; 0.30,1; 1,1" dur="0.92s" repeatCount="indefinite"/>
        </path>
        <path d="M 0,0 C 11,-12 20,-6 13,3 C 17,8 10,13 0,4 Z" fill="#A5F3FC" opacity="0.94">
          <animateTransform attributeName="transform" type="scale" values="1,1; 0.30,1; 1,1" dur="0.92s" repeatCount="indefinite"/>
        </path>
        <circle cx="0" cy="1" r="1.4" fill="#FFFFFF"/>
      </g>
    </g>

    <!-- Left Vertical Coordinate Micro-Rail -->
    <g transform="translate(17, 212) rotate(-90)">
      <text x="0" y="0" text-anchor="middle" font-family="{FONT_MONO}" font-size="8.2" font-weight="700" fill="#64748B" letter-spacing="2.2" opacity="0.72">31.23°N · STARLIGHT.01</text>
    </g>

    <!-- Top Frosted Crystal Pills -->
    <g transform="translate({left_x}, 28)">
      <rect width="182" height="27" rx="13.5" fill="#0B162B" fill-opacity="0.82" stroke="#39C5BB" stroke-opacity="0.62"/>
      <circle cx="16" cy="13.5" r="3.8" fill="#39C5BB">
        <animate attributeName="opacity" values="1;0.24;1" dur="2.1s" repeatCount="indefinite"/>
      </circle>
      <text x="28" y="17.5" font-family="{FONT_MONO}" font-size="10.8" font-weight="800" fill="#A5F3FC" letter-spacing="0.85">OBSERVATORY · LIVE</text>

      <rect x="192" y="0" width="154" height="27" rx="13.5" fill="#0B162B" fill-opacity="0.82" stroke="#C4B5FD" stroke-opacity="0.42"/>
      <text x="269" y="17.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.8" font-weight="700" fill="#EDE9FE" letter-spacing="0.7">DEZHAO · LINDZ</text>

      <rect x="356" y="0" width="96" height="27" rx="13.5" fill="#0B162B" fill-opacity="0.78" stroke="#FDE68A" stroke-opacity="0.38"/>
      <text x="404" y="17.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.4" font-weight="700" fill="#FDE68A" letter-spacing="0.6">✦ UTC+8</text>
    </g>

    <!-- Holographic Display Wordmark -->
    <g transform="translate({left_x}, 88)">
      <text x="2" y="0" font-family="{FONT_MONO}" font-size="11.2" font-weight="800" fill="#FF8EC4" letter-spacing="2.5">✦ CELESTIAL GRIMOIRE // ARCHIVE.EX</text>
      <text x="0" y="64" font-family="{FONT_SANS}" font-size="64" font-weight="900" fill="#39C5BB" opacity="0.28" filter="url(#hdAura)" letter-spacing="4">CNDOIN</text>
      <text x="0" y="64" font-family="{FONT_SANS}" font-size="64" font-weight="900" fill="url(#hdWord)" letter-spacing="4">CNDOIN</text>
      <g transform="translate(304, 27)">
        <rect width="78" height="24" rx="7" fill="#C4B5FD" fill-opacity="0.16" stroke="#C4B5FD" stroke-opacity="0.58"/>
        <text x="39" y="16" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.4" font-weight="800" fill="#F3E8FF" letter-spacing="0.9">✦ LV.EX</text>
      </g>
      <text x="2" y="91" font-family="{FONT_MONO}" font-size="11.8" font-weight="700" fill="#67E8F9" letter-spacing="1.1">AI AGENT INFRA  ✦  LEAN 4 PROOF  ✦  REVERSE ENG  ✦  COSMOS</text>
    </g>

    <!-- Liquid-Glass Manifesto Plaque -->
    <g transform="translate({left_x}, 202)">
      <rect width="{box_w}" height="66" rx="13" fill="#091224" fill-opacity="0.82" stroke="#263A5F"/>
      <line x1="16" y1="0.8" x2="{box_w - 16}" y2="0.8" stroke="url(#hdGlint)" stroke-width="1.3"/>
      <rect x="0" y="10" width="4" height="46" rx="2" fill="url(#hdPrism)"/>
      <text x="18" y="27" font-family="{FONT_SANS}" font-size="14.5" font-weight="700" fill="#F8FAFC" letter-spacing="0.4">「技術は誰の手にも届くために」</text>
      <text x="242" y="26.5" font-family="{FONT_MONO}" font-size="9.8" font-weight="700" fill="#C4B5FD" opacity="0.9">✦ MANIFESTO</text>
      <text x="18" y="49" font-family="{FONT_MONO}" font-size="11.2" fill="#9EB0C9">Technology is never out of reach — built with rigor for everyone.</text>
    </g>

    <!-- 4 Liquid-Glass Live Telemetry Capsules -->
    <g transform="translate({left_x}, 288)">
      {''.join(hud_els)}
    </g>

    {sacred_corner_filigree(0, 0, vw, vh)}
    <rect width="{vw}" height="3.2" fill="url(#hdPrism)"/>
    <rect x="0.75" y="0.75" width="{vw - 1.5}" height="{vh - 1.5}" rx="20" fill="none" stroke="url(#hdRim)" stroke-width="1.6"/>
  </g>
</svg>
'''


# ============================================================================
# 2. TELEMETRY MATRIX + WAVEFORM & 4-PILLAR GRIMOIRE (DESKTOP / TABLET / MOBILE)
# ============================================================================

def build_telemetry_svg(stats: dict[str, Any], variant: str = "desktop") -> str:
    """16-Week Crystal Heatmap + Smooth Cubic-Bezier Velocity Wave + Glowing Language Prism."""
    is_tab = variant == "tablet"
    is_mob = variant == "mobile"

    if is_tab:
        vw, vh, out_w = 760, 316, 1220
        pad_x, pad_y = 0, 4
    elif is_mob:
        vw, vh, out_w = 540, 416, 680
        pad_x, pad_y = 0, 4
    else:
        vw, vh, out_w = 420, 376, 409
        pad_x, pad_y = 2, 4

    out_h = round(out_w * vh / vw)
    cw, ch = vw - pad_x * 2, vh - pad_y * 2
    weeks = stats["recent_weeks"]
    weekly = stats.get("weekly_totals") or [sum(int(d.get("contributionCount", 0)) for d in w.get("contributionDays", [])) for w in weeks]
    today_iso = stats.get("today_iso", "")

    if is_tab:
        # Wide panoramic 2-zone tablet card: Left = 16W Heatmap, Right = Bezier Wave + Language Prism!
        cell_size, cell_gap = 16.5, 5.5
        start_x, start_y = 44, 78
    elif is_mob:
        cell_size, cell_gap = 20.5, 6.5
        start_x, start_y = 66, 114
    else:
        cell_size, cell_gap = 15.5, 5.5
        start_x, start_y = 44, 114

    step = cell_size + cell_gap
    month_names = ("", "JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC")
    month_els: list[str] = []
    last_month = -1
    last_lbl_x = -999.0
    cells: list[str] = []

    for w_idx, w in enumerate(weeks):
        days = w.get("contributionDays", [])
        cx = start_x + w_idx * step
        if days:
            m_num = dt.date.fromisoformat(days[0]["date"]).month
            for d_item in days:
                dd = dt.date.fromisoformat(d_item["date"])
                if dd.day <= 7:
                    m_num = dd.month
                    break
            if m_num != last_month and cx - last_lbl_x >= step * 1.7:
                month_els.append(
                    f'<text x="{cx:.1f}" y="{start_y - 8}" font-family="{FONT_MONO}" font-size="{10.5 if is_mob else 9.2}" font-weight="700" fill="#7C8EA6">{month_names[m_num]}</text>'
                )
                last_lbl_x = cx
            last_month = m_num

        present_slots: set[int] = set()
        for day in days[:7]:
            d_obj = dt.date.fromisoformat(day["date"])
            d_idx = (d_obj.weekday() + 1) % 7
            present_slots.add(d_idx)
            cnt = int(day.get("contributionCount", 0))
            if cnt == 0:
                fill, hi = "#111A2E", False
            elif cnt <= 3:
                fill, hi = "#16505C", False
            elif cnt <= 10:
                fill, hi = "#2CC4B8", False
            elif cnt <= 25:
                fill, hi = "#67E8F9", True
            else:
                fill, hi = "#FF8EC4", True
            cy = start_y + d_idx * step
            cells.append(
                f'<rect x="{cx:.1f}" y="{cy:.1f}" width="{cell_size}" height="{cell_size}" rx="4" fill="{fill}">'
                f'<title>{esc(day["date"])}: {cnt} contributions</title></rect>'
            )
            if hi:
                cells.append(
                    f'<line x1="{cx + 2.5:.1f}" y1="{cy + 1.4:.1f}" x2="{cx + cell_size - 2.5:.1f}" y2="{cy + 1.4:.1f}" stroke="#FFFFFF" stroke-opacity="0.45" stroke-width="1" stroke-linecap="round"/>'
                )
            if day["date"] == today_iso:
                cells.append(
                    f'<rect x="{cx - 1.5:.1f}" y="{cy - 1.5:.1f}" width="{cell_size + 3:.1f}" height="{cell_size + 3:.1f}" rx="5" fill="none" stroke="#FFFFFF" stroke-width="1.5">'
                    f'<animate attributeName="stroke-opacity" values="1;0.25;1" dur="2.1s" repeatCount="indefinite"/>'
                    f"</rect>"
                )

        if w_idx == len(weeks) - 1 and len(present_slots) < 7:
            for d_idx in range(7):
                if d_idx not in present_slots:
                    cy = start_y + d_idx * step
                    cells.append(
                        f'<rect x="{cx:.1f}" y="{cy:.1f}" width="{cell_size}" height="{cell_size}" rx="4" fill="#0C1323" stroke="#1C2A46" stroke-width="0.8" stroke-dasharray="2 2" opacity="0.5"/>'
                    )

    weekday_els = [
        f'<text x="{start_x - 16}" y="{start_y + row * step + cell_size * 0.74:.1f}" font-family="{FONT_MONO}" font-size="{10.2 if is_mob else 9}" font-weight="700" fill="#64748B">{lbl}</text>'
        for row, lbl in ((1, "M"), (3, "W"), (5, "F"))
    ]

    streak_n = stats.get("streak", 0)
    right_stat = f"{stats['active_days']} DAYS · {stats['recent_contributions']} OPS"
    if streak_n >= 2:
        right_stat = f"🔥 {streak_n}D · {stats['active_days']} DAYS · {stats['recent_contributions']} OPS"

    langs = stats["languages"]
    total_pct = sum(p for _, p, _ in langs) or 100.0

    if is_tab:
        # Right half of Tablet card (x=418..734): Smooth Bezier Wave card + Language Spectrum!
        wave_box = (
            f'<rect x="418" y="66" width="316" height="96" rx="12" fill="#0B1325" fill-opacity="0.85" stroke="#1F3152"/>'
            f'<text x="432" y="85" font-family="{FONT_MONO}" font-size="9.8" font-weight="800" fill="#67E8F9" letter-spacing="0.8">16-WEEK VELOCITY WAVE</text>'
            f'<text x="720" y="85" text-anchor="end" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" fill="#FF9ED2">7D +{stats["last_7d_ops"]} OPS</text>'
            f'{bezier_sparkline_svg(weekly, 432, 95, 288, 56, "#67E8F9", "telWave")}'
        )
        bar_x, bar_y, bar_w = 418, 198, 316
        leg_x0, leg_y0, leg_dx = 418, 234, 108
    else:
        wave_w = cw - 48
        wave_h = 36 if is_mob else 34
        wave_y = 58
        wave_box = bezier_sparkline_svg(weekly, pad_x + 24, wave_y, wave_w, wave_h, "#67E8F9", "telWave")
        bar_x = pad_x + 24
        bar_y = (324 if is_mob else 284)
        bar_w = cw - 48
        leg_x0 = bar_x
        leg_y0 = bar_y + 32
        leg_dx = (bar_w / 3.0)

    bar_segs: list[str] = []
    cur_x = float(bar_x)
    for idx, (_, pct, col) in enumerate(langs):
        seg_w = (pct / total_pct) * bar_w
        if idx == len(langs) - 1:
            seg_w = max(3.0, bar_x + bar_w - cur_x)
        bar_segs.append(
            f'<rect x="{cur_x:.1f}" y="{bar_y}" width="{max(3.0, seg_w - 2.4):.1f}" height="10" rx="4" fill="{col}"/>'
        )
        cur_x += seg_w

    legend_els: list[str] = []
    for idx, (lname, pct, col) in enumerate(langs[:6]):
        row = idx // 3
        c = idx % 3
        lx = leg_x0 + c * leg_dx
        ly = leg_y0 + row * (24 if is_mob else 21)
        pct_str = f"{pct:.1f}%" if pct < 10 else f"{pct:.0f}%"
        f_sz = 11.0 if is_mob else 9.6
        legend_els.append(
            f'<circle cx="{lx + 4:.1f}" cy="{ly - 3.8:.1f}" r="3.6" fill="{col}"/>'
            f'<text x="{lx + 12:.1f}" y="{ly:.1f}" font-family="{FONT_MONO}" font-size="{f_sz}" font-weight="600" fill="#E2E8F0">{esc(lname)}</text>'
            f'<text x="{lx + leg_dx - 10:.1f}" y="{ly:.1f}" text-anchor="end" font-family="{FONT_MONO}" font-size="{f_sz - 0.3:.1f}" font-weight="700" fill="#94A3B8">{pct_str}</text>'
        )

    spec_lbl_y = bar_y - 9
    legend_scale_x = bar_x + bar_w - 114

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{out_w}" height="{out_h}" viewBox="0 0 {vw} {vh}" role="img" aria-label="Cndoin 16-Week Starlight Matrix and Languages">
  <title>STARLIGHT MATRIX &amp; LANGUAGES // CNDOIN</title>
  <defs>
    <clipPath id="telClip"><rect x="{pad_x}" y="{pad_y}" width="{cw}" height="{ch}" rx="18"/></clipPath>
    {holographic_surface_defs("tel", "#39C5BB", "#FF8EC4", "#67E8F9")}
    <linearGradient id="telWave" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#39C5BB" stop-opacity="0.28"/>
      <stop offset="100%" stop-color="#39C5BB" stop-opacity="0"/>
    </linearGradient>
  </defs>

  <g clip-path="url(#telClip)">
    <rect x="{pad_x}" y="{pad_y}" width="{cw}" height="{ch}" fill="url(#telBg)"/>
    <rect x="{pad_x}" y="{pad_y}" width="{cw}" height="{ch}" fill="url(#telOrbA)"/>
    <rect x="{pad_x}" y="{pad_y}" width="{cw}" height="{ch}" fill="url(#telOrbB)"/>
    {starfield_constellation(19, vw, vh, 12)}
    <rect x="{pad_x}" y="{pad_y}" width="{cw}" height="3" fill="url(#telFoil)"/>

    <rect x="{pad_x + 22}" y="{pad_y + 18}" width="162" height="25" rx="12.5" fill="#39C5BB" fill-opacity="0.15" stroke="#39C5BB" stroke-opacity="0.58"/>
    <text x="{pad_x + 103}" y="{pad_y + 34.5}" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.8" font-weight="800" fill="#A5F3FC" letter-spacing="0.9">✦ MATRIX // 16W</text>
    <text x="{pad_x + cw - 22}" y="{pad_y + 34.5}" text-anchor="end" font-family="{FONT_MONO}" font-size="{11.2 if is_mob else 10.4}" font-weight="700" fill="#CBD5E1">{esc(right_stat)}</text>

    {wave_box}
    {''.join(month_els)}
    {''.join(weekday_els)}
    {''.join(cells)}

    <text x="{bar_x}" y="{spec_lbl_y}" font-family="{FONT_MONO}" font-size="10" font-weight="800" fill="#94A3B8" letter-spacing="0.9">LANGUAGE SPECTRUM</text>
    <g transform="translate({legend_scale_x:.1f}, {spec_lbl_y - 8.5:.1f})">
      <text x="-6" y="8.5" text-anchor="end" font-family="{FONT_MONO}" font-size="8.6" font-weight="700" fill="#94A3B8">TODAY ◎</text>
      <rect x="2" y="0" width="9" height="9" rx="2.2" fill="#111A2E"/>
      <rect x="14" y="0" width="9" height="9" rx="2.2" fill="#16505C"/>
      <rect x="26" y="0" width="9" height="9" rx="2.2" fill="#2CC4B8"/>
      <rect x="38" y="0" width="9" height="9" rx="2.2" fill="#67E8F9"/>
      <rect x="50" y="0" width="9" height="9" rx="2.2" fill="#FF8EC4"/>
      <text x="64" y="8.5" font-family="{FONT_MONO}" font-size="8.8" font-weight="800" fill="#FF9ED2">PEAK</text>
    </g>

    {''.join(bar_segs)}
    {''.join(legend_els)}
    {sacred_corner_filigree(pad_x, pad_y, cw, ch, "#39C5BB", "#67E8F9", 0.34)}
  </g>
  <line x1="{pad_x + 24}" y1="{pad_y + 0.8}" x2="{pad_x + cw - 24}" y2="{pad_y + 0.8}" stroke="url(#telGlint)" stroke-width="1.4"/>
  <rect x="{pad_x + 0.75}" y="{pad_y + 0.75}" width="{cw - 1.5}" height="{ch - 1.5}" rx="18" fill="none" stroke="url(#telRim)" stroke-width="1.5"/>
</svg>
'''


def build_loadout_svg(stats: dict[str, Any] | None = None, variant: str = "desktop") -> str:
    """4-Pillar Arcane Grimoire with tinted holographic washes & sacred geometry emblems."""
    is_tab = variant == "tablet"
    is_mob = variant == "mobile"
    if is_tab:
        vw, vh, out_w = 760, 232, 1220
        pad_x, pad_y = 0, 4
    elif is_mob:
        vw, vh, out_w = 540, 386, 680
        pad_x, pad_y = 0, 4
    else:
        vw, vh, out_w = 420, 376, 409
        pad_x, pad_y = 2, 4

    out_h = round(out_w * vh / vw)
    cw, ch = vw - pad_x * 2, vh - pad_y * 2

    pc = (stats or {}).get("pillar_counts") or {"agent": 10, "verify": 4, "science": 7, "edge": 5}
    total_repos = (stats or {}).get("original_repos") or sum(pc.values())

    icon_agent = (
        '<polygon points="18,4 30,11 30,25 18,32 6,25 6,11" fill="none" stroke="#39C5BB" stroke-width="1.5"/>'
        '<circle cx="18" cy="18" r="3.8" fill="#67E8F9"><animate attributeName="opacity" values="1;0.35;1" dur="2.6s" repeatCount="indefinite"/></circle>'
        '<path d="M18,4 V14 M30,25 L21,20 M6,25 L15,20" stroke="#67E8F9" stroke-width="1.2"/>'
    )
    icon_verify = (
        '<polygon points="18,3 33,18 18,33 3,18" fill="none" stroke="#C4B5FD" stroke-width="1.5"/>'
        '<polygon points="18,9.5 26.5,18 18,26.5 9.5,18" fill="#C4B5FD" fill-opacity="0.24" stroke="#F3E8FF" stroke-width="1.1"/>'
    )
    icon_science = (
        '<circle cx="18" cy="18" r="4.6" fill="#091122" stroke="#67E8F9" stroke-width="1.5"/>'
        '<ellipse cx="18" cy="18" rx="14" ry="6" transform="rotate(-24 18 18)" fill="none" stroke="#67E8F9" stroke-width="1.3"/>'
        '<circle cx="28" cy="13" r="2.1" fill="#FDE68A"/>'
    )
    icon_edge = (
        '<rect x="8" y="8" width="20" height="20" rx="4" fill="none" stroke="#FF8EC4" stroke-width="1.5"/>'
        '<rect x="13.5" y="13.5" width="9" height="9" rx="2" fill="#FF8EC4" fill-opacity="0.48"/>'
        '<path d="M13,3.5 V8 M23,3.5 V8 M13,28 V32.5 M23,28 V32.5 M3.5,13 H8 M3.5,23 H8 M28,13 H32.5 M28,23 H32.5" stroke="#FFC2E2" stroke-width="1.2" stroke-linecap="round"/>'
    )

    domains = [
        ("01", "AI AGENTS & MEMORY", "#39C5BB", pc.get("agent", 0), icon_agent,
         "CortexDB 确定性记忆 · SeekFleet 控制面 · DSH 插件"),
        ("02", "FORMAL PROOF & VERIFY", "#C4B5FD", pc.get("verify", 0), icon_verify,
         "Erdős #1108 Lean 4 证明 · Touchstone · Vacuity"),
        ("03", "REVERSE & ASTRO / BIO", "#67E8F9", pc.get("science", 0), icon_science,
         "re-perception 38 命令逆向 · 黑洞透镜 · 41 法生信"),
        ("04", "EDGE HW & DESIGN UX", "#FF8EC4", pc.get("edge", 0), icon_edge,
         "RouterDock ESP32 触控 · Fluxora 流光 · Loupe"),
    ]

    rows: list[str] = []
    for i, (num, title, col, cnt, icon_svg, desc) in enumerate(domains):
        cnt_lbl = f"{cnt:02d} REPOS"
        if is_tab:
            # 2x2 spacious grid on Tablet!
            gx = 22 + (i % 2) * 362
            gy = 62 + (i // 2) * 76
            rw, rh = 354, 66
        else:
            gx = pad_x + 22
            gy = (66 if is_mob else 62) + i * (76 if is_mob else 74)
            rw = cw - 44
            rh = 66 if is_mob else 64

        rows.append(
            f'<g transform="translate({gx}, {gy})">'
            f'<rect width="{rw}" height="{rh}" rx="12" fill="#0E172C" fill-opacity="0.92" stroke="{col}" stroke-opacity="0.32" stroke-width="1"/>'
            f'<rect width="{min(160, rw)}" height="{rh}" rx="12" fill="{col}" fill-opacity="0.05"/>'
            f'<rect x="0" y="11" width="3.8" height="{rh - 22}" rx="1.9" fill="{col}"/>'
            f'<g transform="translate(13, {(rh - 36) / 2:.1f})">'
            f'<rect width="36" height="36" rx="9" fill="{col}" fill-opacity="0.13" stroke="{col}" stroke-opacity="0.42"/>'
            f"{icon_svg}"
            f"</g>"
            f'<text x="60" y="25.5" font-family="{FONT_MONO}" font-size="{12.8 if is_mob else 11.8}" font-weight="800" fill="#F8FAFC" letter-spacing="0.5">{num} · {esc(title)}</text>'
            f'<rect x="{rw - 74}" y="10" width="62" height="19" rx="9.5" fill="{col}" fill-opacity="0.16" stroke="{col}" stroke-opacity="0.48"/>'
            f'<text x="{rw - 43}" y="23" text-anchor="middle" font-family="{FONT_MONO}" font-size="9.2" font-weight="800" fill="{col}">{cnt_lbl}</text>'
            f'<text x="60" y="47.5" font-family="{FONT_SANS}" font-size="{12.6 if is_mob else 11.5}" font-weight="500" fill="#B0C0D8">{esc(desc)}</text>'
            f"</g>"
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{out_w}" height="{out_h}" viewBox="0 0 {vw} {vh}" role="img" aria-label="Cndoin Arcane Grimoire Core Domains">
  <title>ARCANE GRIMOIRE // CORE DOMAINS</title>
  <defs>
    <clipPath id="loadClip"><rect x="{pad_x}" y="{pad_y}" width="{cw}" height="{ch}" rx="18"/></clipPath>
    {holographic_surface_defs("load", "#C4B5FD", "#39C5BB", "#FF8EC4")}
  </defs>

  <g clip-path="url(#loadClip)">
    <rect x="{pad_x}" y="{pad_y}" width="{cw}" height="{ch}" fill="url(#loadBg)"/>
    <rect x="{pad_x}" y="{pad_y}" width="{cw}" height="{ch}" fill="url(#loadOrbA)"/>
    <rect x="{pad_x}" y="{pad_y}" width="{cw}" height="{ch}" fill="url(#loadOrbB)"/>
    {starfield_constellation(29, vw, vh, 12)}
    <rect x="{pad_x}" y="{pad_y}" width="{cw}" height="3" fill="url(#loadFoil)"/>

    <rect x="{pad_x + 22}" y="{pad_y + 18}" width="166" height="25" rx="12.5" fill="#C4B5FD" fill-opacity="0.15" stroke="#C4B5FD" stroke-opacity="0.58"/>
    <text x="{pad_x + 105}" y="{pad_y + 34.5}" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.8" font-weight="800" fill="#EDE9FE" letter-spacing="0.9">✦ GRIMOIRE // 04</text>
    <text x="{pad_x + cw - 22}" y="{pad_y + 34.5}" text-anchor="end" font-family="{FONT_MONO}" font-size="{11.2 if is_mob else 10.4}" font-weight="700" fill="#CBD5E1">{total_repos} ORIGINAL REPOS</text>

    {''.join(rows)}
    {sacred_corner_filigree(pad_x, pad_y, cw, ch, "#C4B5FD", "#FF8EC4", 0.34)}
  </g>
  <line x1="{pad_x + 24}" y1="{pad_y + 0.8}" x2="{pad_x + cw - 24}" y2="{pad_y + 0.8}" stroke="url(#loadGlint)" stroke-width="1.4"/>
  <rect x="{pad_x + 0.75}" y="{pad_y + 0.75}" width="{cw - 1.5}" height="{ch - 1.5}" rx="18" fill="none" stroke="url(#loadRim)" stroke-width="1.5"/>
</svg>
'''


# ============================================================================
# 3. SECTION HEADERS & HOLOGRAPHIC COLLECTIBLE COMMISSION CARDS
# ============================================================================

def build_section_header_svg(
    badge_text: str,
    subtitle: str,
    right_label: str,
    accent: str = "#39C5BB",
    dot_color: str = "#FF8EC4",
    variant: str = "desktop",
) -> str:
    is_tab = variant == "tablet"
    is_mob = variant == "mobile"
    if is_tab:
        vw, vh, out_w = 760, 48, 1220
    elif is_mob:
        vw, vh, out_w = 540, 54, 680
    else:
        vw, vh, out_w = 844, 48, 824
    out_h = round(out_w * vh / vw)
    dot_cx = vw - 22 - len(right_label) * 7.4 - 10
    sub_disp = truncate_visual(subtitle, 30 if is_mob else (48 if is_tab else 60))

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{out_w}" height="{out_h}" viewBox="0 0 {vw} {vh}" role="img" aria-label="{esc(badge_text)}">
  <title>{esc(badge_text)}</title>
  <defs>
    <linearGradient id="shRim" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{accent}" stop-opacity="0.62"/>
      <stop offset="50%" stop-color="#C4B5FD" stop-opacity="0.38"/>
      <stop offset="100%" stop-color="{dot_color}" stop-opacity="0.62"/>
    </linearGradient>
    <linearGradient id="shBg" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#0B1327"/><stop offset="50%" stop-color="#090F1E"/><stop offset="100%" stop-color="#100D22"/>
    </linearGradient>
  </defs>
  <rect x="0.75" y="4.75" width="{vw - 1.5}" height="{vh - 9.5}" rx="14" fill="url(#shBg)" stroke="url(#shRim)" stroke-width="1.3"/>
  <rect x="10" y="{(vh - 26) / 2:.1f}" width="226" height="26" rx="13" fill="{accent}" fill-opacity="0.17" stroke="{accent}" stroke-opacity="0.60"/>
  <text x="123" y="{vh / 2 + 4.2:.1f}" text-anchor="middle" font-family="{FONT_MONO}" font-size="11.4" font-weight="800" fill="#F0F9FF" letter-spacing="0.8">{esc(badge_text)}</text>
  <text x="250" y="{vh / 2 + 4.2:.1f}" font-family="{FONT_MONO}" font-size="10.8" font-weight="600" fill="#9EB0C9" letter-spacing="0.6">{esc(sub_disp)}</text>
  <circle cx="{dot_cx:.1f}" cy="{vh / 2:.1f}" r="3.8" fill="{dot_color}">
    <animate attributeName="opacity" values="1;0.24;1" dur="2.1s" repeatCount="indefinite"/>
  </circle>
  <text x="{vw - 20}" y="{vh / 2 + 4.2:.1f}" text-anchor="end" font-family="{FONT_MONO}" font-size="11.2" font-weight="800" fill="#F8FAFC" letter-spacing="0.6">{esc(right_label)}</text>
</svg>
'''


def build_commissions_header_svg(pinned_count: int, variant: str = "desktop") -> str:
    if variant == "mobile":
        mode = "TAP CARD TO EXPLORE"
    elif pinned_count > 0:
        mode = "PINNED & LIVE TELEMETRY · TAP TO EXPLORE"
    else:
        mode = "HOLOGRAPHIC FLAGSHIPS · TAP CARD TO OPEN"
    return build_section_header_svg("✦ 精选架构 · COMMISSIONS", mode, "06 SSR", "#39C5BB", "#FF8EC4", variant)


def build_signals_header_svg(total_commits_found: int, variant: str = "desktop") -> str:
    if variant == "mobile":
        sub = "MULTI-BRANCH · UTC+8"
    elif variant == "tablet":
        sub = "ALL ACTIVE BRANCHES · SHA-DEDUPED · UTC+8"
    else:
        sub = "ALL ACTIVE BRANCHES · SHA-DEDUPED · RECONCILED IN UTC+8"
    return build_section_header_svg("✦ 星轨遥测 · LIVE SIGNALS", sub, "REAL-TIME", "#C4B5FD", "#39C5BB", variant)


def build_commission_svg(item: dict[str, Any], variant: str = "desktop") -> str:
    """Collectible SSR/EX Holographic Project Card (Desktop 420x186 / Tablet 760x148 / Mobile 540x208)."""
    is_tab = variant == "tablet"
    is_mob = variant == "mobile"

    if is_tab:
        vw, vh, out_w = 760, 146, 1220
        pad_x, pad_y = 0, 3
    elif is_mob:
        vw, vh, out_w = 540, 206, 680
        pad_x, pad_y = 0, 3
    else:
        vw, vh, out_w = 420, 186, 409
        pad_x, pad_y = 2, 4

    out_h = round(out_w * vh / vw)
    cw, ch = vw - pad_x * 2, vh - pad_y * 2
    accent = item["accent"]
    accent2 = item.get("accent2", "#C4B5FD")
    lang = item["lang"]
    lang_col = item["lang_color"]
    tags = item["tags"]
    stars = int(item["stars"])
    forks = int(item.get("forks", 0))

    if stars > 0 and forks > 0:
        cta = f"★ {stars} · ⑂ {forks} ↗"
    elif stars > 0:
        cta = f"★ {stars} · OPEN ↗"
    else:
        cta = "EXPLORE ↗"

    if is_tab:
        # Widescreen panoramic tablet card: Left = Rank + Title + 2-line Copy; Right = Language + Date + Tags + CTA!
        tag_els: list[str] = []
        tx = 736.0
        for tag in reversed(tags):
            tw = max(58.0, min(116.0, len(tag) * 7.2 + 18.0))
            tx -= tw
            tag_els.append(
                f'<rect x="{tx:.1f}" y="60" width="{tw:.1f}" height="23" rx="7" fill="#121D34" stroke="{accent}" stroke-opacity="0.32"/>'
                f'<text x="{tx + tw / 2:.1f}" y="75" text-anchor="middle" font-family="{FONT_MONO}" font-size="10" font-weight="700" fill="#E2E8F0">{esc(tag)}</text>'
            )
            tx -= 8.0

        fresh_txt = f"● {item['active_mmdd']}" if item.get("active_mmdd") else "● LIVE"
        return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{out_w}" height="{out_h}" viewBox="0 0 {vw} {vh}" role="img" aria-label="{esc(item['repo'])}">
  <title>{esc(item['code'])} // {esc(item['repo'])}</title>
  <defs>
    <clipPath id="ccClip"><rect x="{pad_x}" y="{pad_y}" width="{cw}" height="{ch}" rx="16"/></clipPath>
    {holographic_surface_defs("cc", accent, accent2)}
  </defs>
  <g clip-path="url(#ccClip)">
    <rect x="{pad_x}" y="{pad_y}" width="{cw}" height="{ch}" fill="url(#ccBg)"/>
    <rect x="{pad_x}" y="{pad_y}" width="{cw}" height="{ch}" fill="url(#ccOrbA)"/>
    <rect x="{pad_x}" y="{pad_y}" width="4.5" height="{ch}" fill="url(#ccFoil)"/>
    {domain_watermark_svg(item.get("watermark", "crystal"), 678, 74, accent, 1.35)}

    <rect x="24" y="18" width="42" height="22" rx="6.5" fill="{item['badge_bg']}"/>
    <text x="45" y="33" text-anchor="middle" font-family="{FONT_MONO}" font-size="11.5" font-weight="900" fill="{item['badge_fg']}">{esc(item['rank'])}</text>
    <text x="76" y="33" font-family="{FONT_MONO}" font-size="11.2" font-weight="800" fill="{accent}" letter-spacing="0.8">{esc(item['code'])} · {esc(item['category'])}</text>

    <text x="24" y="68" font-family="{FONT_SANS}" font-size="23" font-weight="900" fill="#F8FAFC" letter-spacing="0.3">{esc(item['repo'])}</text>
    <text x="24" y="96" font-family="{FONT_SANS}" font-size="13.5" font-weight="600" fill="#E2E8F0">{esc(item['desc_1'])}</text>
    <text x="24" y="117" font-family="{FONT_MONO}" font-size="11.4" fill="#94A3B8">{esc(item['desc_2'])}</text>

    <g transform="translate(556, 18)">
      <rect width="84" height="22" rx="11" fill="#101A2F" stroke="#26395C"/>
      <text x="42" y="14.8" text-anchor="middle" font-family="{FONT_MONO}" font-size="10" font-weight="700" fill="#A5F3FC">{esc(fresh_txt)}</text>
      <rect x="92" y="0" width="88" height="22" rx="11" fill="#101A2F" stroke="#26395C"/>
      <circle cx="106" cy="11" r="4" fill="{lang_col}"/>
      <text x="116" y="14.8" font-family="{FONT_MONO}" font-size="10.2" font-weight="700" fill="#F1F5F9">{esc(lang)}</text>
    </g>

    {''.join(tag_els)}
    <rect x="632" y="98" width="104" height="26" rx="13" fill="{accent}" fill-opacity="0.16" stroke="{accent}" stroke-opacity="0.55"/>
    <text x="684" y="115" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.8" font-weight="800" fill="{accent}">{esc(cta)}</text>

    <line x1="8" y1="{pad_y + ch - 1}" x2="{vw - 8}" y2="{pad_y + ch - 1}" stroke="url(#ccFoil)" stroke-width="2" stroke-dasharray="90 680">
      <animate attributeName="stroke-dashoffset" values="770;0" dur="5.6s" repeatCount="indefinite"/>
    </line>
  </g>
  <line x1="26" y1="{pad_y + 0.8}" x2="{vw - 26}" y2="{pad_y + 0.8}" stroke="url(#ccGlint)" stroke-width="1.3"/>
  <rect x="{pad_x + 0.75}" y="{pad_y + 0.75}" width="{cw - 1.5}" height="{ch - 1.5}" rx="16" fill="none" stroke="url(#ccRim)" stroke-width="1.5"/>
</svg>
'''

    # Desktop (420x186) & Mobile Full-Width (540x206)
    tag_y = 152 if is_mob else 135
    tag_h = 25 if is_mob else 22
    tag_font = 11.0 if is_mob else 9.5
    max_tag_x = (vw - 122) if is_mob else 320
    tag_els = []
    tx = float(pad_x + 20)
    for tag in tags:
        tw = max(56.0, min(124.0, len(tag) * (8.0 if is_mob else 6.8) + 16.0))
        if tx + tw > max_tag_x:
            break
        tag_els.append(
            f'<rect x="{tx:.1f}" y="{tag_y}" width="{tw:.1f}" height="{tag_h}" rx="6.5" fill="#111C33" stroke="{accent}" stroke-opacity="0.30" stroke-width="1"/>'
            f'<text x="{tx + tw / 2:.1f}" y="{tag_y + tag_h * 0.67:.1f}" text-anchor="middle" font-family="{FONT_MONO}" font-size="{tag_font}" font-weight="700" fill="#DBE4F3">{esc(tag)}</text>'
        )
        tx += tw + 7.0

    lang_pill_w = max(82.0, min(122.0, len(lang) * (8.2 if is_mob else 7.3) + 30.0))
    lang_pill_x = pad_x + cw - 18 - lang_pill_w

    fresh_chip = ""
    if item.get("active_mmdd"):
        dot_c = "#39C5BB" if item.get("is_hot") else "#64748B"
        txt_c = "#A5F3FC" if item.get("is_hot") else "#94A3B8"
        fx = pad_x + cw - 80
        fy = 60 if is_mob else 56
        fresh_chip = (
            f'<g transform="translate({fx}, {fy})">'
            f'<rect width="62" height="21" rx="10.5" fill="#0F192E" stroke="#243759"/>'
            f'<circle cx="12" cy="10.5" r="2.8" fill="{dot_c}"/>'
            f'<text x="36" y="14.2" text-anchor="middle" font-family="{FONT_MONO}" font-size="9.6" font-weight="700" fill="{txt_c}">{esc(item["active_mmdd"])}</text>'
            f"</g>"
        )

    title_y = 78 if is_mob else 72
    d1_y = 108 if is_mob else 98
    d2_y = 131 if is_mob else 117

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{out_w}" height="{out_h}" viewBox="0 0 {vw} {vh}" role="img" aria-label="{esc(item['repo'])}">
  <title>{esc(item['code'])} // {esc(item['repo'])}</title>
  <defs>
    <clipPath id="ccClip"><rect x="{pad_x}" y="{pad_y}" width="{cw}" height="{ch}" rx="17"/></clipPath>
    {holographic_surface_defs("cc", accent, accent2)}
  </defs>

  <g clip-path="url(#ccClip)">
    <rect x="{pad_x}" y="{pad_y}" width="{cw}" height="{ch}" fill="url(#ccBg)"/>
    <rect x="{pad_x}" y="{pad_y}" width="{cw}" height="{ch}" fill="url(#ccOrbA)"/>
    <rect x="{pad_x}" y="{pad_y}" width="{cw}" height="{ch}" fill="url(#ccOrbB)"/>
    <rect x="{pad_x}" y="{pad_y}" width="4.2" height="{ch}" fill="url(#ccFoil)"/>
    {domain_watermark_svg(item.get("watermark", "crystal"), pad_x + cw - 62, pad_y + ch * 0.52, accent, 1.28 if is_mob else 1.12)}

    <!-- Jewel Rank Crest + Category + Language Capsule -->
    <rect x="{pad_x + 20}" y="{pad_y + 15}" width="42" height="22" rx="6.5" fill="{item['badge_bg']}"/>
    <text x="{pad_x + 41}" y="{pad_y + 30}" text-anchor="middle" font-family="{FONT_MONO}" font-size="{12 if is_mob else 11.2}" font-weight="900" fill="{item['badge_fg']}">{esc(item['rank'])}</text>
    <text x="{pad_x + 72}" y="{pad_y + 30}" font-family="{FONT_MONO}" font-size="{12 if is_mob else 11}" font-weight="800" fill="{accent}" letter-spacing="0.75">{esc(item['code'])} · {esc(item['category'])}</text>

    <rect x="{lang_pill_x:.1f}" y="{pad_y + 15}" width="{lang_pill_w:.1f}" height="22" rx="11" fill="#101A30" stroke="#26395C"/>
    <circle cx="{lang_pill_x + 13.5:.1f}" cy="{pad_y + 26}" r="4" fill="{lang_col}"/>
    <text x="{lang_pill_x + 24:.1f}" y="{pad_y + 29.8}" font-family="{FONT_MONO}" font-size="{11.2 if is_mob else 10.3}" font-weight="700" fill="#F1F5F9">{esc(lang)}</text>

    <!-- Repository Title + Freshness Indicator -->
    <text x="{pad_x + 20}" y="{title_y}" font-family="{FONT_SANS}" font-size="{25 if is_mob else 21.5}" font-weight="900" fill="#F8FAFC" letter-spacing="0.2">{esc(truncate_visual(item['repo'], 28 if is_mob else 24))}</text>
    {fresh_chip}

    <!-- Bilingual Architecture Summary -->
    <text x="{pad_x + 20}" y="{d1_y}" font-family="{FONT_SANS}" font-size="{14.8 if is_mob else 12.6}" font-weight="600" fill="#E2E8F0">{esc(truncate_visual(item['desc_1'], 54 if is_mob else 48))}</text>
    <text x="{pad_x + 20}" y="{d2_y}" font-family="{FONT_MONO}" font-size="{12.2 if is_mob else 10.5}" fill="#94A3B8">{esc(truncate_visual(item['desc_2'], 60 if is_mob else 52))}</text>

    <!-- Spec Tags + Explore CTA -->
    {''.join(tag_els)}
    <text x="{pad_x + cw - 18}" y="{tag_y + tag_h * 0.67:.1f}" text-anchor="end" font-family="{FONT_MONO}" font-size="{12 if is_mob else 10.6}" font-weight="800" fill="{accent}">{esc(cta)}</text>

    <!-- Animated Starlight Comet Sweep -->
    <line x1="{pad_x + 6}" y1="{pad_y + ch - 1}" x2="{pad_x + cw - 6}" y2="{pad_y + ch - 1}" stroke="url(#ccFoil)" stroke-width="2" stroke-dasharray="76 380" opacity="0.9">
      <animate attributeName="stroke-dashoffset" values="456;0" dur="5s" repeatCount="indefinite"/>
    </line>
  </g>
  <line x1="{pad_x + 22}" y1="{pad_y + 0.8}" x2="{pad_x + cw - 22}" y2="{pad_y + 0.8}" stroke="url(#ccGlint)" stroke-width="1.3"/>
  <rect x="{pad_x + 0.75}" y="{pad_y + 0.75}" width="{cw - 1.5}" height="{ch - 1.5}" rx="17" fill="none" stroke="url(#ccRim)" stroke-width="1.5"/>
</svg>
'''


# ============================================================================
# 4. CELESTIAL SIGNAL STREAM (REPO PULSE & ANIMATED COMMIT CONSTELLATION)
# ============================================================================

def short_branch_label(branch: str, limit: int = 19) -> str:
    b = (branch or "main").strip()
    for prefix in ("feature/", "research/", "release/", "hotfix/"):
        if b.startswith(prefix) and len(b) > limit:
            b = prefix[:4].rstrip("/") + "/" + b[len(prefix):]
            break
    if len(b) > limit:
        return b[: limit - 1] + "…"
    return b


def build_activity_svg(stats: dict[str, Any], kind: str, variant: str = "desktop") -> str:
    is_commits = kind == "commits"
    is_tab = variant == "tablet"
    is_mob = variant == "mobile"

    if is_tab:
        vw, vh, out_w = 760, 446, 1220
        pad_x, pad_y = 0, 4
    elif is_mob:
        vw, vh, out_w = 540, 494, 680
        pad_x, pad_y = 0, 4
    else:
        vw, vh, out_w = 420, 456, 409
        pad_x, pad_y = 2, 4

    out_h = round(out_w * vh / vw)
    cw, ch = vw - pad_x * 2, vh - pad_y * 2

    accent = "#FF8EC4" if is_commits else "#39C5BB"
    accent2 = "#C4B5FD" if is_commits else "#67E8F9"
    pill_label = "✦ COMMIT STREAM // 07" if is_commits else "✦ REPO PULSE // 07"
    header_right = "ALL BRANCHES · UTC+8" if is_commits else "ACTIVE REPOS · UTC+8"
    title_cn = "实时提交星轨" if is_commits else "活跃星域脉冲"

    raw_items = (
        (stats.get("visual_commits") if "visual_commits" in stats else stats.get("recent_commits"))
        if is_commits
        else stats.get("side_repos")
    ) or []
    items = raw_items[:7]

    row_step = 52 if is_mob else (46 if is_tab else 48)
    row_h = 45 if is_mob else (40 if is_tab else 42)
    y0 = 90 if is_mob else 86
    br_lim = 30 if is_tab else (22 if is_mob else 17)
    txt_lim = 78 if is_tab else (50 if is_mob else 40)

    rows: list[str] = []
    if is_commits and len(items) > 1:
        rx_rail = pad_x + 28
        y_first = y0 + row_h / 2
        y_last = y0 + (len(items) - 1) * row_step + row_h / 2
        rows.append(
            f'<line x1="{rx_rail}" y1="{y_first:.1f}" x2="{rx_rail}" y2="{y_last:.1f}" stroke="#233554" stroke-width="1.6"/>'
            f'<line x1="{rx_rail}" y1="{y_first:.1f}" x2="{rx_rail}" y2="{y_last:.1f}" stroke="url(#actFoil)" stroke-width="2.2" stroke-dasharray="28 240">'
            f'<animate attributeName="stroke-dashoffset" values="268;0" dur="3.8s" repeatCount="indefinite"/>'
            f"</line>"
        )

    for i, item in enumerate(items):
        ry = y0 + i * row_step
        is_top = i == 0
        if is_commits:
            repo_name = item["repo"]
            branch = short_branch_label(item.get("branch") or "main", br_lim)
            ts_lbl = item.get("cst_short") or to_cst_str(item["committedDate"], "%m-%d %H:%M")
            sha7 = item["oid"][:7]
            headline = item.get("messageHeadline") or "Update"
            node_col = "#FF8EC4" if i == 0 else ("#C4B5FD" if i < 3 else "#67E8F9")
            rx_rail = pad_x + 28
            cy_node = ry + row_h / 2
            node_el = (
                f'<circle cx="{rx_rail}" cy="{cy_node:.1f}" r="7.5" fill="none" stroke="{node_col}" stroke-width="1.2">'
                f'<animate attributeName="r" values="4.5;9;4.5" dur="2.2s" repeatCount="indefinite"/>'
                f'<animate attributeName="stroke-opacity" values="0.95;0.1;0.95" dur="2.2s" repeatCount="indefinite"/>'
                f"</circle>"
                f"{four_point_star(rx_rail, cy_node, 4.8, '#FFFFFF', 0.98)}"
                if is_top
                else f'<circle cx="{rx_rail}" cy="{cy_node:.1f}" r="3.5" fill="{node_col}"/>'
            )
            box_x = pad_x + 42
            box_w = cw - 62
            repo_disp = truncate_visual(repo_name, 26 if is_tab else 19)
            f_repo = 13.0 if is_mob else 11.8
            bx = 12 + len(repo_disp) * (f_repo * 0.62) + 8
            bw = min(220.0 if is_tab else 138.0, max(46.0, len(branch) * 6.2 + 15.0))
            row_bg = "#131F38" if is_top else "#0E172A"
            row_st = node_col if is_top else "#1E2F4D"
            row_so = "0.52" if is_top else "0.9"
            rows.append(
                f"{node_el}"
                f'<g transform="translate({box_x}, {ry})">'
                f'<rect width="{box_w}" height="{row_h}" rx="10" fill="{row_bg}" fill-opacity="0.93" stroke="{row_st}" stroke-opacity="{row_so}" stroke-width="1"/>'
                f'<text x="11" y="17" font-family="{FONT_MONO}" font-size="{f_repo}" font-weight="800" fill="#F8FAFC">{esc(repo_disp)}</text>'
                f'<rect x="{bx:.1f}" y="4.5" width="{bw:.1f}" height="15.5" rx="5.5" fill="{node_col}" fill-opacity="0.14" stroke="{node_col}" stroke-opacity="0.38" stroke-width="0.8"/>'
                f'<text x="{bx + bw / 2:.1f}" y="15.2" text-anchor="middle" font-family="{FONT_MONO}" font-size="9" font-weight="700" fill="{node_col}">@{esc(branch)}</text>'
                f'<text x="{box_w - 11}" y="16.5" text-anchor="end" font-family="{FONT_MONO}" font-size="{10.6 if is_mob else 9.8}" font-weight="700" fill="{accent2}">{esc(ts_lbl)}</text>'
                f'<rect x="10" y="23.5" width="52" height="15" rx="4" fill="#16233D"/>'
                f'<text x="36" y="34.2" text-anchor="middle" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" fill="{accent}">{esc(sha7)}</text>'
                f'<text x="70" y="34.5" font-family="{FONT_SANS}" font-size="{12 if is_mob else 10.8}" fill="#B0C0D8">{esc(truncate_visual(headline, txt_lim))}</text>'
                f"</g>"
            )
        else:
            repo_name = item["name"]
            raw_lang = (item.get("primaryLanguage") or {}).get("name") or "Code"
            lang = "Lean 4" if raw_lang == "Lean" else raw_lang
            l_col = LANG_COLORS.get(lang, LANG_COLORS.get(raw_lang, "#39C5BB"))
            branch = short_branch_label(item.get("_active_branch") or "main", br_lim)
            ts_lbl = item.get("_effective_cst_short") or to_cst_str(item.get("pushedAt") or "", "%m-%d %H:%M")
            curated_sum = (CURATED_COPY.get(repo_name) or {}).get("summary")
            desc_line = f"{lang} · {curated_sum or (item.get('description') or 'Open-source project')}"
            box_x = pad_x + 22
            box_w = cw - 44
            repo_disp = truncate_visual(repo_name, 26 if is_tab else 20)
            f_repo = 13.0 if is_mob else 11.8
            bx = 15 + len(repo_disp) * (f_repo * 0.62) + 8
            bw = min(220.0 if is_tab else 132.0, max(44.0, len(branch) * 6.2 + 15.0))
            row_bg = "#122138" if is_top else "#0E172A"
            rows.append(
                f'<g transform="translate({box_x}, {ry})">'
                f'<rect width="{box_w}" height="{row_h}" rx="10" fill="{row_bg}" fill-opacity="0.93" stroke="{l_col if is_top else "#1E2F4D"}" stroke-opacity="{0.48 if is_top else 0.9}" stroke-width="1"/>'
                f'<rect x="0" y="7" width="3.6" height="{row_h - 14}" rx="1.8" fill="{l_col}"/>'
                f'<text x="14" y="17" font-family="{FONT_MONO}" font-size="{f_repo}" font-weight="800" fill="#F8FAFC">{esc(repo_disp)}</text>'
                f'<rect x="{bx:.1f}" y="4.5" width="{bw:.1f}" height="15.5" rx="5.5" fill="{l_col}" fill-opacity="0.14" stroke="{l_col}" stroke-opacity="0.38" stroke-width="0.8"/>'
                f'<text x="{bx + bw / 2:.1f}" y="15.2" text-anchor="middle" font-family="{FONT_MONO}" font-size="9" font-weight="700" fill="{l_col}">@{esc(branch)}</text>'
                f'<text x="{box_w - 11}" y="16.5" text-anchor="end" font-family="{FONT_MONO}" font-size="{10.6 if is_mob else 9.8}" font-weight="700" fill="#67E8F9">{esc(ts_lbl)}</text>'
                f'<text x="14" y="34.5" font-family="{FONT_SANS}" font-size="{12 if is_mob else 10.8}" fill="#B0C0D8">{esc(truncate_visual(desc_line, txt_lim + 10))}</text>'
                f"</g>"
            )

    if not rows:
        rows.append(
            f'<text x="{vw / 2:.1f}" y="{vh / 2:.1f}" text-anchor="middle" font-family="{FONT_SANS}" font-size="13.5" fill="#94A3B8">暂无可见公开活动</text>'
        )

    foot_left = "跨分支 SHA 去重 · 实时捕获特性与研究分支" if is_commits else "按本人全分支最新验证提交实时排序"
    foot_right = "DEDUPED · CST" if is_commits else "VERIFIED · CST"

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{out_w}" height="{out_h}" viewBox="0 0 {vw} {vh}" role="img" aria-label="{title_cn}">
  <title>{title_cn} // {pill_label}</title>
  <defs>
    <clipPath id="actClip"><rect x="{pad_x}" y="{pad_y}" width="{cw}" height="{ch}" rx="18"/></clipPath>
    {holographic_surface_defs("act", accent, accent2)}
  </defs>

  <g clip-path="url(#actClip)">
    <rect x="{pad_x}" y="{pad_y}" width="{cw}" height="{ch}" fill="url(#actBg)"/>
    <rect x="{pad_x}" y="{pad_y}" width="{cw}" height="{ch}" fill="url(#actOrbA)"/>
    <rect x="{pad_x}" y="{pad_y}" width="{cw}" height="{ch}" fill="url(#actOrbB)"/>
    {starfield_constellation(43 if is_commits else 37, vw, vh, 14)}
    <rect x="{pad_x}" y="{pad_y}" width="{cw}" height="3" fill="url(#actFoil)"/>

    <rect x="{pad_x + 22}" y="{pad_y + 16}" width="172" height="24" rx="12" fill="{accent}" fill-opacity="0.16" stroke="{accent}" stroke-opacity="0.58"/>
    <text x="{pad_x + 108}" y="{pad_y + 32}" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.4" font-weight="800" fill="#F8FAFC" letter-spacing="0.8">{pill_label}</text>
    <text x="{pad_x + cw - 22}" y="{pad_y + 32}" text-anchor="end" font-family="{FONT_MONO}" font-size="10" font-weight="700" fill="#9EB0C9">{header_right}</text>

    <text x="{pad_x + 22}" y="{pad_y + 64}" font-family="{FONT_SANS}" font-size="{19.5 if is_mob else 17.5}" font-weight="800" fill="#F8FAFC" letter-spacing="0.5">{title_cn}</text>
    <line x1="{pad_x + 148}" y1="{pad_y + 58}" x2="{pad_x + cw - 22}" y2="{pad_y + 58}" stroke="#1E3050" stroke-width="1"/>

    {''.join(rows)}

    <text x="{pad_x + 22}" y="{pad_y + ch - 13}" font-family="{FONT_SANS}" font-size="{10.8 if is_mob else 9.8}" fill="#7C8EA6">{foot_left}</text>
    <text x="{pad_x + cw - 22}" y="{pad_y + ch - 13}" text-anchor="end" font-family="{FONT_MONO}" font-size="9.8" font-weight="800" fill="{accent}">{foot_right}</text>
    {sacred_corner_filigree(pad_x, pad_y, cw, ch, accent, accent2, 0.30)}
  </g>
  <line x1="{pad_x + 24}" y1="{pad_y + 0.8}" x2="{pad_x + cw - 24}" y2="{pad_y + 0.8}" stroke="url(#actGlint)" stroke-width="1.4"/>
  <rect x="{pad_x + 0.75}" y="{pad_y + 0.75}" width="{cw - 1.5}" height="{ch - 1.5}" rx="18" fill="none" stroke="url(#actRim)" stroke-width="1.5"/>
</svg>
'''


# ============================================================================
# 5. AURORA HORIZON FINALE FOOTER (DESKTOP / TABLET / MOBILE)
# ============================================================================

def build_footer_svg(stats: dict[str, Any] | None = None, variant: str = "desktop") -> str:
    signal_str = (stats or {}).get("latest_signal_cst") or "LIVE · UTC+8"
    is_tab = variant == "tablet"
    is_mob = variant == "mobile"

    if is_tab:
        vw, vh, out_w = 760, 126, 1220
    elif is_mob:
        vw, vh, out_w = 540, 198, 680
    else:
        vw, vh, out_w = 844, 122, 824
    out_h = round(out_w * vh / vw)

    eq_bars: list[str] = []
    heights = [12, 24, 34, 20, 42, 30, 46, 26, 38, 18, 34, 28, 16]
    palette = ("#39C5BB", "#67E8F9", "#C4B5FD", "#FF8EC4", "#FDE68A")
    eq_x0 = (vw / 2 - 66) if is_mob else 28
    base_y = 54 if is_mob else 86
    scale_h = 0.62 if is_mob else 0.92
    for i, raw_h in enumerate(heights):
        h = max(7, round(raw_h * scale_h))
        bx = eq_x0 + i * 10.5
        h2 = max(7, round(((raw_h * 7 + 19) % 40 + 8) * scale_h))
        h3 = max(7, round(((raw_h * 5 + 11) % 38 + 8) * scale_h))
        dur = 1.25 + (i % 4) * 0.24
        beg = -((i * 0.19) % 1.4)
        col = palette[i % len(palette)]
        eq_bars.append(
            f'<rect x="{bx:.1f}" y="{base_y - h}" width="5.8" height="{h}" rx="2.9" fill="{col}" opacity="0.92">'
            f'<animate attributeName="height" values="{h};{h2};{h3};{h}" dur="{dur:.2f}s" begin="{beg:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="y" values="{base_y - h};{base_y - h2};{base_y - h3};{base_y - h}" dur="{dur:.2f}s" begin="{beg:.2f}s" repeatCount="indefinite"/>'
            f"</rect>"
        )

    aurora_waves = (
        f'<path d="M0,{vh - 18} C{vw * 0.25:.0f},{vh - 44} {vw * 0.55:.0f},{vh + 4} {vw},{vh - 26} L{vw},{vh} L0,{vh} Z" fill="#39C5BB" fill-opacity="0.08"/>'
        f'<path d="M0,{vh - 10} C{vw * 0.35:.0f},{vh - 34} {vw * 0.72:.0f},{vh - 2} {vw},{vh - 18} L{vw},{vh} L0,{vh} Z" fill="#FF8EC4" fill-opacity="0.07"/>'
    )

    if is_mob:
        center_block = (
            f'<text x="270" y="84" text-anchor="middle" font-family="{FONT_SANS}" font-size="16" font-weight="700" fill="#F8FAFC">'
            f'「壁の向こうへ、星海の果てへ、蒼月草の咲く場所へ。」</text>'
            f'<text x="270" y="108" text-anchor="middle" font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="#67E8F9" letter-spacing="1">'
            f'NEW ERIDU ✦ RHODES ISLAND ✦ ASTRAL EXPRESS ✦ FRIEREN</text>'
            f'<g transform="translate(136, 124)">'
            f'<rect width="268" height="52" rx="13" fill="#0E182D" fill-opacity="0.92" stroke="#39C5BB" stroke-opacity="0.45"/>'
            f'<circle cx="20" cy="26" r="4.2" fill="#39C5BB"><animate attributeName="opacity" values="1;0.24;1" dur="2.1s" repeatCount="indefinite"/></circle>'
            f'<text x="34" y="22" font-family="{FONT_MONO}" font-size="10.2" font-weight="800" fill="#67E8F9" letter-spacing="0.8">LATEST SIGNAL (UTC+8)</text>'
            f'<text x="34" y="40" font-family="{FONT_MONO}" font-size="12.2" font-weight="800" fill="#F8FAFC">{esc(signal_str)}</text>'
            f"</g>"
        )
    else:
        cx_mid = 398 if is_tab else 422
        sig_x = vw - 188
        center_block = (
            f'<line x1="26" y1="90" x2="162" y2="90" stroke="#243758" stroke-width="1.4"/>'
            f'<text x="{cx_mid}" y="38" text-anchor="middle" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" fill="#C4B5FD" letter-spacing="3" opacity="0.85">── ✧ ASTRAL HORIZON ✧ ──</text>'
            f'<text x="{cx_mid}" y="62" text-anchor="middle" font-family="{FONT_SANS}" font-size="{14.5 if is_tab else 15.2}" font-weight="700" fill="#F8FAFC" letter-spacing="0.5">'
            f'「壁の向こうへ、星海の果てへ、蒼月草の咲く場所へ。」</text>'
            f'<text x="{cx_mid}" y="83" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" fill="#67E8F9" letter-spacing="1">'
            f'NEW ERIDU ✦ RHODES ISLAND ✦ ASTRAL EXPRESS ✦ FRIEREN</text>'
            f'<text x="{cx_mid}" y="101" text-anchor="middle" font-family="{FONT_MONO}" font-size="9.6" fill="#7C8EA6">'
            f'3-Breakpoint Adaptive SVG · Multi-branch real-time sync (UTC+8)</text>'
            f'<g transform="translate({sig_x}, 29)">'
            f'<rect width="166" height="64" rx="12" fill="#0E182D" fill-opacity="0.92" stroke="#39C5BB" stroke-opacity="0.45"/>'
            f'<circle cx="15" cy="22" r="3.8" fill="#39C5BB"><animate attributeName="opacity" values="1;0.24;1" dur="2.1s" repeatCount="indefinite"/></circle>'
            f'<text x="26" y="25.5" font-family="{FONT_MONO}" font-size="10" font-weight="800" fill="#67E8F9" letter-spacing="0.7">LATEST SIGNAL</text>'
            f'<text x="14" y="47.5" font-family="{FONT_MONO}" font-size="10.8" font-weight="800" fill="#F1F5F9">{esc(signal_str)}</text>'
            f"</g>"
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{out_w}" height="{out_h}" viewBox="0 0 {vw} {vh}" role="img" aria-label="Cndoin Starlight Footer">
  <title>CNDOIN // ASTRAL HORIZON FOOTER</title>
  <defs>
    <clipPath id="ftClip"><rect width="{vw}" height="{vh}" rx="18"/></clipPath>
    {holographic_surface_defs("ft", "#39C5BB", "#FF8EC4", "#C4B5FD")}
  </defs>

  <g clip-path="url(#ftClip)">
    <rect width="{vw}" height="{vh}" fill="url(#ftBg)"/>
    <rect width="{vw}" height="{vh}" fill="url(#ftOrbA)"/>
    <rect width="{vw}" height="{vh}" fill="url(#ftOrbB)"/>
    {aurora_waves}
    {starfield_constellation(61, vw, vh, 14)}
    {''.join(eq_bars)}
    {center_block}
    <rect x="0" y="{vh - 3}" width="{vw}" height="3" fill="url(#ftFoil)"/>
    {sacred_corner_filigree(0, 0, vw, vh, "#39C5BB", "#FF8EC4", 0.34)}
  </g>
  <line x1="28" y1="0.8" x2="{vw - 28}" y2="0.8" stroke="url(#ftGlint)" stroke-width="1.4"/>
  <rect x="0.75" y="0.75" width="{vw - 1.5}" height="{vh - 1.5}" rx="18" fill="none" stroke="url(#ftRim)" stroke-width="1.5"/>
</svg>
'''


# ============================================================================
# RESPONSIVE <picture> MARKDOWN ASSEMBLER & DETERMINISTIC FILE WRITER
# ============================================================================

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
    hero_pic = picture_tag(login, "hero.svg", "hero_t.svg", "hero_m.svg", "CNDOIN — Astral Symphony Observatory")
    tel_pic = picture_tag(login, "telemetry.svg", "telemetry_t.svg", "telemetry_m.svg", "CNDOIN — 16-Week Starlight Matrix", "  ")
    load_pic = picture_tag(login, "loadout.svg", "loadout_t.svg", "loadout_m.svg", "CNDOIN — Arcane Grimoire Core Domains", "  ")
    comm_hdr_pic = picture_tag(login, "commissions_header.svg", "commissions_header_t.svg", "commissions_header_m.svg", "Featured Commissions")
    sig_hdr_pic = picture_tag(login, "signals_header.svg", "signals_header_t.svg", "signals_header_m.svg", "Live Starlight Signals")
    repos_pic = picture_tag(login, "activity_repos.svg", "activity_repos_t.svg", "activity_repos_m.svg", "最近活跃公开仓库 · Repo Pulse", "    ")
    commits_pic = picture_tag(login, "activity_commits.svg", "activity_commits_t.svg", "activity_commits_m.svg", "实时提交星轨 · Commit Stream", "    ")
    footer_pic = picture_tag(login, "footer.svg", "footer_t.svg", "footer_m.svg", "CNDOIN — Starlight Grimoire Footer")

    comm_blocks = []
    for c in stats["commissions"]:
        pic = picture_tag(login, c["file"], c["file_t"], c["file_m"], c["repo"], "    ")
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

<!-- HERO // 3-BREAKPOINT ADAPTIVE CELESTIAL OBSERVATORY -->
<p align="center">
{hero_pic}
</p>

<!-- BENTO ROW 1 // 16-WEEK STARLIGHT MATRIX & 4-PILLAR GRIMOIRE -->
<p align="center">
{tel_pic}
{load_pic}
</p>

<!-- FEATURED COMMISSIONS // HOLOGRAPHIC COLLECTIBLE CARDS -->
<p align="center">
{comm_hdr_pic}
</p>

<p align="center">
{comm_links}
</p>

<!-- LIVE TELEMETRY SIGNALS // MULTI-BRANCH REPOS & COMMIT CONSTELLATION -->
<p align="center">
{sig_hdr_pic}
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

<sub>遥测口径说明：全站统一使用北京时间 (`UTC+8 / CST`)，通过 `<picture>` 原生支持桌面双栏、平板宽屏满幅、手机竖版海报三端自适应排版；提交流与 16 周热力图自动扫描所有活跃公开非 Fork 仓库的全部活跃分支 (`refs/heads/*`) 并按 Commit SHA 去重，同时归并 GitHub 官方贡献日历与尚未合并至默认分支的特性/研究分支实时提交。私有仓库仅计入官方匿名贡献总数，不泄露私有仓库名或提交信息。<a href="https://github.com/{login}/{login}/actions/workflows/update-profile.yml">查看自动同步工作流</a></sub>

</details>

<br />

<!-- AURORA HORIZON FOOTER -->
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
        outputs[f"hero{suffix}.svg"] = build_hero_svg(stats, hero_b64, variant)
        outputs[f"telemetry{suffix}.svg"] = build_telemetry_svg(stats, variant)
        outputs[f"loadout{suffix}.svg"] = build_loadout_svg(stats, variant)
        outputs[f"commissions_header{suffix}.svg"] = build_commissions_header_svg(stats["pinned_count"], variant)
        outputs[f"signals_header{suffix}.svg"] = build_signals_header_svg(stats["total_discovered_commits"], variant)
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
        f"Synced Astral Symphony (3-breakpoint suite, {len(svg_outputs)} SVGs): "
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
