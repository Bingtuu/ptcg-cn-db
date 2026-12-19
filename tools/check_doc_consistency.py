#!/usr/bin/env python3
"""只读核对 README / AGENTS / STATUS 摘要数字。

以 STATUS.md 当前数据为源，检查另外两份文档的实时库与 dist 快照口径是否一致。
不访问网络，不读写 data/、dist/ 或采集器。
"""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path

NUM = r"[\d,]+"
DATE = r"\d{4}-\d{2}-\d{2}"
DOC_NAMES = ("STATUS.md", "README.md", "AGENTS.md")

STATUS_PATTERNS: dict[str, re.Pattern[str]] = {
    "updated_date": re.compile(rf"最近更新：(?P<value>{DATE})"),
    "prd_version": re.compile(r"PRD v(?P<value>\d+\.\d+)"),
    "user_version": re.compile(r"user_version=(?P<value>\d+)"),
    "schema_version": re.compile(r"schema_version=(?P<value>\d+\.\d+\.\d+)"),
    "poll_date": re.compile(rf"当前数据（(?P<value>{DATE})"),
    "live_sets": re.compile(rf"卡牌实时库：\*\*(?P<value>{NUM}) 系列"),
    "live_card_rows": re.compile(rf"卡牌实时库：\*\*{NUM} 系列，(?P<value>{NUM}) 行\*\*"),
    "live_active": re.compile(rf"卡牌实时库：.*?(?P<value>{NUM}) active"),
    "live_deprecated": re.compile(rf"卡牌实时库：.*?(?P<value>{NUM}) deprecated"),
    "live_tourney_date": re.compile(rf"赛事实时库（(?P<value>{DATE}) 轮询后）"),
    "live_tournaments": re.compile(
        rf"赛事实时库（{DATE} 轮询后）：(?P<value>{NUM}) tournaments"
    ),
    "live_decks": re.compile(
        rf"赛事实时库（{DATE} 轮询后）：{NUM} tournaments / (?P<value>{NUM}) decks"
    ),
    "live_appearances": re.compile(
        rf"赛事实时库（{DATE} 轮询后）：{NUM} tournaments / {NUM} decks / "
        rf"(?P<value>{NUM}) appearances"
    ),
    "live_deck_cards": re.compile(
        rf"赛事实时库（{DATE} 轮询后）：.*? / (?P<value>{NUM}) deck_cards"
    ),
    "live_pairings": re.compile(
        rf"赛事实时库（{DATE} 轮询后）：.*? / (?P<value>{NUM}) pairings"
    ),
    "dist_schema": re.compile(r"dist schema (?P<value>\d+\.\d+\.\d+)"),
    "dist_version": re.compile(r"dist schema \d+\.\d+\.\d+：\*\*(?P<value>v\d{8}\.\d+)"),
    "dist_data_version": re.compile(r"data_version=(?P<value>\d+)"),
    "dist_tournaments": re.compile(rf"赛事快照 (?P<value>{NUM}) 场"),
    "dist_decks": re.compile(rf"赛事快照 {NUM} 场 / (?P<value>{NUM}) 套卡组"),
    "dist_appearances": re.compile(
        rf"赛事快照 {NUM} 场 / {NUM} 套卡组 / (?P<value>{NUM}) 条出战"
    ),
    "dist_pairings": re.compile(
        rf"赛事快照 {NUM} 场 / {NUM} 套卡组 / {NUM} 条出战 / (?P<value>{NUM}) 桌"
    ),
    "test_baseline": re.compile(rf"测试基线：\*\*(?P<value>{NUM}) passed\*\*"),
}

