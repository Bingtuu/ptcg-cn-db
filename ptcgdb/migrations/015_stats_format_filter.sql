-- 015：统计池排除非标准赛制赛事（task 082，2026-12-20 拍板，PRD v1.45 FR-9.4）
-- mik 城市赛存在 regulation=Expanded 开放赛制场次（regulationMark=EXP，卡组可含
-- 退标卡），上游字段保真入库不动，但六个 canonical SQL 的 eligible 需按
-- format='standard' 过滤——视图加 format 列承载该过滤（过滤本身在 canonical
-- SQL，视图只封装连接与列供给，不含业务公式）。
-- 纯加列不影响既有消费；SQLite 不支持 CREATE OR REPLACE VIEW，DROP 后重建
-- （v_stat_deck_cards / v_pairing_players 不动）。jsonldb._DDL 已同步
-- （tests/test_stats_view_sync.py 对拍守卫）。

DROP VIEW IF EXISTS v_tournament_weights;
CREATE VIEW v_tournament_weights AS
SELECT
	tournament_id,
	name,
	tier,
	tier_coef,
	division,
	date,
	participant_count,
	topcut_slots,
	format,
	is_qual,
	is_team,
	CASE WHEN participant_count IS NULL THEN tier_coef
	     ELSE tier_coef * log10(participant_count) END AS static_weight,
	CASE source WHEN 'mik_moe' THEN 'cn' WHEN 'limitless' THEN 'intl_aligned'
	            WHEN 'limitless_site' THEN 'intl_aligned'
	            WHEN 'pokemon_card_jp' THEN 'jp' ELSE source END AS basis
FROM tournaments;
