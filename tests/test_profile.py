import unittest
from unittest.mock import patch
from datetime import date, timedelta
import xml.etree.ElementTree as ET

from scripts import generate_profile as g


def make_commit(oid, committed_date, headline, login="cndoin", name="DeZhao", email="121801556+cndoin@users.noreply.github.com"):
    return {
        "oid": oid,
        "committedDate": committed_date,
        "messageHeadline": headline,
        "url": f"https://github.com/cndoin/repo/commit/{oid}",
        "author": {
            "name": name,
            "email": email,
            "user": {"login": login} if login else None,
        },
        "committer": {
            "name": name,
            "email": email,
            "user": {"login": login} if login else None,
        },
    }


def make_repo(name, pushed, lang="Python", archived=False, private=False, default_commits=None, branches=None, stars=0):
    refs_nodes = []
    for b_name, b_commits in (branches or []):
        refs_nodes.append({
            "name": b_name,
            "target": {"history": {"nodes": b_commits}},
        })
    return {
        "name": name,
        "url": f"https://github.com/cndoin/{name}",
        "description": f"{name} engineering toolkit",
        "stargazerCount": stars,
        "forkCount": 0,
        "pushedAt": pushed,
        "isArchived": archived,
        "isPrivate": private,
        "primaryLanguage": {"name": lang},
        "repositoryTopics": {"nodes": [{"topic": {"name": "ai-agent"}}]},
        "languages": {"edges": [{"size": 100, "node": {"name": lang}}]},
        "defaultBranchRef": {
            "name": "main",
            "target": {"history": {"nodes": default_commits or []}},
        },
        "refs": {
            "totalCount": max(1, len(refs_nodes)),
            "nodes": refs_nodes,
        },
    }


def fixture():
    first = date(2026, 8, 30)
    weeks = [
        {
            "contributionDays": [
                {"date": (first + timedelta(days=w * 7 + d)).isoformat(), "contributionCount": 1}
                for d in range(7)
            ]
        }
        for w in range(18)
    ]
    weeks[-1]["contributionDays"] = [
        {"date": "2026-12-27", "contributionCount": 10},
        {"date": "2026-12-28", "contributionCount": 5},
        {"date": "2026-12-29", "contributionCount": 1},
        {"date": "2026-12-30", "contributionCount": 0},
    ]

    old_main = make_commit("1111111abcdef", "2026-12-09T10:00:00Z", "feat: baseline on main")
    unlinked_research = make_commit(
        "2222222abcdef",
        "2026-12-29T17:09:59Z",
        "Prove spectral bound | square windows",
        login=None,
        name="Dezhao Lin",
        email="local@example.org",
    )
    linked_research = make_commit(
        "3333333abcdef",
        "2026-12-29T12:51:26Z",
        "Bound 12/5 radical comparison at d=143",
    )
    bot_commit = make_commit(
        "9999999bot000",
        "2026-12-29T18:00:00Z",
        "chore(deps): bump actions",
        login="dependabot[bot]",
        name="dependabot[bot]",
    )
    stranger_unlinked = make_commit(
        "8888888other0",
        "2026-12-29T18:05:00Z",
        "vendor fixture commit",
        login=None,
        name="openwrt-package-dev",
        email="noreply@example.com",
    )

    nodes = [
        make_repo("CortexDB", "2026-12-28T12:00:00Z", lang="TypeScript", default_commits=[
            make_commit("abcdef012345", "2026-12-28T12:07:02Z", "Prepare beta.3 | MCP")
        ]),
        make_repo(
            "erdos-1108-certs",
            "2026-12-29T17:10:05Z",
            lang="Lean",
            default_commits=[old_main],
            branches=[
                ("main", [old_main]),
                ("research/square-windows-1108", [stranger_unlinked, bot_commit, unlinked_research, linked_research, old_main]),
            ],
        ),
        make_repo("archived", "2026-12-29T19:00:00Z", archived=True),
        make_repo("cndoin", "2026-12-29T19:00:00Z"),
        make_repo("private", "2026-12-29T19:00:00Z", private=True),
    ]
    return {
        "data": {
            "user": {
                "id": "U_example",
                "name": "DeZhao",
                "pinnedItems": {"nodes": []},
                "contributionsCollection": {
                    "totalCommitContributions": 75,
                    "totalPullRequestContributions": 12,
                    "contributionCalendar": {"totalContributions": 126, "weeks": weeks},
                },
                "repositories": {"totalCount": 2, "nodes": nodes},
            }
        }
    }


