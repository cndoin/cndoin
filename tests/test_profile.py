import unittest
from unittest.mock import patch
from datetime import date, timedelta
import xml.etree.ElementTree as ET

from scripts import generate_profile as g


def repo(name, pushed, archived=False, private=False, commit=None):
    return {
        "name": name, "url": f"https://github.com/cndoin/{name}",
        "description": "Project", "stargazerCount": 0, "pushedAt": pushed,
        "isArchived": archived, "isPrivate": private,
        "primaryLanguage": {"name": "Python"},
        "languages": {"edges": [{"size": 10, "node": {"name": "Python"}}]},
        "defaultBranchRef": {"name": "main", "target": {"history": {
            "nodes": [commit] if commit else []
        }}},
    }


def fixture():
    first = date(2026, 1, 4)
    weeks = [{"contributionDays": [
        {"date": (first + timedelta(days=w*7+d)).isoformat(), "contributionCount": 1}
        for d in range(7)
    ]} for w in range(18)]
    recent = {"oid": "abcdef012345", "committedDate": "2026-12-13T21:06:00Z",
              "messageHeadline": "fix | newest", "url": "https://github.com/cndoin/new/commit/abcdef012345"}
    nodes = [
        repo("old", "2026-12-01T00:00:00Z"),
        repo("new", "2026-12-14T00:00:00Z", commit=recent),
        repo("archived", "2026-12-15T00:00:00Z", archived=True),
        repo("cndoin", "2026-12-16T00:00:00Z"),
        repo("private", "2026-12-17T00:00:00Z", private=True),
    ]
    return {"data": {"user": {
        "id": "U_example", "pinnedItems": {"nodes": []},
        "contributionsCollection": {"totalCommitContributions": 75,
            "contributionCalendar": {"totalContributions": 126, "weeks": weeks}},
        "repositories": {"totalCount": len(nodes), "nodes": nodes},
    }}}


class ProfileTests(unittest.TestCase):
    def test_separate_calendar_and_commit_counts(self):
        stats = g.parse_stats(fixture(), "cndoin")
        self.assertEqual(stats["total_commits"], 75)
        self.assertEqual(stats["total_contributions"], 126)
        self.assertEqual(stats["recent_contributions"], 112)
        self.assertEqual(stats["active_days"], 112)
        self.assertEqual([r["name"] for r in stats["side_repos"]], ["new", "old"])
        self.assertEqual([c["repo"] for c in stats["recent_commits"]], ["new"])
        self.assertNotIn("archived", [c["repo"] for c in stats["commissions"]])

    def test_svg_and_readme(self):
        stats = g.parse_stats(fixture(), "cndoin")
        svg = g.build_telemetry_svg(stats)
        ET.fromstring(svg)
        self.assertIn("112 DAYS · 112 OPS", svg)
        hero = g.build_hero_svg(stats, "")
        ET.fromstring(hero)
        self.assertIn("COMMITS · 1Y", hero)
        with patch.object(g, "asset_url", side_effect=lambda login, name: "https://example.com/" + name):
            readme = g.build_readme(stats, "cndoin")
        self.assertIn("abcdef0", readme)
        self.assertIn("fix &#124; newest", readme)
        self.assertNotIn("/private/", readme)
        self.assertIn("activity_repos.svg", readme)
        self.assertIn("activity_commits.svg", readme)
        self.assertIn("查看活动详情与提交链接", readme)
        self.assertNotIn("<details open>", readme)
        self.assertNotIn("SIDE COMMISSIONS", readme)
        self.assertLess(readme.index("activity_commits.svg"), readme.index("footer.svg"))

    def test_activity_cards(self):
        stats = g.parse_stats(fixture(), "cndoin")
        for kind in ("repos", "commits"):
            svg = g.build_activity_svg(stats, kind)
            root = ET.fromstring(svg)
            self.assertEqual(root.attrib["viewBox"], "0 0 420 456")
            self.assertIn("new", svg)
            self.assertNotIn("private", svg)
            self.assertNotIn("archived", svg)
        self.assertIn("abcdef0", g.build_activity_svg(stats, "commits"))
        self.assertIn("暂无可见公开活动", g.build_activity_svg({"recent_commits": []}, "commits"))
        self.assertTrue(g.activity_text("很长的文本" * 30, 12).endswith("…"))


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
