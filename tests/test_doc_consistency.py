"""文档摘要一致性检查：STATUS 为源，README/AGENTS 对齐；实时库与 dist 分口径。"""

from __future__ import annotations

import importlib.util
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "tools" / "check_doc_consistency.py"


def _load_checker():
    spec = importlib.util.spec_from_file_location("check_doc_consistency", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


STATUS_OK = "\n".join(
    [
        "# STATUS.md — 开发进展",
        "",
        "> 最近更新：2026-12-05；PRD v1.44；实时库 user_version=14 / schema_version=3.0.0。",
        "",
        "## 当前状态",
        "",
        "**当前数据（2026-12-05，本轮轮询后）**：",
        "",
        "- 卡牌实时库：**140 系列，13,679 行**（13,671 active + 8 deprecated；11-13 SVP 已激活）。",
        (
            "- 赛事实时库（2026-12-05 轮询后）：1,235 tournaments / 84,683 decks / "
            "119,985 appearances / 2,412,370 deck_cards / 210,480 pairings；其余说明忽略。"
        ),
        (
            "- dist schema 3.0.0：**v20261121.5 / data_version=5**，赛事快照 1,210 场 / "
            "81,067 套卡组 / 115,109 条出战 / 210,480 桌；十四件套计数与实时 SQL 全对平。"
        ),
        "- 测试基线：**1322 passed**（task 080 后）、ruff 全净。",
        "",
        "## 近期记录",
        "",
        "- **2026-11-13 轮询**：历史口径 140 系列 / 13,653 active，不得当作当前摘要。",
        "",
    ]
)

AGENTS_OK = "\n".join(
    [
        "# AGENTS.md — ptcg-cn-db",
        "",
        "## 当前摘要",
        "",
        (
            "卡牌实时库为 140 系列 / 13,679 行（13,671 active + 8 deprecated；"
            "2026-12-05 轮询，L0 无卡变动），schema_version=3.0.0 / user_version=14；"
            "dist 快照 v20261121.5 / schema 3.0.0（与实时库分开表述）；"
            "测试基线 **1322 passed**（task 080 后）。"
            "真实库与 dist 的数字必须按各自版本表述，不混为同一快照。"
        ),
        "",
    ]
)

README_OK = "\n".join(
    [
        "# ptcg-cn-db",
        "",
        (
            "[![Status](https://img.shields.io/badge/Status-140系列/"
            "13,671张-brightgreen.svg?style=flat-square)](STATUS.md)"
        ),
        "[![PRD](https://img.shields.io/badge/PRD-v1.44-blue.svg?style=flat-square)](docs/prd.md)",
        (
            "[![Tests](https://img.shields.io/badge/Tests-1322%20passed-"
            "success.svg?style=flat-square)](STATUS.md)"
        ),
        "",
        (
            "- **真实赛事卡组管线** —— 赛事实时库（2026-12-05 轮询后）1,235 场 / "
            "84,683 套卡组 / 119,985 条出战 / 2,412,370 条卡表行 / 210,480 桌逐局对阵；"
            "dist `v20261121.5`（schema 3.0.0）快照含 1,210 场赛事 / 81,067 套卡组 / "
            "115,109 条出战记录 / 210,480 桌逐局对阵。"
        ),
        "",
        "```bash",
        "python -m pytest -q      # 1322 测试（全量约 7 分钟）",
        "```",
        "",
        (
            "> 卡牌实时库（2026-12-05）：**140 系列 / 13,679 行**"
            "（13,671 张 active + 8 deprecated）；"
            "赛事实时库（2026-12-05 轮询后）：**1,235 场 / 84,683 套卡组 / 119,985 条出战 / "
            "2,412,370 条卡表行 / pairings 210,480 桌**。"
            "dist `v20261121.5` / schema 3.0.0 的赛事快照：**1,210 场 / 81,067 套卡组 / "
            "115,109 条出战 / pairings 210,480 桌**。"
        ),
        "",
        "## Roadmap",
        "",
        "- ✅ **持续运营**：历史句 active 13,671 张 / 140 系列，pairings 增至 210,480 桌。",
        "",
    ]
)


def _write_docs(
    tmp_path: Path,
    *,
    status: str = STATUS_OK,
    agents: str = AGENTS_OK,
    readme: str = README_OK,
) -> Path:
    tmp_path.joinpath("STATUS.md").write_text(status, encoding="utf-8")
    tmp_path.joinpath("AGENTS.md").write_text(agents, encoding="utf-8")
    tmp_path.joinpath("README.md").write_text(readme, encoding="utf-8")
    return tmp_path


def test_current_repo_docs_are_consistent():
    checker = _load_checker()
    result = checker.check_docs(ROOT)
    assert result.ok, result.errors
    assert result.errors == ()


def test_matching_temp_docs_pass(tmp_path):
    checker = _load_checker()
    result = checker.check_docs(_write_docs(tmp_path))
    assert result.ok, result.errors


def test_thousand_separators_and_badge_encoding_are_normalized(tmp_path):
    checker = _load_checker()
    readme = README_OK.replace("13,671张", "13671张").replace("1322%20passed", "1322 passed")
    result = checker.check_docs(_write_docs(tmp_path, readme=readme))
    assert result.ok, result.errors


def test_historical_roadmap_numbers_are_ignored(tmp_path):
    checker = _load_checker()
    readme = README_OK.replace(
        "历史句 active 13,671 张 / 140 系列",
        "历史句 active 12,908 张 / 133 系列",
    )
    result = checker.check_docs(_write_docs(tmp_path, readme=readme))
    assert result.ok, result.errors


@pytest.mark.parametrize(
    ("target", "old", "new", "needle"),
    [
        ("README.md", "13,671张", "13,670张", "live_active"),
        ("README.md", "卡牌实时库（2026-12-05）", "卡牌实时库（2026-11-21）", "poll_date"),
        ("README.md", "1,235 场 / 84,683 套卡组", "1,210 场 / 84,683 套卡组", "live_tournaments"),
        ("README.md", "快照含 1,210 场赛事", "快照含 1,235 场赛事", "dist_tournaments"),
        ("README.md", "1322%20passed", "1317%20passed", "test_baseline"),
        ("AGENTS.md", "13,671 active", "13,670 active", "live_active"),
        ("AGENTS.md", "2026-12-05 轮询", "2026-11-13 轮询", "poll_date"),
        ("AGENTS.md", "user_version=14", "user_version=13", "user_version"),
        ("AGENTS.md", "schema_version=3.0.0", "schema_version=2.0.0", "schema_version"),
        ("AGENTS.md", "v20261121.5", "v20261113.1", "dist_version"),
        ("AGENTS.md", "**1322 passed**", "**1317 passed**", "test_baseline"),
        ("STATUS.md", "13,679 行", "13,680 行", "live_card_rows"),
    ],
)
def test_summary_drift_fails(tmp_path, target, old, new, needle):
    checker = _load_checker()
    docs = {
        "STATUS.md": STATUS_OK,
        "AGENTS.md": AGENTS_OK,
        "README.md": README_OK,
    }
    assert old in docs[target]
    docs[target] = docs[target].replace(old, new, 1)
    _write_docs(
        tmp_path,
        status=docs["STATUS.md"],
        agents=docs["AGENTS.md"],
        readme=docs["README.md"],
    )
    result = checker.check_docs(tmp_path)
    assert not result.ok
    joined = "\n".join(result.errors)
    assert needle in joined


def test_live_pairings_drift_is_not_masked_by_dist_pairings(tmp_path):
    checker = _load_checker()
    old = "pairings 210,480 桌**。dist"
    new = "pairings 210,479 桌**。dist"
    assert old in README_OK
    readme = README_OK.replace(old, new, 1)
    result = checker.check_docs(_write_docs(tmp_path, readme=readme))
    assert not result.ok
    assert any("live_pairings" in err for err in result.errors)


def test_live_and_dist_counts_must_stay_labeled(tmp_path):
    checker = _load_checker()
    old = (
        "dist `v20261121.5` / schema 3.0.0 的赛事快照：**1,210 场 / 81,067 套卡组 / "
        "115,109 条出战 / pairings 210,480 桌**"
    )
    new = "赛事快照：**1,235 场 / 84,683 套卡组 / 119,985 条出战 / pairings 210,480 桌**"
    readme = README_OK.replace(old, new)
    result = checker.check_docs(_write_docs(tmp_path, readme=readme))
    assert not result.ok
    joined = "\n".join(result.errors)
    assert "dist" in joined.lower() or "快照" in joined


def test_missing_required_status_field_fails(tmp_path):
    checker = _load_checker()
    status = STATUS_OK.replace("- 测试基线：**1322 passed**（task 080 后）、ruff 全净。\n", "")
    result = checker.check_docs(_write_docs(tmp_path, status=status))
    assert not result.ok
    assert any("test_baseline" in err for err in result.errors)


def test_missing_doc_file_fails(tmp_path):
    checker = _load_checker()
    _write_docs(tmp_path)
    tmp_path.joinpath("README.md").unlink()
    result = checker.check_docs(tmp_path)
    assert not result.ok
    assert any("README.md" in err for err in result.errors)


def test_checker_is_read_only(tmp_path):
    checker = _load_checker()
    root = _write_docs(tmp_path)
    before = {path.name: path.read_bytes() for path in root.iterdir()}
    checker.check_docs(root)
    after = {path.name: path.read_bytes() for path in root.iterdir()}
    assert after == before
    assert not (root / "data").exists()
    assert not (root / "dist").exists()


def test_cli_exit_codes(tmp_path):
    _write_docs(tmp_path)
    ok = subprocess.run(
        [sys.executable, str(SCRIPT), "--root", str(tmp_path)],
        check=False,
        capture_output=True,
        text=True,
    )
    assert ok.returncode == 0, ok.stderr + ok.stdout

    drifted = README_OK.replace("140 系列 / 13,679 行", "141 系列 / 13,679 行")
    tmp_path.joinpath("README.md").write_text(drifted, encoding="utf-8")
    bad = subprocess.run(
        [sys.executable, str(SCRIPT), "--root", str(tmp_path)],
        check=False,
        capture_output=True,
        text=True,
    )
    assert bad.returncode == 1
    assert "live_sets" in (bad.stderr + bad.stdout)