README_CLAIM_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("live_sets", re.compile(rf"badge/Status-(?P<value>{NUM})系列")),
    ("live_active", re.compile(rf"badge/Status-{NUM}系列/(?P<value>{NUM})张")),
    ("prd_version", re.compile(r"badge/PRD-v(?P<value>\d+\.\d+)")),
    ("test_baseline", re.compile(rf"badge/Tests-(?P<value>{NUM})(?:%20| )passed")),
    ("test_baseline", re.compile(rf"# (?P<value>{NUM}) 测试")),
    ("poll_date", re.compile(rf"卡牌实时库（(?P<value>{DATE})）")),
    ("live_sets", re.compile(rf"卡牌实时库（{DATE}）：\*\*(?P<value>{NUM}) 系列")),
    (
        "live_card_rows",
        re.compile(rf"卡牌实时库（{DATE}）：\*\*{NUM} 系列 / (?P<value>{NUM}) 行\*\*"),
    ),
    ("live_active", re.compile(rf"卡牌实时库（{DATE}）：.*?(?P<value>{NUM}) 张 active")),
    ("live_deprecated", re.compile(rf"卡牌实时库（{DATE}）：.*?(?P<value>{NUM}) deprecated")),
    ("live_tourney_date", re.compile(rf"赛事实时库（(?P<value>{DATE}) 轮询后）")),
    (
        "live_tournaments",
        re.compile(rf"赛事实时库（{DATE} 轮询后）：?\*{{0,2}}(?P<value>{NUM}) 场"),
    ),
    ("live_decks", re.compile(rf"赛事实时库（{DATE} 轮询后）：?.*? (?P<value>{NUM}) 套卡组")),
    (
        "live_appearances",
        re.compile(rf"赛事实时库（{DATE} 轮询后）：?.*? (?P<value>{NUM}) 条出战"),
    ),
    (
        "live_deck_cards",
        re.compile(rf"赛事实时库（{DATE} 轮询后）：?.*? (?P<value>{NUM}) 条卡表行"),
    ),
    (
        "live_pairings",
        re.compile(rf"赛事实时库（{DATE} 轮询后）：?.*?(?:pairings )?(?P<value>{NUM}) 桌"),
    ),
    ("dist_version", re.compile(r"dist `(?P<value>v\d{8}\.\d+)`")),
    (
        "dist_schema",
        re.compile(r"dist `v\d{8}\.\d+`(?:（schema | / schema )(?P<value>\d+\.\d+\.\d+)"),
    ),
    (
        "dist_tournaments",
        re.compile(rf"(?:快照含 |的赛事快照：\*\*)(?P<value>{NUM}) 场"),
    ),
    (
        "dist_decks",
        re.compile(
            rf"(?:快照含 |的赛事快照：\*\*){NUM} 场(?:赛事)?(?:（[^）]*）)?"
            rf"\s*/\s*(?P<value>{NUM}) 套卡组"
        ),
    ),
    (
        "dist_appearances",
        re.compile(
            rf"(?:快照含 |的赛事快照：\*\*){NUM} 场(?:赛事)?(?:（[^）]*）)?"
            rf"\s*/\s*{NUM} 套卡组\s*/\s*(?P<value>{NUM}) 条出战"
        ),
    ),
    (
        "dist_pairings",
        re.compile(rf"(?:快照含 |的赛事快照：\*\*).*?/\s*(?:pairings )?(?P<value>{NUM}) 桌"),
    ),
)

AGENTS_CLAIM_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("live_sets", re.compile(rf"卡牌实时库为 (?P<value>{NUM}) 系列")),
    ("live_card_rows", re.compile(rf"卡牌实时库为 {NUM} 系列 / (?P<value>{NUM}) 行")),
    ("live_active", re.compile(rf"卡牌实时库为 .*?(?P<value>{NUM}) active")),
    ("live_deprecated", re.compile(rf"卡牌实时库为 .*?(?P<value>{NUM}) deprecated")),
    ("poll_date", re.compile(rf"卡牌实时库为 .*?(?P<value>{DATE}) 轮询")),
    ("schema_version", re.compile(r"schema_version=(?P<value>\d+\.\d+\.\d+)")),
    ("user_version", re.compile(r"user_version=(?P<value>\d+)")),
    ("dist_version", re.compile(r"dist 快照 (?P<value>v\d{8}\.\d+)")),
    ("dist_schema", re.compile(r"dist 快照 v\d{8}\.\d+ / schema (?P<value>\d+\.\d+\.\d+)")),
    ("test_baseline", re.compile(rf"测试基线 \*\*(?P<value>{NUM}) passed\*\*")),
)

