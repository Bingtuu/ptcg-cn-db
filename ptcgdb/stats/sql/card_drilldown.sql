-- card_drilldown.sql — 单卡/单 archetype 逐赛事钻取（PRD FR-9.7 stats card）
-- 每场赛事一行：携带出战条目数、名次权重携带份额、top-cut 携带数、最佳名次。
-- 粒度（:granularity，v1.26 task 042）：card（默认）:group_key = name_group 归组 key；
--   archetype 时 :group_key 传 decks.archetype_name（stat_scope 过滤不适用，忽略）。
-- 参数：:group_key + 标准窗口/过滤参数（:as_of :date_from :date_to :scope :division
--       :tiers :include_qual :include_team :basis('cn'|'intl_aligned'|'jp'|NULL=全部，v1.14)
--       :granularity('card'|'archetype'，v1.26)）
--       division 过滤语义（v1.14 续）：division IS NULL 的赛事不因 :division 被排除
WITH eligible AS (
	SELECT tournament_id, name, tier, date, topcut_slots,
	       static_weight * pow(0.5, (julianday(:as_of) - julianday(date)) / 90.0) AS w_t
	FROM v_tournament_weights
	WHERE date BETWEEN :date_from AND :date_to
	  AND (:division IS NULL OR division = :division OR division IS NULL)
	  AND (:include_qual = 1 OR is_qual = 0)
	  AND (:include_team = 1 OR is_team = 0)
	  AND (:tiers IS NULL OR INSTR(',' || :tiers || ',', ',' || tier || ',') > 0)
	  AND (:basis IS NULL OR basis = :basis)
	  AND format = 'standard'  -- 赛制口径（v1.45，task 082）：只含标准赛制，未知赛制（NULL）不进池
	  AND static_weight IS NOT NULL
),
app AS (
	SELECT a.tournament_id, a.appearance_id, a.deck_id, a.rank,
	       CASE WHEN a.points IS NOT NULL AND a.points > 0 THEN a.points
	            ELSE 1.0 / a.rank END AS w_d
	FROM deck_appearances a
	JOIN decks d ON d.deck_id = a.deck_id AND d.mapping_status = 'full'
	WHERE a.tournament_id IN (SELECT tournament_id FROM eligible)
),
norm AS (
	SELECT tournament_id, appearance_id, deck_id, rank,
	       w_d / SUM(w_d) OVER (PARTITION BY tournament_id) AS w_share
	FROM app
),
per_app AS (
	SELECT tournament_id, appearance_id, MAX(rank) AS rank, MAX(carry) AS carry
	FROM (
		SELECT v.tournament_id, v.appearance_id, v.rank, n.w_share AS carry
		FROM v_stat_deck_cards v
		JOIN norm n ON n.appearance_id = v.appearance_id
		WHERE :granularity = 'card'
		  AND v.group_key = :group_key
		  AND INSTR(',' || :scope || ',', ',' || v.stat_scope || ',') > 0
		UNION ALL
		SELECT n.tournament_id, n.appearance_id, n.rank, n.w_share
		FROM norm n
		JOIN decks d ON d.deck_id = n.deck_id
		WHERE :granularity = 'archetype'
		  AND d.archetype_name = :group_key
	)
	GROUP BY tournament_id, appearance_id
)
SELECT e.tournament_id, e.name AS tournament_name, e.date, e.tier,
       COUNT(*) AS n_decks,
       SUM(p.carry) AS weighted_carry,
       SUM(CASE WHEN p.rank <= e.topcut_slots THEN 1 ELSE 0 END) AS topcut_decks,
       MIN(p.rank) AS best_rank
FROM per_app p
JOIN eligible e ON e.tournament_id = p.tournament_id
GROUP BY e.tournament_id
ORDER BY e.date DESC, e.tournament_id;