class ProfileTests(unittest.TestCase):
    def test_multibranch_unlinked_attribution_and_cst_reconciliation(self):
        stats = g.parse_stats(fixture(), "cndoin")
        oids = [c["oid"] for c in stats["recent_commits"]]
        self.assertIn("2222222abcdef", oids)
        self.assertIn("3333333abcdef", oids)
        self.assertIn("1111111abcdef", oids)
        self.assertNotIn("9999999bot000", oids)
        self.assertNotIn("8888888other0", oids)

        main_entries = [c for c in stats["recent_commits"] if c["oid"] == "1111111abcdef"]
        self.assertEqual(len(main_entries), 1)
        self.assertEqual(main_entries[0]["branch"], "main")

        top_commit = stats["recent_commits"][0]
        self.assertEqual(top_commit["oid"], "2222222abcdef")
        self.assertEqual(top_commit["cst_date"], "2026-12-30")
        self.assertEqual(top_commit["branch"], "research/square-windows-1108")
        self.assertEqual(stats["unmerged_delta"], 1)
        self.assertEqual(stats["total_contributions"], 127)
        self.assertEqual(stats["total_commits"], 76)
        self.assertEqual(stats["latest_signal_cst"], "2026-12-30 01:09 CST")

    def test_all_three_breakpoints_valid_xml_and_picture_readme(self):
        stats = g.parse_stats(fixture(), "cndoin")
        all_svgs = g.render_all_svg_assets(stats, "")
        # 8 core assets x 3 breakpoints + 2 commissions in fixture x 3 breakpoints = 30 SVGs
        self.assertGreaterEqual(len(all_svgs), 30)
        for fname, svg in all_svgs.items():
            root = ET.fromstring(svg)
            self.assertIn("viewBox", root.attrib, msg=fname)
            if fname.endswith("_t.svg"):
                self.assertEqual(root.attrib["width"], "1220", msg=fname)
            elif fname.endswith("_m.svg"):
                self.assertEqual(root.attrib["width"], "680", msg=fname)

        self.assertEqual(g.build_footer_svg(stats, "desktop"), g.build_footer_svg(stats, "desktop"))

        with patch.object(g, "asset_url", side_effect=lambda login, name: "https://example.com/" + name):
            readme = g.build_readme(stats, "cndoin")
        self.assertIn("<picture>", readme)
        self.assertIn('media="(max-width: 640px)"', readme)
        self.assertIn('media="(max-width: 1220px)"', readme)
        self.assertIn("hero_t.svg", readme)
        self.assertIn("hero_m.svg", readme)
        self.assertIn("comm_1_t.svg", readme)
        self.assertIn("comm_1_m.svg", readme)
        self.assertIn("2222222", readme)
        self.assertIn("Prepare beta.3 &#124; MCP", readme)
        self.assertNotIn("/private", readme)
        self.assertNotIn("archived", readme)

    def test_activity_cards_empty_and_truncation(self):
        for variant in ("desktop", "tablet", "mobile"):
            empty_svg = g.build_activity_svg({"visual_commits": [], "recent_commits": []}, "commits", variant)
            ET.fromstring(empty_svg)
            self.assertIn("暂无可见公开活动", empty_svg)
        self.assertTrue(g.truncate_visual("很长的星光文本" * 20, 14).endswith("…"))

    def test_story_mapping_survives_new_pins_and_reordering(self):
        raw = fixture()
        names = ["new-pin", "seekfleet", "CortexDB", "erdos-1108-certs", "routerdock", "re-perception"]
        pins = [make_repo(name, "2026-12-29T17:09:59Z") for name in names]
        pins[0]["description"] = "<test> & notes " * 30
        raw["data"]["user"]["pinnedItems"]["nodes"] = pins
        stats = g.parse_stats(raw, "cndoin")
        panels = stats["commissions"]
        self.assertEqual([item["panel"] for item in panels], [6, 5, 1, 2, 4, 3])
        self.assertEqual([item["repo"] for item in panels], names)
        suite = g.render_all_svg_assets(stats, g.load_hero_art_b64())
        self.assertEqual(len(suite), 42)
        self.assertEqual(suite, g.render_all_svg_assets(stats, g.load_hero_art_b64()))
        for name, svg in suite.items():
            root = ET.fromstring(svg)
            self.assertNotIn("<animate", svg)
            if name.startswith(("hero", "comm_")):
                image = root.find("{*}image")
                href = image.attrib["{http://www.w3.org/1999/xlink}href"]
                self.assertTrue(href.startswith("data:image/jpeg;base64,/9j/"), name)
        self.assertIn("&lt;test&gt; &amp;", suite["comm_1.svg"])

    def test_activity_refresh_preserves_fixed_pin_illustrations(self):
        before = fixture()
        after = fixture()
        for raw in (before, after):
            user = raw["data"]["user"]
            user["pinnedItems"]["nodes"] = user["repositories"]["nodes"][:2]
        after["data"]["user"]["repositories"]["nodes"][0]["defaultBranchRef"]["target"]["history"]["nodes"].insert(
            0, make_commit("4444444abc", "2026-12-29T19:05:00Z", "Later change")
        )
        a, b = [g.render_all_svg_assets(g.parse_stats(data, "cndoin"), "") for data in (before, after)]
        self.assertNotEqual(a["signals_header.svg"], b["signals_header.svg"])
        self.assertIn("12-30 03:05", b["signals_header_m.svg"])
        self.assertIn("Later change", b["activity_commits.svg"])
        for name in a:
            if name.startswith(("hero", "comm_")):
                self.assertEqual(a[name], b[name])

    def test_language_percentages_have_dedicated_space(self):
        stats = g.parse_stats(fixture(), "cndoin")
        stats["languages"] = [("TypeScript", 28.4, ""), ("JavaScript", 16.7, "")]
        for variant in ("desktop", "tablet", "mobile"):
            root = ET.fromstring(g.build_telemetry_svg(stats, variant))
            texts = [el.text for el in root.findall("{*}text")]
            for value in ("TypeScript", "JavaScript", "28.4%", "16.7%"):
                self.assertIn(value, texts)

    def test_paginate_all_public_repositories(self):
        raw = fixture()
        nodes = raw["data"]["user"].pop("repositories")["nodes"][:2]
        pages = [
            {"data": {"user": {"repositories": {"totalCount": 2, "nodes": [nodes[0]],
                "pageInfo": {"hasNextPage": True, "endCursor": "cursor"}}}}},
            {"data": {"user": {"repositories": {"totalCount": 2, "nodes": [nodes[1]],
                "pageInfo": {"hasNextPage": False, "endCursor": None}}}}},
        ]
        with patch.object(g, "graphql_request", side_effect=[raw, *pages]) as request:
            result = g.fetch_github_stats("cndoin", "test-token")
        self.assertEqual(len(result["data"]["user"]["repositories"]["nodes"]), 2)
        self.assertEqual(request.call_args_list[2].args[1]["after"], "cursor")

    def test_fail_closed_on_incomplete_list(self):
        raw = fixture()
        page = {"data": {"user": {"repositories": {"totalCount": 1, "nodes": [],
                "pageInfo": {"hasNextPage": False, "endCursor": None}}}}}
        with patch.object(g, "graphql_request", side_effect=[raw, page]):
            with self.assertRaisesRegex(RuntimeError, "Incomplete repository"):
                g.fetch_github_stats("cndoin", "test-token")


if __name__ == "__main__":
    unittest.main()