README_REQUIRED = (
    "live_sets",
    "live_card_rows",
    "live_active",
    "live_deprecated",
    "poll_date",
    "live_tournaments",
    "live_decks",
    "live_appearances",
    "live_deck_cards",
    "live_pairings",
    "dist_version",
    "dist_schema",
    "dist_tournaments",
    "dist_decks",
    "dist_appearances",
    "dist_pairings",
    "test_baseline",
)

AGENTS_REQUIRED = (
    "live_sets",
    "live_card_rows",
    "live_active",
    "live_deprecated",
    "poll_date",
    "schema_version",
    "user_version",
    "dist_version",
    "dist_schema",
    "test_baseline",
)

STATUS_REQUIRED = tuple(STATUS_PATTERNS)

LIVE_TOURNEY_SLICE = re.compile(
    rf"赛事实时库（{DATE} 轮询后）.*?(?=；|。|dist `|$)",
    re.M,
)
DIST_SNAP_SLICE = re.compile(
    r"(?:快照含 |的赛事快照：).*?(?=；|。|$)",
    re.M,
)
SLICE_FIELDS = {
    "live_tournaments",
    "live_decks",
    "live_appearances",
    "live_deck_cards",
    "live_pairings",
    "live_tourney_date",
    "dist_tournaments",
    "dist_decks",
    "dist_appearances",
    "dist_pairings",
}


@dataclass(frozen=True)
class CheckResult:
    ok: bool
    errors: tuple[str, ...]


def _norm(value: str) -> str:
    return value.replace(",", "").replace("%20", " ").strip()


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _status_section(text: str) -> str:
    match = re.search(r"(?P<section>\*\*当前数据（.*?)(?:\n## |\Z)", text, re.S)
    header = "\n".join(text.splitlines()[:8])
    section = match.group("section") if match else ""
    return f"{header}\n{section}"


def _parse_status(text: str) -> tuple[dict[str, str], list[str]]:
    section = _status_section(text)
    values: dict[str, str] = {}
    errors: list[str] = []
    for field, pattern in STATUS_PATTERNS.items():
        found = pattern.search(section)
        if not found:
            errors.append(f"STATUS.md missing {field}")
            continue
        values[field] = _norm(found.group("value"))
    if {"live_card_rows", "live_active", "live_deprecated"} <= values.keys():
        rows = int(values["live_card_rows"])
        active = int(values["live_active"])
        deprecated = int(values["live_deprecated"])
        if rows != active + deprecated:
            errors.append(
                "STATUS.md live_card_rows "
                f"{values['live_card_rows']} != live_active {values['live_active']} "
                f"+ live_deprecated {values['live_deprecated']}"
            )
    dates_present = {"updated_date", "poll_date"} <= values.keys()
    if dates_present and values["updated_date"] != values["poll_date"]:
        errors.append(
            "STATUS.md poll_date "
            f"{values['poll_date']} != updated_date {values['updated_date']}"
        )
    if (
        {"live_tourney_date", "poll_date"} <= values.keys()
        and values["live_tourney_date"] != values["poll_date"]
    ):
        errors.append(
            "STATUS.md live_tourney_date "
            f"{values['live_tourney_date']} != poll_date {values['poll_date']}"
        )
    return values, errors


def _collect_claims(
    text: str, patterns: tuple[tuple[str, re.Pattern[str]], ...]
) -> dict[str, list[str]]:
    claims: dict[str, list[str]] = {}
    live_text = "\n".join(match.group(0) for match in LIVE_TOURNEY_SLICE.finditer(text))
    dist_text = "\n".join(match.group(0) for match in DIST_SNAP_SLICE.finditer(text))
    live_fields = {
        "live_tournaments",
        "live_decks",
        "live_appearances",
        "live_deck_cards",
        "live_pairings",
    }
    for field, pattern in patterns:
        haystack = text
        if field.startswith("live_tourney") or field in live_fields:
            haystack = live_text or text
        elif field.startswith("dist_") and field in SLICE_FIELDS:
            haystack = dist_text or text
        for match in pattern.finditer(haystack):
            claims.setdefault(field, []).append(_norm(match.group("value")))
    return claims


