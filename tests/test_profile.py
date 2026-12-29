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
    for b_name, b_commits in (branches or [("main", default_commits or [])]):
        refs_nodes.append({
            "name": b_name,
            "target": {"id": b_name, "history": {"nodes": b_commits}},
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
        # 10 core assets + 2 commissions, each with three variants
        self.assertEqual(len(all_svgs), 36)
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
        self.assertEqual([item["panel"] for item in panels], [2, 1, 6, 5, 4, 3])
        self.assertEqual([item["repo"] for item in panels], [names[i] for i in (3, 2, 0, 1, 4, 5)])
        suite = g.render_all_svg_assets(stats, g.load_hero_art_b64())
        self.assertEqual(len(suite), 48)
        self.assertEqual(suite, g.render_all_svg_assets(stats, g.load_hero_art_b64()))
        for name, svg in suite.items():
            root = ET.fromstring(svg)
            self.assertNotIn("<animate", svg)
            if name.startswith(("hero", "comm_")):
                image = root.find("{*}image")
                href = image.attrib["{http://www.w3.org/1999/xlink}href"]
                self.assertTrue(href.startswith("data:image/jpeg;base64,/9j/"), name)
        self.assertIn("&lt;test&gt; &amp;", suite["comm_3.svg"])

    def test_frequency_tie_moves_latest_project_up_with_its_art(self):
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
        self.assertEqual(a["hero.svg"], b["hero.svg"])
        self.assertEqual(a["theater.svg"], b["theater.svg"])
        self.assertIn("CortexDB", b["comm_1.svg"])
        self.assertIn("erdos-1108-certs", a["comm_1.svg"])
        self.assertEqual(ET.fromstring(a["comm_2.svg"]).find("{*}image").attrib,
                         ET.fromstring(b["comm_1.svg"]).find("{*}image").attrib)

    def test_cst_midnight_and_quiet_day_are_independent_of_calendar(self):
        raw = fixture()
        raw["captured_at"] = "2026-12-29T16:00:00Z"
        self.assertEqual(g.parse_stats(raw, "cndoin")["today_count"], 0)
        raw["captured_at"] = "2026-12-29T17:10:00Z"
        stats = g.parse_stats(raw, "cndoin")
        self.assertEqual((stats["today_count"], stats["today_repos"], stats["week_count"]), (1, 1, 3))
        raw["captured_at"] = "2026-12-30T16:00:00Z"
        stats = g.parse_stats(raw, "cndoin")
        self.assertEqual((stats["today_iso"], stats["today_count"]), ("2026-12-31", 0))

    def test_branches_and_history_pagination_and_dedup(self):
        raw = fixture()
        commits = [make_commit(f"abc{i:04d}", "2026-12-29T16:00:00Z", "Test") for i in range(40)]
        repo = make_repo("busy", "2026-12-29T19:00:00Z", default_commits=commits[:6],
                         branches=[("first", commits[:25]), ("second", commits[:4])])
        refs = repo["refs"]
        second = refs["nodes"].pop()
        refs["pageInfo"] = {"hasNextPage": True, "endCursor": "next-ref"}
        refs["nodes"][0]["target"]["history"]["pageInfo"] = {"hasNextPage": True, "endCursor": "next-page"}
        more = {"data": {"user": {"repository": {"isPrivate": False, "refs": {
            "nodes": [second], "pageInfo": {"hasNextPage": False}}}}}}
        tail = {"data": {"node": {"history": {"nodes": commits[25:], "pageInfo": {"hasNextPage": False}}}}}
        with patch.object(g, "graphql_request", side_effect=[more, tail]) as query:
            g.complete_week(repo, "cndoin", "2026-12-23T16:00:00Z", "token")
        self.assertEqual([c.args[1]["after"] for c in query.call_args_list], ["next-ref", "next-page"])
        user = raw["data"]["user"]
        user["repositories"]["nodes"].append(repo)
        user["pinnedItems"]["nodes"] = user["repositories"]["nodes"][:2]
        stats = g.parse_stats(raw, "cndoin")
        self.assertEqual(stats["today_count"], 41)
        self.assertEqual(stats["commissions"][0]["repo"], "busy")
        self.assertEqual(stats["shortcuts"][0]["_week_count"], 40)

    def test_theater_year_unique_and_stable_across_leap_day(self):
        first = date(2027, 12, 1)
        stories = [g.daily_story((first+timedelta(days=i)).isoformat()) for i in range(369)]
        self.assertEqual(stories[0], stories[-1])
        cycle = stories[:-1]
        self.assertEqual(len({s["sha256"] for s in cycle}), 368)
        self.assertEqual(len({s["series"] for s in cycle}), 71)
        self.assertEqual(len({(s["setup"], s["punch"]) for s in cycle}), 368)
        for i, story in enumerate(cycle):
            self.assertNotIn(story["series"], [cycle[i-j]["series"] for j in range(1, 15)])
            self.assertLessEqual(max(len(story["setup"]), len(story["punch"])), 14)
            _, w, h = g.scene_image(story)
            self.assertGreater(min(w, h), 0)

    def test_daily_still_is_embedded_and_credited(self):
        stats = g.parse_stats(fixture(), "cndoin")
        for variant in ("desktop", "tablet", "mobile"):
            svg = g.build_theater_svg(stats, variant)
            self.assertIn("孤独摇滚", svg)
            self.assertIn("data:image/jpeg;base64,", svg)
            self.assertNotIn("<animate", svg)
            self.assertNotIn("bilibili.com", svg)
            self.assertEqual(svg, g.build_theater_svg(stats, variant))
        with patch.object(g, "asset_url", side_effect=lambda login, name: name):
            first = g.build_readme(stats, "cndoin")
            self.assertNotIn(".gif", first)
            self.assertNotIn("黑猫小剧场", first)
            self.assertIn(g.daily_story("2026-12-30")["source"], first)
            stats["today_iso"] = "2026-12-31"
            self.assertIn("间谍过家家", g.build_readme(stats, "cndoin"))
            self.assertNotIn("孤独摇滚", g.build_theater_svg(stats, "desktop"))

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