def _compare_claims(
    doc_name: str,
    claims: dict[str, list[str]],
    expected: dict[str, str],
    required: tuple[str, ...],
) -> list[str]:
    errors: list[str] = []
    for field in required:
        if field not in claims:
            errors.append(f"{doc_name} missing {field}")
    for field, values in claims.items():
        if field not in expected:
            continue
        want = expected[field]
        for got in values:
            if got != want:
                errors.append(f"{doc_name} {field} {got} != STATUS.md {want}")
        unique = set(values)
        if len(unique) > 1:
            errors.append(f"{doc_name} {field} internally inconsistent: {sorted(unique)}")
    return errors


def _check_live_dist_separation(readme: str, expected: dict[str, str]) -> list[str]:
    errors: list[str] = []
    preview = ""
    for line in readme.splitlines():
        if line.startswith("> 卡牌实时库"):
            preview = line
            break
    if not preview:
        errors.append("README.md missing 快速预览 live/dist summary")
        return errors
    labeled = "赛事实时库" in preview and "dist `" in preview and "赛事快照" in preview
    if not labeled:
        errors.append("README.md 快速预览 must label 赛事实时库 and dist 赛事快照 separately")
    live_idx = preview.find("赛事实时库")
    dist_idx = preview.find("赛事快照")
    if live_idx != -1 and dist_idx != -1 and live_idx > dist_idx:
        errors.append("README.md 快速预览 lists dist snapshot before live tournament counts")
    live_slice = preview[live_idx:dist_idx] if live_idx != -1 and dist_idx != -1 else ""
    dist_slice = preview[dist_idx:] if dist_idx != -1 else ""
    live_n = expected.get("live_tournaments")
    dist_n = expected.get("dist_tournaments")
    if live_n and dist_n and live_n != dist_n:
        live_fmt = f"{int(live_n):,}"
        dist_fmt = f"{int(dist_n):,}"
        if dist_fmt in live_slice or dist_n in live_slice:
            errors.append(
                "README.md live tournament block conflates dist_tournaments "
                f"{dist_n} with live_tournaments {live_n}"
            )
        if live_fmt in dist_slice or live_n in dist_slice:
            errors.append(
                "README.md dist snapshot block conflates live_tournaments "
                f"{live_n} with dist_tournaments {dist_n}"
            )
    return errors


def check_docs(root: Path) -> CheckResult:
    errors: list[str] = []
    texts: dict[str, str] = {}
    for name in DOC_NAMES:
        path = root / name
        if not path.is_file():
            errors.append(f"missing {name}")
            continue
        texts[name] = _read(path)
    if errors:
        return CheckResult(False, tuple(errors))

    expected, status_errors = _parse_status(texts["STATUS.md"])
    errors.extend(status_errors)
    if any(field not in expected for field in STATUS_REQUIRED):
        return CheckResult(False, tuple(errors))

    readme_claims = _collect_claims(texts["README.md"], README_CLAIM_PATTERNS)
    agents_claims = _collect_claims(texts["AGENTS.md"], AGENTS_CLAIM_PATTERNS)
    errors.extend(_compare_claims("README.md", readme_claims, expected, README_REQUIRED))
    errors.extend(_compare_claims("AGENTS.md", agents_claims, expected, AGENTS_REQUIRED))
    errors.extend(_check_live_dist_separation(texts["README.md"], expected))
    return CheckResult(not errors, tuple(errors))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check README/AGENTS/STATUS summary consistency")
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parents[1],
        help="repository root containing STATUS.md, README.md, and AGENTS.md",
    )
    args = parser.parse_args(argv)
    result = check_docs(args.root)
    if result.ok:
        print("doc consistency ok")
        return 0
    for error in result.errors:
        print(error, file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
