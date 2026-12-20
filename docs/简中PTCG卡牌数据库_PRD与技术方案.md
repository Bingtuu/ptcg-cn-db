# 简中PTCG标准环境卡牌数据库 —— 产品需求文档（PRD）与技术方案

| 项目 | 内容 |
|---|---|
| 文档版本 | v1.45 |
| 日期 | 2026-12-20 |
| 状态 | D1 已定（M0：路线 B，tcg.mik.moe 为主源，见第 14 章）；M1~M4 已完成（Phase 1a/1b/1c + 验收 A1~A8 全过），Phase 1 收官 |
| 修订记录 | v1.1：移除卡图采集与存储（数据形态为纯文本/结构化数据）；明确交互形态为 CLI/TUI<br>v1.2：按评审意见修订——card_id 与卡号口径、编号外卡对账口径、白名单关联语义、基本能量建模；修正"宝可装置3.0/宝可齿轮3.0"同名规则来源；快照 override 冻结；JSON 字段示例、索引、服务条款风险；移除 D2<br>v1.3：按外部调研（简中赛制核查 / 开源项目对标 / 数据基建接口调研）修订——**重构基本能量合法性**（妖能量反例：标准 8 种 / 开放 9 种，进快照，废弃全局特判）；新增赛制标记**"视作"覆盖**（天空之柱视作B）、V-UNION 部件建模、`is_tera`、owner 进化封闭泛化（5 组训练家宝可梦）、开放赛制白名单（34 种）与"特别的卡牌"外链监控；**导出契约扩为七件套**（manifest/checksums/sets/relations）+ **双轨版本化**（日历版本 + schema SemVer）；新增**下游 SDK 设计**（open_db/open_jsonl 双后端、合法性一等公民函数）；技术栈调整（SQLAlchemy 2 替代 SQLModel、PRAGMA user_version 替代 Alembic）；补充 2.6 开源对标；验收标准与里程碑同步更新<br>v1.4：task 007 按赛制页正文逐名核定——开放赛制过去系列白名单 **34 种→32 种**（多出 6 种而非 8 种），§2.1/FR-5.4/A1/A4/附录 A 同步修正；种子文件 `config/legality/` 落为白名单结构化事实来源<br>v1.4（续，task 012 统一修订）：合并 M1/M2 实测偏差——①FR-2.3 对账改**条目 setCode + (setCode, cardIndex) 全局去重**口径（附赠能量卡跨系列重复列出，目录口径产生 15 个假缺口），§7.1 expected_count=mik cardsNum 含编号外卡、expected_secret_count 留 NULL；②attacks 子结构新增 **`cost_modifier`** 增量字段（TAG TEAM GX "WWC+" 追加费用，§7.2 示例同步）；③§7.1 主键口径：特典系列 product setCode='PROMO' 与目录 setId 不一致，sets 主键用目录 set_id；④FR-2.3 规则 6 本期为 DB vs raw 同源自验（单源，跨源比对待 Phase 2）、规则 1 增源数据缺失豁免（SSP-195）与基本能量标记可空豁免；⑤简中暂无太晶卡样本（§2.1 补注、A3 改样本出现后补验）；⑥task 011 已并入 legality.json `errata` 键（JSONL 后端 effective_text 用）；⑦D1 决策结果全文同步（§2.3 定位、FR-1.1/1.2 主源= mik.moe、§7.4 规模改实测值 12,420/5,320、§8 架构图、风险登记册、第 14 章改决策记录）<br>v1.4（续，task 014 实测订正）：§2.1 "特别的卡牌"外链（`/tcg-rules-regulation-extra/`）实测为**特殊机制图文说明页**（GX/棱镜之星/究极异兽/TAG TEAM/V-UNION），非"视作覆盖"清单——L1 对其只做正文 hash 监控 + needs_manual 提案，v1.3 推测作废<br>v1.5：按 2026-08-01 校验源与映射源调研（task 021）修订——**跨语言映射取消繁中方向、新增日文原版**：链路改为 简中 ──(mik raw 英文桥 `setCodeEn/cardIndexEn/nameEn`)──▶ EN ──(TCGdex 同 card ID 多语言共构)──▶ JP，官方 pokemon-card.com 卡查仅作 JP 抽样权威核对，不爬繁中站；`name_zh_tw` 保留预留不填充；**校验源矩阵更新**：TCGdex 已收录全部简中系列壳（set_id 与本库一致）但卡级数据 0%——**系列级跨源对账**（系列名+卡数）落地（FR-1.2 / FR-2.3 规则 6），卡级跨源仍待 zh-cn 实装（风险登记册跟踪）；mik.moe 赛事数据库（2023 广州大师赛以来官方积分赛卡组）列为 `validate_deck` 真实卡组校验源；`external_ids.system` 枚举改 `{mik_en, tcgdex, pokemon_card_jp}`<br>v1.5（续，排期调整）：M5 瘦身为 derive 跨系列进化解析（技术债先行）；A2/A3 卡面人工比对独立为 M8 收尾里程碑（需用户在场），M6/M7 不依赖其完成<br>v1.6：按 task 023 实测修订——**v1.5「TCGdex 同 ID 多语言共构取 JP」前提证伪**（EN/JA 卡 id 不共构，交集仅个位数；列表端点无 dexId）：§2.4 JP 映射改**名字级 dexId 链**（EN TCGdex id → pokemon-tcg-data 卡数据 `nationalPokedexNumbers` → PokéAPI 物种名表日文名 + 形态/机制开放词表；基本能量词表定名；训练家/特殊能量本里程碑不填充入 question 清单）；EN 桥 → TCGdex set 映射改**名字连接 + 词表覆盖**（ptcd/TCGdex set id 自 SV 代分叉实测），实测解析率 99.88%；置信度分档新增 `species-linked`；数据源矩阵新增 PokéAPI CSV<br>v1.7：task 025 同名计数引擎设计定稿——FR-3.4 展开为**逐条形式化计数语义**（deck_size=60；单卡/同名组双层上限判定；ACE SPEC 与光辉全卡组 ≤1；◇ 同名 ≤1；V-UNION 部件各 1 且组总 ≤4）；FR-8 `validate_deck` **Violation 语义全集定义**（kind 新增 `unknown_card`/`radiant_limit`（additive）；`evolution_chain` 定死为**预留类型**——官方卡组构筑规则无进化链完整性要求，当前规则集不产生）；DeckReport 字段定稿（ok/deck_size/format/date/snapshot_id/violations，Violation 增 `count`）<br>v1.8：task 027 赛事卡组数据源调研落地 + 数据模型设计——**mik.moe 赛事 API 全端点实测打通**（series-list → list → rank-individual → deck/detail，卡组卡标识 = setCode+cardIndex 与本库主键一致，零映射成本）；EN 源 = **Limitless TCG 官方 API**（play.limitlesstcg.com，匿名 50req/5min，PTCGO set code + number → name_en 桥）；JP 源 = players.pokemon-card.com JSON 壳（名次+卡组码，卡表渲染后置）。新增 **FR-9 赛事卡组与统计基建**：采集范围限定**仅可映射到简中环境的卡组**（EN/JP 按映射率分档 mapping_status）；§7.5 tournaments/decks/deck_cards 三表；**统计范围 = 宝可梦/支援者/竞技场**（能量/物品/宝可梦道具不进统计），统计粒度 = name_group；胜率语义诚实声明为**名次加权使用率 / top-cut 转化率**（mik 无逐局对阵，逐局 matchup 仅 Limitless pairings 可得，后置）；里程碑新增 M9<br>v1.9：task 027 统计指标体系定稿——FR-9.4 展开为**三指标**：①**加权出场率 WUR**（卡组名次权重[官方积分优先、无则 1/rank] 赛事内份额化 × 赛事权重[tier 系数开放词表 × log 人数 × 半衰期 90 天时间衰减]）；②**胜率 WR 分层**（A 层 Limitless record/pairings 真实胜率、镜像对局剔除；B 层 mik 无逐局数据 → top-cut 转化率代理，与 deck-static-by-tour 对账）；③**加权胜率 WWS = WUR × 贝叶斯收缩胜率**（A 层向 0.5 收缩 k=20 等效局；B 层向赛事基准转化率收缩 k=10 等效卡组）；每指标附样本量 n 与口径标签、低样本 low_confidence 标记<br>v1.10：统计可复算性与查询层设计（task 029 设计）——**FR-9.6 可复算性契约**（一切公布指标可由库存事实 + 公开公式复算；权重输入全量落库[tier_coef 物化/topcut_slots/参赛人数/日期]，指标只作派生不落真相；canonical SQL 单一事实源 `ptcgdb/stats/sql/`；name_group 与 tiers 词表 hash 入 meta/manifest；数据质量门：60 张/count 和/唯一性/{source}:{source_id} 主键口径/FK 强制）；§7.5 修订（tournaments 加 topcut_slots/tier_coef、decks 加 record 三列）+ 物化视图 v_stat_deck_cards/v_tournament_weights；**FR-9.7 统计与查询接口**（`ptcgdb stats` 子命令组 usage/winrate/wws/card/overview + `ptcgdb query` 只读 ad-hoc SQL + SDK stats_* 函数 + 导出追加赛事四件套）；M9 拆分 M9-1 数据管线 / M9-2 统计与查询层 / M9-3 EN Limitless<br>v1.10（续，task 027 实测订正）：**mik deckId 实测为卡组内容实体**——同一套 60 张清单按内容去重、可被多名选手/多场赛事共用（真实采集 1,396 个名次条目 vs 1,252 套内容；97 套内容跨赛事；存在同一赛事两个名次共用同一 deckId 的实例）——§7.5 拆表：decks=内容实体（variant/deck_code/映射状态），新增 **deck_appearances** 出战条目表（名次/积分/选手/A 层 record 挂此，PK(deck_id, tournament_id, rank)）；FR-9.2 数据模型、FR-9.4 统计口径（"卡组数"=出战条目数，与 deck-static-by-tour variant count 可对账）、FR-9.7 视图（四表联查）同步；migration 005 重建赛事三表（004 数据可由 raw 重 ingest，特性未发布无下游）<br>v1.11：A2 卡面人工比对（task 020，100/100 核销）三件技术债修复（task 030）——①**F-01 number_display 分母改种子口径**：A2 实测翻案"mik cardsNum=卡面分母"旧注（卡面分母=商品主列表收录数，5 系列数据点 207/414/151/045/222 + CBB* 宝石包 PPNN/包内卡数复合编号），§7.1 新增 `card_face_total`（种子 `config/set_card_face_totals.yml`：实测 > TCGdex zh-cn 壳 official[sanity 门] > CBB 按包），§7.2 number_display 未覆盖系列只显分子；②**F-02 mik 双重列示别名**：§7.2 新增 `alias_of`（16 张字母编号基本能量=同系列数字条目 raw 全等重复，数字为正本，主键与总数口径不动）；③**F-03 太晶翻案**：v1.4 ⑤"暂无太晶样本"作废——mik 无太晶信号，`is_tera` 改走 ptcd EN 卡 `subtypes` 印刷级识别（mapping 层 `map-tera` 富化），rule_box_type 维持 ex；§7.2 text_raw 口径订正为**不含规则框文本**（mik 源不提供，原"含规则框文本"注记错误）<br>v1.12：task 026 落地——**FR-8 `validate_deck` 实装**（组合 build_pool + check_counts，banned/not_legal 互斥禁卡优先，按 card_id 逐卡报告附 copies 数；SDK 双后端同一契约 + CLI `ptcgdb deck-check`）；新增**卡表 YAML 输入格式**（FR-8 末）：`cards` 为 card_id → 数量映射，文件内 `format`/`date` 可选、CLI 选项覆盖、日期默认当天；DeckReport.date 类型定死为 date（与 LegalityPool 一致，原示意注记 str 作废）<br>v1.13：task 028 调研定稿——**FR-9.1a EN/JP 对齐与筛选口径**：内容时代对齐（对齐判据=卡级映射 mapping_status='full'，日期窗口仅成本先验，当前=国际 G/H/I 赛季 2025-04~2026-04-09）；质量筛选（官方系列赛 Regional/IC/Special/League Cup≥32 人 + 名次 Top Cut/Cup Top 8，线上 code 赛不收；pairings 逐局全量保留）；EN 备选源 TopDeck.gg、JP 对齐候选 PokecaBook/ポケカ飯 入档；EN/JP 样本口径标签 basis=intl_aligned 不与 CN 混同<br>v1.13（续，task 028）：**FR-9.1b 赛事环境推导与落库**——三赛区旋转日历种子 `config/tournament_envs.yml`（EN 2025-04-11 G/H/I→2026-04-10 H/I/J；JP 2025-01-24 G/H/I、2025-12-19~2026-01-22 过渡期 G~J、2026-01-23 H/I/J，均附官方公告 source_url；CN 复用合法性快照种子不另维护），`tournaments.env` 由日期∩日历段推导（migration user_version 8）+ 卡组最大赛制标记交叉校验（不符告警不拒收）；**范围收口（2026-08-04 拍板）**：以当前简中比赛环境（standard 2026-07-16 起 G/H/I）为收集与维护起点，历史赛事不回填、历史日历段不补录，对齐窗口随简中环境演进滚动前移<br>v1.14（task 028 实现段）：**§7.5 新增 pairings 表**（逐桌对阵：tournament_id/phase/round/table 主键，player1/player2/winner，WR A 层与镜像剔除的事实源；topcut_slots 由 phase=2 去重选手数反推落库，补 mik 缺口）+ **basis 口径标签物化**（`v_stat_deck_cards`/`v_tournament_weights` 加 basis 列：source→basis 映射 mik_moe→cn / limitless→intl_aligned / pokemon_card_jp→jp，migration user_version 9）+ FR-9.7 CLI/SDK 增 `--basis` 过滤参数（默认 cn，intl_aligned 不与 CN 混同）；tier 词表扩 intl 四档（regional=1.5 有 FR-9.4 依据，international=4.0/special=1.5/league_cup=1.0 为推断值，2026-08-08 用户拍板采纳）<br>v1.15：task 028 收尾（M9-3 完成，2026-08-08）——**主站 HTML 收录通道落地**（FR-9.1a 续：API 通道全窗口实测仅 accepted 5 场——Limitless 是在线赛平台、官方线下大赛在 RK9 跑、主站人工收录其 Top Cut——故扩主站通道，source='limitless_site' 双通道区分、basis 同 intl_aligned；名次截断 SITE_CUT_LIMITS[regional/international/special ≤32 / league_cup ≤8，采集端与入库端共用单一事实源]；standings 全交表 record 三列 NULL 不猜；topcut_slots=截断名次数物化；JP 国内赛事拒收、JP 对齐二期再议；migration 010 两视图 basis 加 limitless_site→intl_aligned，user_version=10）+ **decklist 映射链 paren_strip 回退层**（CN 桥 0 命中时剥英文卡名尾部括号修饰再试——ptcd 修饰名如 "Boss's Orders (PAL 172)"，修复后 302 行获映射、Boss's Orders/Professor's Research 未解析归零）+ 实测规模：73 赛（mik 26 + limitless 8 + limitless_site 39），主站通道 923 卡组 full=425/partial=498、NAIC 2025 与主站页 archetype 12/12 对账一致；验收报告 `reports/task028-limitless-20260808.md`<br>v1.16：task 032 按用户数据验收拍板修订——①**Worlds 补录**：tier 词表加 worlds=6.0（推断值拍板：邀请制赛季收官，权重略压 IC），主站名称模式与 SITE_CUT_LIMITS（=32 与 IC 同档）配套；②**FR-9 续 映射缺口标识与可刷新**：新表 `deck_card_misses`（migration 011，对内运维表不导出）——未解析条目显性清单（raw_set/raw_number/ptcd 定位名/miss_kind=NoCNPrinting 类开放字符串/resolved 回写）；设计依据=映射是**卡身份判定非环境合法性判定**，卡池增长只让 partial→full **单调升级永不降级**（简中进 Mega 环境后历史数据合理刷新）；`remap-decks` CLI（未解 miss 用当前卡池重跑映射链，命中回写 deck_cards+重算 mapping_status，幂等）+ `backfill-misses`（DB 锚定回填，不重跑 ingest-limitless——已清除的窗口外残留 raw 仍在）；task 031 将 remap 挂 L0 钩子。实测：1,584 缺口全显性化（37 名全 no_cn_printing），remap 首跑清偿 API 通道 128 条 Boss's Orders 历史缺口（full 122→142）；③窗口外冒烟残留清除（3 场 2026-07/08 SEASAC 杯，用户拍板）；④统计只消费 full 口径用户确认接受。验收报告 `reports/task032-misses-remap-20260809.md`<br>v1.17：task 031 赛事数据刷新管线——新增 **FR-9.8**：①ingest 窗口守卫（窗口外 raw 永不入库，防 append-only 残留吃回）；②L0 新卡合入后自动 remap（task 032 引擎挂钩子，CHANGELOG 同块留痕）；③`recaliber` 命令（词表 hash 漂移 → tier_coef 全量重物化 + meta 刷新 + CHANGELOG）；④`monitor tourneys` 增量编排（mik 断点续传轮询 + EN 近 N 天强制重抓[赛后 decklist 延迟公开]）<br>v1.18：task 033 亚洲联赛收录与分类规则配置化——FR-9.1a ①赛事等级口径纳入 EN 卡亚洲联赛（Master Ball / Korean / Premier Ball League）；主站分类规则（tier 正则 + 名次截断 + 拒收清单）由代码常量配置化为 `config/site_tournament_rules.yml` 单一事实源；拒收范围收窄为 JP 卡国内赛（Japan Championships/Champions League/JCS，日文卡名 EN 桥走不通）<br>v1.19：task 034 mik 赛事 topcut_slots 反推物化——CN 主源 26 场 topcut_slots 全 NULL 的缺口改由 deck-static-by-tour raw 的 topcutTimes（五档累计数组）最外档列向合计解出：校验链（已有值不覆盖；0 人场/双卡组赛/空 static 跳过；合计非单调、外档>人数、外档 ∉ {4,8,16,32} 转 question 不猜）约束下物化 9 场=16，CN 样本 B 层胜率/WWS 自此非空；新增 `backfill-topcut [--fetch]` 命令 + ingest-tourneys 尾部钩子，历史与增量一套代码<br>v1.20：JP 对齐二期拍板落地（2026-08-14，task 035 调研三档方案 → 用户选甲 + 成本守卫，task 036/037 立项）——①**红线定向放宽**：pokemon-card.com 仅 `/deck/confirm.html/deckID/{码}` 端点对 JP 对齐窗口内（JA 旋转日历 GHI 段）官方赛事上位卡组码开放定向批量解析（5s/请求 + 熔断 + 断点续传 + 请求台账，FR-9.5），其余官方站页面抽样红线（≤35 请求）不变；②**成本守卫**：采集前先出请求量估算，超闸门（默认 500 请求，task 037 开工可拍板调整）降级只收最高等级场次（PJCS/チャンピオンズリーグ）；③§2.4 trainer/特殊能量 name_ja 填充解除 v1.6「本里程碑不填充」注记（task 036：TCGdex JA 重抓 + 挂接词表 + ACE SPEC 后缀剥离，卡级路线前置）；④里程碑表新增 M10（JP 对齐二期）<br>v1.21：task 037 T4（JP 对齐二期卡级管线规则层）——①`alignment_window(region)` 泛化为按赛区取值 + 段匹配改**超集语义**（CN 当前段标记 ⊆ 赛区段标记，含 JA GHIJ 过渡期；EN 数值不变，JA 窗口=2025-01-24~2026-01-22 与 FR-9.5 拍板一致，窗口仅成本先验不变，FR-9.1a 同步）；②JP 聚合站分类规则配置化为 `config/jp_tournament_rules.yml` 单一事实源（pokecabook 分类 slug→tier/拒收理由 + 名次词→rank，加载即校验 tier ∈ 词表，采集端与入库端共用）；③tier 词表补 JP 别名（ポケモンジャパンチャンピオンシップス→pjcs、チャンピオンズリーグ→cl、シティリーグ/City League→city，复用既有档不加新档）<br>v1.21（续，task 037 T7 ingest）：①JP 聚合站通道 tier 判定新增**标题 override** 配置项 `title_tier_overrides`（PJCS 无独立分类 slug、混在 champions 分类，T5 实网双证；event/文章标题子串命中 → tier 覆盖分类 slug 档，FR-9.1a 同步）；②deck confirm 成本守卫判定落**采集计划快照** `data/raw/pokemon-card-jp/plan.json`（decision/window/selected_codes/gate，T6 scrape 尾部落盘，T7 ingest 据此执行降级过滤，缺失按 full 宽容，FR-9.5 同步）<br>v1.21（续，task 037 T9 实跑）：①映射链多候选**同 name_group 裁决**（env 收窄 → 最新印刷，跨组维持 ambiguous，FR-9.1a 同步）；②**人数因子中性化**——participant_count=NULL 时 W_t 静态权重件 = tier_coef 单因子（migration 012 重建 v_tournament_weights，FR-9.4 同步）；③**B 层口径**——winrate_b/wws canonical SQL 排除 participant_count NULL 赛事，JP 样本仅产 WUR（FR-9.4 同步）<br>v1.22：task 038 Phase 3 效果粗粒度标签层词表定稿——§6.4「词表 ≤20」修订为「意图标签 28 + 机制 flag 3（初版 23，GHI 实测零命中浮出 5 个新类别经用户拍板追加，开放追加）」（两轮全库实证 review + 用户抽查 7 卡 + 三套装 603 文本查漏驱动）；effect_tags 填充结构定稿 {tags, detail{attacks/ability/text/flags}}；新增特性的扩展流程 = L0 question 清单浮出 → 词表 yml 追加（零代码）→ 幂等复跑 <br>v1.23：task 039 标注器落库——effect_tags 结构追加 **`labels` 键**（{tags, detail, labels}）：ingest 既有 mik 机制标签派生（一击/连击/汇流/古代/未来/究极异兽，原 list 形态）原样保留进 labels 不丢失（2026-08-22 用户拍板）；标注器 `tag_card` 幂等转换 list→dict，重标时 labels 随行保留 <br>v1.24：task 040 抽检核销与管线收官——§6.4 词表条目新增 **`exclude` 段级否定守卫**；四桶收窄核销口径落档（lock 行为锚定 / ko 排除「使用」/ spread 排除自伤 / modifier 限定变更类 / hand_disrupt 对手向锚定 + 删裸词）；**99 张人工抽检**（91 正确 / 7 误标 / 1 漏标，全修）→ 新增第 29 意图标签 **`cooldown`**（招式冷却自 lock 拆出，258 卡大宗）+ evolution 类别引用收窄（146 卡摘除）+ status 条件/继承引用收窄（32 卡，恢复类保留系拍板）+ energy_accel 禁跨句 + protection 伤害锚定 + hand_disrupt 补「对手手牌放回牌库」变体（18 卡）；**L0 钩子实装**（activate 后新系列自动复跑标注器，unknown 卡号随 L0 报告 + CHANGELOG 浮出）；新增 CLI `tag-effects-audit` 多命中桶审查工具；导出 schema.md 附 EffectTags/EffectTagDetail 模型契约行<br>v1.25：Phase 4 开工（设计文档 `docs/superpowers/specs/2026-08-23-phase4-统计深化-design.md`，拍板范围 = 模拟基建 + 统计深化、统计先行）——**M12-1 pairings 消费层（task 041）**：①WR A 层**镜像剔除实装**（FR-9.4 ② 口径订正：`--mirror exclude` 仅消费 pairings 覆盖赛事、逐局判定镜像，与 record 汇总口径并列不混算）；②新增 **matchup 对阵矩阵**（FR-9.7：`stats matchup` / SDK `stats_matchup`，archetype×archetype 有向长表，不按 mapping_status 过滤）；③migration 013 `v_pairing_players` 关联视图（pairings ⋈ appearances，多重 appearance 防御性剔除不猜）；④口径文档化双处 = PRD + README.md<br>v1.26：**M12-2 archetype 级统计（task 042）**——三指标 canonical SQL 新增 `:granularity` 命名参数（card 默认 / archetype）：统计单元 name_group ↔ `decks.archetype_name` 切换、权重公式不变；archetype 粒度为卡组级去重（一出战条目一权重，不再按卡展开）、`stat_scope` 卡级过滤不适用并回显；archetype_name NULL/空排除计数回显；跨语言命名分裂不治理（basis 内同源一致，`--basis all` 混合如实呈现 + meta 警告）；archetype 开放字符串不建词表不归并<br>v1.27：**M12-3 收官（task 043）**——①导出追加第十四件 `cards.parquet`（cards 表全列，effect_tags JSON 原样字符串列；pyarrow 依赖进 pyproject；`--no-parquet` 开关；checksums/manifest 同步登记）；②新增 **FR-10 sim 骨架契约**（模拟结果独立库红线重申 + 关联键 card_id/name_group/快照 id + sim_runs→sim_matches→sim_games 三层方向性骨架，细表结构后置到下游规则引擎项目）<br>v1.28：task 044 下游 battlefrontier 支撑批开工——**FR-2.3 新增扩展规则「text_raw 逐字保真」**（全库 DB vs raw description 逐字比对，非抽样；ingest 变换链固化为零变换——`ingest.py` text_raw = description or ""，故任何不一致即缺陷；text_raw 与 description 双空豁免同规则 1 口径；raw_dir 缺失时跳过，与能量保序/抽样比对一致）。动机：规则 6 抽样只比卡名/HP/招式名不覆盖 text_raw，而下游 DSL 定义库注释引用 text_raw 原文、原文错则锚点错。实测 12,420 张 failures=0（双空豁免 235 张），全量 validate ~21s<br>v1.29：task 045 支撑批——**SDK 追加卡组查询接口**（FR-9.7 SDK 段：`get_deck(deck_id)` / `list_decks(archetype, date_from, date_to, mapping_status='full', limit, offset)`，双后端同一契约，返回 frozen `Deck`[内容实体 + `DeckCardRecord` 卡表 + `DeckAppearance` 出战史含 tournament_date 冗余]；mapping_status 默认 'full' 封装统计口径 FR-9.1，传 None 不过滤；窗口 = 存在出战条目其赛事日期 ∈ 闭区间、日期 NULL 不进窗口不猜；deck_id 升序分页稳定）+ **合法性接口实例级缓存**（legal_at 按 (format, date) 缓存 LegalityPool、cards/snapshots/errata 实例内加载一次；实测 legal_at 0.94s/次、effective_text 0.80s/次全量物化问题清偿；语义 = 后端实例为只读快照，L0 增量后需重开实例）；下游 battlefrontier M3 Runner 批量拉对局池不再走裸 SQL<br>v1.30：task 046 跨源 EN 结构化字段对账——FR-2.3 规则 6 卡级跨源实装：第二源 = **ptcd（pokemon-tcg-data）EN 卡级 JSON**（task 021 调研时 TCGdex 列表端点被认定无卡级字段，046 实测证伪该端点确无 hp/attacks，改用已在 raw 层的 ptcd 144 套）；链路 CN card → external_ids(tcgdex) → TCGdex EN id → 套桥 + 编号归一（复用 ja.py）→ ptcd 卡；比对白名单五字段 hp/weakness/resistance/retreat_cost/attacks(cost 多重集合 + damage_base/modifier)，效果文本/罕贵度/赛制标记不比；两条 ptcd 口径：缺 retreatCost 键 = 免费撤退 0 费、cost 内 "Free" = 零费记法跳过；豁免五档（alias/no_bridge/no_ptcd_set/no_ptcd_card/ambiguous_key）+ 差异四分类零未知（modeling_ptcd_playable_item 建模口径差异 / shared_bridge_clean_print_exists 简中印刷级修订 / shared_bridge_no_clean_print 与 single_bridge_mismatch 人工核销待办）；实测 12,304 比对 12,201 一致（99.2%）/ 103 差异全归类（43+22+21+17）/ 豁免 116；CLI `reconcile-en`；TCGdex zh-cn 卡级 0% 现状不变<br>v1.31：task 047 勘误公告监控闭环——FR-5.3 供给侧补全：L1 公告监控命中勘误类关键词（勘误/补充说明/订正/更正）时 needs_manual 提案附带 `errata_drafts` 草稿骨架（config/errata yml 同形，人工字段留空不猜、notice_url/source_title 已填），`monitor proposals` 回显草稿条数；`ErrataSeed` 拒空串守卫未填草稿不可误导入；操作流程落 `config/errata/README.md`（提案 → 人工核对公告 → 填写 → legal-errata）<br>v1.32：task 049 效果文本句级切分与句级打标——§6.4 扩展：`EffectTagDetail` 追加 `sentences` 键（只加不删，随 cards.jsonl/parquet 带出）：确定性切分（句末符 。！？+ 换行、括号深度感知不切括号内）+ 句类三分类 effect/rule_reference/flavor（括号包裹整句 = 规则引用句，只标句类不打意图标签——根治规则引用句混入效果句的误标类）+ 句级意图标签复用同一词表；段级既有字段口径不变两层并存；零命中效果句归类清单兜底 unknown=0；分层红线 = db 到句级为止，参数化解析归下游 DSL 定义库（2026-08-28 三项拍板：存储形态 detail.sentences / 规则引用句不打标 / 进导出契约）<br>v1.33：task 054（30周年庆典预扩，2026-09-11）——**F-03 再翻案：mik 太晶信号实证存在**，`pokemonAttr.ancientTrait=="Tera"`（raw 全量 158 张 ⊂ task 030 ptcd 判定 166 张，8 张差集=ptcd-only 保留 map-tera 补）；§7.2 `is_tera` 派生口径改 **ingest 主信号（ancientTrait）∪ mapping 层（ptcd subtypes）并集**——30thC 卡无 EN 桥（setCodeEn/nameEn 全空），ancientTrait 是其唯一太晶信号；`eras.yml` 追加 Mega→特典（MP 超级进化特典卡占位，2026-09-11 两项用户拍板）；30thC「30周年庆典」已在 mik 列示（169 张，罕贵度 C/R/RR/无标记/AR/SAR/FUR 全在词表）<br>v1.33（续，task 054 演练段，2026-09-12）：**scratch 全链预演（ingest→validate→activate→tag-effects）抓到并清偿 4 个真实缺口**——①stages.yml 追加 4 个历代机制复刻 stage（`Level Up`/`LEGEND`/`Mega Evolution`/`BREAK Evolution`，恒等映射循 VMAX 先例、均不进 STAGE_RULE_BOX：M沙奈朵EX 系旧时代 2 奖赏 EX，mechanic="EX"→ex 正确，不可被 mega_ex=3 覆盖）；②派生映射补 `EX`→ex（旧时代大写）、label `SP`/`Mega` 恒等；③FR-2.3 规则 1 源数据缺失豁免扩展至 regulation_mark（30thC-136~157 复刻块 22 张 raw regulationMark 空串=赛制标记时代之前本真无标记，DB 忠实反映记 note 豁免；raw 有值 DB 空仍判失败）；④heal 词表补「移除伤害指示物」旧时代治疗措辞（既有库复跑 changed=0 零回归）；预演终态 169+1 全入、validate 全过、is_tera 10 张 ancientTrait 全核实、tag 卡级 unknown=0、句级未知句 3 条（甜甜萤弱点×3/时拉比硬币/帕路奇亚LV.X 选择换人，均一次性旧机制按不猜原则留 unknown）<br>v1.34：2026-09-19 发售日临场增量与赛制变更落地——①**赛制页 2026-09-16 版**：标准赛制 allowed_marks G/H/I→**G/H/I/J**（不退标纯新增），30th-P 特典 18 种出白名单（J 标直接合法）；开放赛制新增「商品编号 30thC（带标记）/30thDC/30th-P」条款——**建模拍板 = open allowed_marks 追加 J**（实测 J 标全量 = 30thC/30thDC/30thP/MP 四系列 202 张，唯一偏差 = MP-001 皮卡丘严格按条款不在 open 范围，用户拍板接受并留痕）；②**deprecated 状态首次实有数据**——mik 下架 8 条字段全等双重列示（7 条 `-1` 后缀同号宝可梦 + CSVH5C-NaN1，逐字段 diff 仅 cardIndex 差异），用户拍板置 deprecated（行保留可溯源、不删），`run_validations` 排除 deprecated 行（此前 deprecated 仅枚举值无实例，校验面未排除）；③**罕贵度词表 +RGB**（30thC-B/G/R 三张梦幻，30周年特别罕贵）；④**FR-9.8 续：monitor tourneys mik 通道收集起点底线守卫**——`envs.cn_collection_start()`（日历 cn 段最早 effective_from，旋转不漂移）作 ingest-tourneys `date_from` 下限，退赛前积压 raw 不入库（09-19 实测误收 47 场已清退还原）；⑤**task 052 收官拍板：swiss 仅 raw 留存不入库**（09-19 真实 ongoing 13 场 888 行穷举确认 list 项仅 {rank,points,name,pinCode}，无对阵/卡组、含昵称违反隐私最小化、赛后被 rank-individual 终版覆盖；CN pairings 供给确认不存在，pairings 表维持 limitless 通道唯一来源） <br>v1.35：task 056/057（2026-10-02 拍板）——**FR-9.1a 质量筛选口径定向放宽：Limitless 平台在线公开赛（online_open）收编**。动机 = 下游 matchup 矩阵启动门槛（头部格 n≥30）供给不足（task 056 调研：RK9 robots 封禁 / Limitless 主站无对阵页 / TopDeck 无卡表，在线赛为唯一可行路径）；收编范围 = 非官方系列赛名的平台在线公开赛，**人数门 ≥64**（高于官方档 32，补草根噪声）、**窗口限 pre-Mega 段 2025-04-11~2025-08-31**（ Mega 时代卡未映射致 archetype 失真，后段再议）、名称排除休闲场（casual 等拒收正则配置化）；tier 词表新档 **online_open coef=0.5**（草根在线赛权重压低于 league_cup=1.0，拍板值）；分类规则配置化为 `config/api_tournament_rules.yml` 单一事实源（照 v1.18 site 通道先例，采集端与入库端共用）；matchup 矩阵不按 mapping_status 过滤口径不变，三指标统计照常按 full+权重消费（coef=0.5 进入 WUR/WR/WWS 权重体系）。依据实证：抽样 decklist 覆盖 100%、pairings 全量、名字连接 ~91%（reports/task056-pairings-survey-20261002.md）<br>v1.36：task 058（2026-10-17 拍板）——**FR-9.8 ingest 窗口守卫语义修订：缺 list/索引条目（元数据不可得）的 standings raw 拒收入库**，取代 v1.17 起对缺条目情形的「最小入库不猜」放行。根因：Limitless list 索引页经 24h TTL 刷新收窄后旧赛事 ID 永久消失，缺条目时 name/players/date 全不可得（day=None → 窗口守卫不拦截、分类规则无法执行），入库即绕过两道质量门——task 032 已拍板清除的 3 场窗口外 SEASAC 杯冒烟残留因此在回补后被全量 ingest 吃回（库中 name=''、date/env/tier/participant_count 全 NULL）；修复后 limitless API 通道计 `skipped_no_list_entry`、limitless_site 通道对称计 `skipped_no_index_entry`（缺索引条目时 date 恒不可得，同型漏洞一并修复），均 warning 留痕、不写库不删既有行。同型排查结论：jp 通道 article_date 自含于内容不可变的 article raw、mik 通道缺 list 条目时日期取自 detail raw（均 append-only 不随索引收窄消失），无同型漏洞，守卫语义不变<br>v1.37：task 059 查询 CLI 与验收可信度——FR-4 实装 search/get 的过滤、JSON 输出与退出码契约；§10 A1 补必需双快照与系列对账、A3 owner 改开放词表驱动、A4/A8 缺必需快照 FAIL、A7 改十四件套并隔离导出异常，消除空库/缺前置假绿（user_version=13 无迁移）<br>v1.38：task 060 迁移/导出原子性与 schema 2.0.0——迁移脚本与 user_version 同事务、失败回滚；dist 临时目录完整构建后替换、失败保留旧件；补记 effect_tags list→dict 的 schema major，旧 list 输入维持兼容；parquet 关闭时发布件不含陈旧文件（user_version=13 无迁移）<br>v1.39：task 062 赛事身份统一——`deck_appearances` 以稳定 `appearance_id` 标识真实出战并保留源侧 `appearance_key`，解除同 deck/tournament/rank 多出战冲突；EN 规范内容身份与旧 ID 别名契约、`legacy_ids`、schema 3.0.0 / user_version 14、共享卡组最早非 NULL 出战环境裁决写入 FR-6/FR-9/§7.5；migration 014 先落结构骨架，raw 驱动数据迁移与消费层接入后续实施<br>v1.40：task 067 数据版本治理——manifest 增 `data_version`（内容指纹变化才递增的单调整数）+ `data_changes` 计数差集（FR-6.1，纯增量字段不升 schema major）；指纹面 = 契约 JSONL 八件 checksum + legality data，parquet/db 等派生品不入指纹；下游凭单调性主动检测参考面刷新<br>v1.41：task 069 对齐窗 pairings 常规轮询——FR-9.1a 增补 **GHIJ 收割窗**（2026-09-16 起 = CN J 标生效日，右端滚动 = 轮询当日）：baseline EN 对齐窗种子段止 2026-04-09 不覆盖 J 时代，`monitor tourneys` limitless 通道追加一轮断点续传收割（force=False，已抓零请求），新发布的官方档赛事（SEASAC 等）standings+pairings 自动收编——task 068 实证 API pairings 按场次发布且会衰减（2025 年场次一个月后 404），不轮询则供给丢失不可回补；分类规则不动（online_open 2026 段维持 v1.35「后段再议」未放宽）。FR-9.8 ingest 窗口守卫扩为**多窗**（`windows` 显式列表，命中任一窗即入库；monitor 传 [baseline 对齐窗, GHIJ 收割窗]）。HTTP 404 改确定性缺失语义（`HttpNotFoundError`，不重试、不计熔断）——单场 pairings 未发布不再熔断整轮；403/验证码硬熔断不变 |<br>v1.42：task 070 GHIJ 窗非官方档 pairings 收编（2026-11-07 拍板）——**online_open catch-all date_range 扩至 2026-11-08**（pre-Mega 段 + GHIJ 校准窗），档内新增窗内线下非官方档赛事（周赛等，≥64 人非休闲场照收）；供给实证 = 真实 API（play.limitlesstcg.com）窗内离线 ≥64 人赛事抽样 8/8 全有 pairings（220–556 行/场）、2025 年场次 >1 年仍全量（v1.41「会衰减」记录系探测主机错误，已更正）；v1.35「后段再议」就此议定（仅限该窗）；Mega 中段（2025-09~2026-09）名义入区间但无采集窗/raw 供给不构成事实开口；tier 沿用 online_open（coef 0.5），matchup 参考面与三指标消费的口径边界由下游既有约定自控 |<br>v1.43：task 076 英文桥挂账探测（2026-11-08）——FR-5.1 增补：`config/bridge_pending.yml` 配置化挂账系列（初始 CSV10.5C/CSV10.6C，mik 英文桥滞后发布、不改 cardsNum 致 L0 增量探测天然不可见），L0 非 dry-run 每轮强刷详情比对上游 nameEn 覆盖 vs 库内 name_en，发布 → `bridge` 事件 + 通知留痕；清偿 runbook 手动（scrape → ingest → validate → activate → remap），探测不自动改数据；dry-run 维持零额外请求承诺 |<br>v1.44：task 080 manifest 记录级修订日志（2026-11-15）——FR-6.1 增补：导出边界在文件指纹之外对契约 JSONL 八件做**记录级内容 diff**（每文件主键 → 行内容哈希），manifest 增 `data_revisions`（变更文件 → {added, removed, changed, changed_ids, truncated}）。动机 = `data_changes` 行数差集对**就地内容修订**（卡文本订正、archetype 漂移，行数不变）不可见，下游校准包无法判断存量是否需要重算；changed_ids 截断上限 500，超出带 truncated 标记。纯增量字段不升 schema major；指纹未变（无内容变更）时与 data_changes 同为 {} <br>v1.45：task 082 统计池排除非标准赛制赛事（2026-12-20 拍板）——FR-9.4 增补**赛事赛制口径**：eligible 只含 `format='standard'`（正向过滤，未知赛制不进池不猜）；根因 = mik 城市赛存在 regulation=Expanded 开放赛制场次（全库 10 场，第三赛季起），上游保真入库无错、六个 canonical SQL eligible 无 format 过滤致其卡组（可含退标卡）混入标准环境统计；`v_tournament_weights` 加 format 列（migration 015，jsonldb 同步），engine.py 内联 eligible 片段同口径；dist 契约不动、不升 schema major |
| 项目代号 | ptcg-cn-db |
| 上游目标 | 为"AI模拟对战 + 卡组强度/胜率测试"本地工具提供卡牌数据与规则基建 |

---

## 1. 背景与目标

### 1.1 背景

用户正在构建一个本地工具：通过 AI 模拟宝可梦集换式卡牌游戏（PTCG）**简体中文版**实体卡牌的对战，测试不同卡组的能力与相互胜率。该工具的第一块基石是一个**覆盖当前简中标准赛制全部合法卡牌的知识库/数据库**，以及配套的**卡牌与规则稳定更新机制**。

### 1.2 目标

1. 建成一个本地 SQLite 数据库，完整收录简中当前标准赛制（赛制标记 G/H/I + 官方白名单）的全部卡牌，字段设计完整适配当前复杂机制（ex、太晶、ACE SPEC、训练家宝可梦、规则框等），并前瞻兼容已官宣的临近机制（超级进化ex、GX 复刻）。
2. 建立"原始数据 → 标准化 → 入库 → 导出"的可重复数据管线，支持新卡增量入库。
3. 建立赛制/规则/勘误的**分级自动化更新机制**与**版本化可回滚**能力。
4. 为下游（规则引擎、AI对战模拟、胜率统计）提供稳定的数据契约：**七件套导出 + 双后端 Python SDK**（见 FR-7 / FR-8），使本项目可作为多个项目的通用数据基建。

### 1.3 非目标（本期不做）

- 对战规则引擎本身（Phase 3+）。
- 卡牌效果的结构化 DSL 解析（仅保留原文 + 粗粒度标签，见 6.4；TCG ONE 的工业级实践[^19^]证明 DSL 应与静态数据分离、由下游规则引擎自建）。
- 卡图：不采集、不存储、不分发（本项目数据形态为纯文本/结构化数据）。
- GUI / Web 前端：交互形态为 **CLI，后续可演进为 TUI**（数据库层与 UI 层解耦，见第 3 章）。
- 对战模拟结果统计（Phase 4；且模拟结果**不写入本库**，见第 4 章）。

---

## 2. 调研结论（2026-08-01）

本章是 PRD 的事实基础，全部来自公开来源核查（含 2026-08-01 对官方赛制页的逐项复核）。

### 2.1 当前赛制范围（官方赛制页，更新于 2026-09-16；v1.34 续）

- **标准赛制**可用卡牌 = 卡面左下角**赛制标记为 G、H、I、J** 的卡牌（2026-09-16 版起新增 J，不退标）+ **8 种基本能量卡** + 官网列举的**白名单卡牌**[^1^]。
- **基本能量并非全局恒合法**：标准赛制为 8 种（草/火/水/雷/超/斗/恶/钢）；**开放赛制为 9 种（含妖）**——简中日月时代发行过基本妖能量（SM-P 190），官方公告明确开放赛制可用 9 种属性的基本能量[^13^]。**能量种类合法性必须随快照维护，不做全局特判**（见 FR-3.2）。
- 白名单分两部分（完整清单见附录 A）：
  - **特典卡 18 种**（30 周年 PROMO，编号 PROMO_001~024/30th-P 中的 18 个号）——**2026-09-16 版起移出白名单**（30th-P 已带 J 标直接合法）；
  - **过去系列卡牌**：标准赛制 26 种，**开放赛制 32 种**（多出捕虫少年、离洞绳、谜之化石、模仿少女、能量签、千金小姐 共 6 种；2026-08-01 按赛制页正文逐名核定，修正 v1.3"34 种/8 种"的估计）[^1^]——白名单必须**按赛制独立**维护。官方明确"卡牌上的描述**按最新卡牌的描述为准**"[^1^]。
- **开放赛制商品编号条款（2026-09-16 版新增，v1.34）**：开放赛制可用范围 = 太阳&月亮/剑&盾/朱&紫全系列 + **商品编号为 30thC 且带赛制标记的卡 / 商品编号为 30thDC 的卡 / PROMO 编号 XXX/30th-P 的卡** + 各种基本能量卡。建模拍板 = open 快照 `allowed_marks` 追加 J（实测 J 标全量恰为 30thC/30thDC/30thP/MP 四系列 202 张；已知偏差 = MP-001 皮卡丘严格按条款不在 open 范围，2026-09-19 用户拍板接受）。
- 官方特别规定：卡牌名称为"博士的研究"/"老大的指令"的卡，**即使人物名称或插画不同，均视作同名卡**[^1^] —— 直接影响同名归组逻辑（见 6.2）。
- **赛制标记"视作"覆盖规则**：官方可对**特定印刷**指定"赛制标记视作 X"——先例：起始卡组交相辉映GX 收录的"天空之柱"（CSM2D 339/342）赛制标记**视作 B**[^13^]。这是 card_id 级覆盖（同名其他印刷不受影响），与白名单"按名称归组"语义不同，需单独建模（`mark_overrides`，见 7.3）。开放赛制页附有"**特别的卡牌**"外链（`/tcg-rules-regulation-extra/`）——**2026-08-01 实测（task 014）：该页是 GX/棱镜之星/究极异兽/TAG TEAM/V-UNION 等特殊机制的图文说明页，并非"视作覆盖"清单**；无结构化字段可解析，L1 对其只做正文 hash 监控，变更时生成 needs_manual 提案由人工核对（v1.3"大概率即此类清单"的推测作废）。
- 简中**开放赛制**（允许太阳&月亮/剑&盾/朱&紫全系列 + 扩展白名单 + 9 种基本能量），并配有**禁卡表**（当前禁：玛夏多〔特性：破罐破摔〕、阿塞萝拉、全满药；规则为"即便卡面或罕贵度不同，只要卡牌、特性、招式名称相同即不可用"）[^1^]。2023 年 5 月简中首次公布过 12 种禁牌[^2^]。
- **卡池机制覆盖核查（2026-08-01）**：当前标准合法卡池含 宝可梦ex、**太晶/星晶**（太晶盛聚 CSV9.5C，2026-06）、**古代/未来**（利刃猛醒，2026-01）、ACE SPEC、**5 组训练家宝可梦**（火箭队的/莉莉艾的/竹兰的/玛俐的/N的，共逐荣光 CSV10C，2026-07）[^16^]；GX / TAG TEAM GX / V / VMAX / VSTAR / 光辉 / **V-UNION**（四方联结礼盒：超梦/甲贺忍蛙/苍响）**仅开放赛制可用**；**超级进化ex 尚未在简中发售**（繁中/国际已进入超级进化系列，简中落后约 2~3 个阶段）——schema 保留前瞻字段，验收标准相应调整（见 A3）。**M1 全量实测补注（task 005）**：mik 源 12,473 条目扫描未发现太晶卡样本，`is_tera` 派生判定（卡名/mechanic/label 含"太晶"）预置未触发——太晶卡在 mik 源的数据形态（或是否已收录）待 A2 与官方小程序核对，`is_tera` 字段与判定逻辑保留不动。**v1.11 翻案（task 020 A2 实测）**：太晶卡确实存在，`is_tera` 走 ptcd EN 卡 subtypes 印刷级识别（见 §7.2 is_tera）；**v1.33 再翻案（task 054）**：mik 太晶信号 `pokemonAttr.ancientTrait=="Tera"` 实证存在（raw 158 张 ⊂ ptcd 166 张），is_tera 改 ingest 主信号 ∪ mapping 层并集。
- **结论**：数据库必须支持多赛制（standard/open）、按赛制独立的白名单、禁卡表、**赛制标记"视作"覆盖**、**基本能量种类**五类合法性数据，且全部按快照版本化。

### 2.2 赛制变更节奏（历史事实）

| 日期 | 事件 |
|---|---|
| 2023-05-19 | 进入剑&盾系列，首次公布 12 种禁牌[^2^] |
| 2024-05-19 | 曾增设第三赛制"太阳&月亮限定赛制"（后取消）[^14^]——`format` 取值必须保持开放，S5 历史回放可能遇到第三个赛制 |
| 2026-01-16 | 标准赛制 E 标退出，可用范围 F/G/H[^3^] |
| 2026-07-16 | 标准赛制 F 标退出，可用范围 G/H/I[^1^] |
| **2026-09-16（预告）** | **"30周年庆典"全球同步发售**（简中首次全球同步；日版/繁中归属超级进化系列；新罕贵度 FUR；30 张历史卡特别式样复刻含 GX 时代卡）[^15^]——下一个确定性变更事件，可能首次将超级进化/GX 复刻机制带入简中当前环境 |

约**每半年退一个标记**；补充包发售节奏约 **2~3 个月一包**[^4^]。官方通常提前 2~3 个月预告新品[^5^]。变更检测按"天"级轮询足够。

### 2.3 数据源评估

| 数据源 | 内容 | 可得性 | 定位 |
|---|---|---|---|
| **官方小程序"宝可梦卡牌会员"** | 简中全部卡牌的官方数据（卡名、卡号、赛制标记、特性/招式/能量/弱点/抵抗力、进化关系、卡图），另有卡组构筑与赛事卡组功能[^6^] | 无公开 API、官网无网页版卡查；接口有 JWT 登录态 + 请求/响应 AES 加密 + 签名四层防护（M0 实测，还原需反编译 wxapkg） | **不可得（D1 已否决抓包路线）**；Phase 2 候选交叉源（A2 卡面核对） |
| **Cryst's Cards Database（tcg.mik.moe）** | 覆盖简中全部卡牌 + 2023 年广州大师赛以来全部官方积分赛事数据/卡组/Meta；官方自述卡牌与赛事数据均来自官方小程序[^7^] | 公开 JSON API（`/api/v3/card/*`，无鉴权明文，接口文档 `docs/data-sources.md`） | **主数据源（D1 = 路线 B，M0 定）** |
| **官方赛制页 pokemon.cn/tcg-rules-regulation** | 标准/开放赛制范围、白名单、禁卡表、"特别的卡牌"外链 | 公开网页[^1^] | **合法性数据权威源**（L1 监控对象） |
| **官网公告（pokemon.cn/category/tcg）** | 赛制调整说明、规则调整、卡牌补充说明（勘误）、新品预告 | 公开网页[^3^] | **变更信号源**（L1/L2 监控对象） |
| **日文官方卡查 pokemon-card.com/card-search** | 日文全部卡牌的官方网页卡查（卡名/编号/赛制标记） | 公开网页 | **JP 映射抽样权威核对源**（v1.5 新增；低频抽样核对，不爬全量） |
| **繁中训练家网站 asia.pokemon-card.com** | 繁中全部卡牌公开网页卡查；繁中标准赛制已含 H/I/J 标[^8^] | 公开网页 | 赛制参考；**v1.5 起取消繁中映射方向**（不做采集，`name_zh_tw` 预留不填充） |
| **pokemon-tcg-data / TCGdex** | 英文全部卡牌开源 JSON / 免费 API；TCGdex 14 语言、MIT 协议，英/日卡级数据覆盖高但 **EN/JA 卡 id 不共构**（2026-08-01 task 023 实测，交集仅个位数，v1.5「同 ID 共构」假设作废）；pokemon-tcg-data 卡数据含 `nationalPokedexNumbers`（dexId，JP 映射锚点）；**已收录全部简中系列壳（set_id 与本库一致）但卡级数据 0%**（2026-08-01 实测）[^10^][^11^] | GitHub / api.tcgdex.net | **EN 映射源 + JP 映射 dexId 锚点**（见 2.4）+ **系列级跨源对账源**（FR-1.2）+ **卡级跨源对账第二源**（task 046：ptcd EN 卡级五字段对账，CLI `reconcile-en`）；zh-cn 卡级实装后可降级为消费方（风险登记册） |
| **PokéAPI（pokeapi/pokeapi CSV）** | 全物种多语言名表（`pokemon_species_names.csv`，含日文） | GitHub 静态 CSV | **JP 映射物种名源**（v1.6 新增；dexId → 日文物种名） |
| **Limitless TCG** | 英文赛事卡组最大聚合库：play 平台线上赛全量（官方 API）+ 主站人工收录官方大赛上位卡组（HTML，PTCGO set code + number 标识） | 官方开放 API（匿名 50 req/5min）+ 公开网页 | **EN 赛事卡组源**（v1.8 新增；set+number → name_en 桥映射简中） |
| **players.pokemon-card.com** | 日本官方赛事系统：City League/CL/PJCS 全量名次 + 官方卡组码（event_search / event_result_detail_search JSON 端点）；卡组内容需前端渲染解码 | 官方站内部 JSON（低频只读） | **JP 赛事壳源**（v1.8 新增；名次+卡组码入库，卡表渲染后置，WAF 严格） |
| **神奇宝贝百科（wiki.52poke.com）** | 按赛制标记分类的卡牌索引等[^12^] | 公开 wiki | 兜底交叉校验 |

**关键事实**：简中卡牌是**独立产品池**（从太阳&月亮既有卡池精选起步、后续套装结构与国际版不同、朱&紫为独占 CSV 编号），任何国际版数据库都不含简中卡[^9^]，无法直接套用，只能自建。

### 2.4 跨语言映射路径（为 AI 模拟与效果解析服务）

国际版（英文/日文）卡牌数据结构化程度高，且有公开的上位卡组/赛事数据可借鉴。映射链路（v1.6 实测修订）：

```
简中卡 ──(mik raw 英文桥 setCodeEn/cardIndexEn/nameEn，主源自带)──▶ EN 卡（TCGdex ID 解析 + 交叉校验）
      ──(EN 卡 dexId〔pokemon-tcg-data 卡数据〕→ PokéAPI 物种名表日文名 + 形态/机制词表)──▶ JP 名
```

- **EN 映射主路径 = 提取 mik raw 已有英文桥字段**（task 001 意外收获），不做模糊匹配；TCGdex / pokemon-tcg-data 静态数据作交叉校验与兜底。
- **EN 桥 → TCGdex ID 解析**（task 023 实测三类形态，均数据驱动处理）：①ptcd set id 与 TCGdex set id 自 SV 代分叉（sv2 vs sv02）——set 映射用**名字连接**（ptcd ptcgoCode→name × TCGdex en-sets name→id）+ 词表覆盖兜底（促销/能量 mik 自造码）；②编号形态差异（零填充 / SM25·SWSH017 字母前缀 / GG·TG·SV 子集套编号）；③命名惯例差异（TCGdex 人物括注尾缀、棱镜星 Prism Star vs ◇、变音符）仅作校验豁免。实测解析率 **99.88%**（12,322/12,337），未解析全量归类入报告。
- **JP 映射 = 名字级映射（v1.6 修订）**：v1.5 设想的「TCGdex 同 ID 多语言共构」**实测证伪**（EN/JA 卡 id 不共构，交集仅个位数；列表端点无 dexId）。修订为：宝可梦走 **dexId → 日文物种名**（同一卡日文名跨印刷不变，无需定位 JA 印刷）+ 形态/归属/机制前后缀开放词表；基本能量封闭集词表定名；**训练家/特殊能量 M6 里程碑不填充**（当时无可靠批量源，入 question 清单）——**v1.20 起清偿（task 036）**：TCGdex JA 名表重抓 + 挂接词表（经 name_en/印刷对齐或人工词表种子）+ ACE SPEC 后缀剥离规则 + 缺口补充词表，作为 JP 卡级路线前置；官方 pokemon-card.com 卡查做 ≥30 张分层低频抽样权威核对（限速 ≥2s/请求、只读）。
- **v1.5 取消繁中方向**：不做 asia.pokemon-card.com 采集；`name_zh_tw` 字段保留预留不填充（字段只加不删）。
- 置信度分档：`bridge`（mik 英文桥直取）/ `tcgdex-linked`（EN 桥解析出 TCGdex ID）/ `species-linked`（dexId 链出日文物种名）/ `manual`（人工核对）；冲突与多候选不猜测，记 question 清单。
- 简中套装结构与国际版不一致（精选/独占 CSV 编号）——映射**按卡级桥字段逐卡对齐**，天然不受套装结构差异影响。
- 映射**只在 Phase 2 建设**，Phase 1 仅预留字段（`name_en/name_ja/name_zh_tw` + `external_ids` 表）。

### 2.5 规则文档现状

简中未检索到独立公开的"规则书 PDF"下载；规则相关内容分布在：官网赛制页、官网公告（赛制/规则调整说明、卡牌补充说明）、小程序内。规则文档版本化按"公告条目 + 赛制页快照"管理（见 9.3），**规则书 PDF 是否存在于小程序内为开放问题**（见第 14 章）。

### 2.6 开源生态对标（2026-08-01 调研）

简中卡库在开源世界**完全空白**（现有项目只覆盖英/日/繁中），自建判断成立。以下开源项目的成熟设计已被本 PRD 采纳：

| 借鉴对象 | 采纳的设计点 |
|---|---|
| pokemon-tcg-data / TCGdex[^10^][^11^] | `card_id = setId-number` 事实标准（与本库一致，保证与下游工具互通）；`regulation_mark` 为源字段、合法性为派生 |
| TCGdex（REST + SDK）[^18^] | 静态数据与查询接口同数据双消费方式 → 本库 `open_db`/`open_jsonl` 双后端 SDK（FR-8）；类型化 Query 构建优于字符串查询语法 |
| type-null/PTCG-database[^9^] | 爬虫**三清单日志**（成功/可疑/缺失，FR-1.4）；伤害建模 `amount+suffix` 分离（即本库 `damage_base/damage_modifier`）；官网脏数据预期（FR-2.3 双源校验） |
| TCG ONE（tcgone）[^19^] | 效果 DSL 与静态数据分离的工业级先例 → 佐证 6.4"本期不做 DSL"的边界决策 |
| ryuu-play[^20^] | "赛制 = 卡池集合 + 规则覆写"的声明式建模 → `legality.json` 快照结构 |
| MTGJSON / Scryfall[^17^] | 多形态导出、**双轨版本化**（日历版本管数据 + SemVer 管结构）、checksums 完整性校验、四段式 CHANGELOG（Added/Changed/Deprecated/Removed）→ FR-6/FR-7 |

**本项目的差异化定位**（比现有开源项目做得更好的点）：①简中**独立赛制**（standard/open）的快照化与历史回放——国际版数据集均不支持，且简中赛制与国际版不同步；②合法性/同名计数/卡组校验为 SDK **一等公民函数**（pokemontcg.io/TCGdex 的 SDK 只做数据查询，不做规则语义）；③白名单旧卡的 `effective_text` 版本化解析（勘误 > 最新印刷 > 原文）。

---

## 3. 用户与使用场景

唯一用户 = 工具作者本人（本地单人工具）；下游消费者 = 同一作者的多个项目（规则引擎、AI 对战模拟、胜率统计）。核心场景：

- **S1 查卡**：按卡名/系列/赛制标记/卡牌种类/特性/招式能量成本等条件检索合法卡池。
- **S2 组卡合法性校验**：给定 60 张卡表，校验张数、同名限制（含博士的研究等特殊同名规则）、ACE SPEC 限 1、赛制合法性（按指定日期的环境快照）。
- **S3 模拟器供数**：下游规则引擎/AI 以 SDK（SQLite 或 JSONL 后端）读取全量卡牌数据与合法性判定。
- **S4 环境演进跟踪**：新包发售/赛制调整时，10~30 分钟内完成数据更新并生成版本。
- **S5 历史环境回放**：按历史快照日期查询当时合法卡池（用于复现历史环境的对战模拟；历史可能包含已取消的第三赛制）。

**交互形态**：CLI 优先（FR-4），后续可在不动数据库层的前提下演进为 TUI（如 Textual）；全部查询能力经 CLI/SDK 暴露，不绑定具体界面。

---

## 4. 范围与分期

| 阶段 | 内容 | 交付物 |
|---|---|---|
| **Phase 1a** | schema 建库 + raw 层 + 全卡首批入库（G/H/I + 白名单 + 基本能量 + 开放赛制全系列） | `ptcg-cn.db`、raw 缓存、校验报告 |
| **Phase 1b** | 环境快照（含禁卡表/视作覆盖/能量种类）+ 版本化/回滚 + **导出七件套** + **SDK 基础**（双后端读取） | legality 快照、CHANGELOG、dist 七件套、`ptcgdb.sdk` |
| **Phase 1c** | 更新机制 L0（新卡增量管线）/L1（赛制页+公告+"特别的卡牌"外链监控与变更提案） | 监控脚本、提案生成器 |
| Phase 2 | 跨语言映射（简中→英文→日文，填充 external_ids / name_en / name_ja；v1.5 起不做繁中）、卡组校验器 SDK（`validate_deck`，真实卡组源 = mik.moe 赛事数据库） | 映射表、DeckReport |
| Phase 3 | 效果粗粒度标签层；配合规则引擎 | effects_tags |
| Phase 4 | 对战模拟与胜率统计。**模拟结果落独立 SQLite/Parquet，经 card_id 关联；卡牌主库永不被写**；可选增出 `cards.parquet` 供 DuckDB 分析 | 独立 sim 库 |

本 PRD 的验收范围 = **Phase 1a/1b/1c**。

---

## 5. 名词约定

- **赛制标记（regulation mark）**：卡面左下角字母（G/H/I…），合法性第一手依据[^1^]。
- **视作规则（mark override）**：官方对特定印刷指定"赛制标记视作 X"的 card_id 级规则（如"天空之柱"CSM2D-339/342 视作 B）[^13^]。
- **商品编号**：卡面印刷的收录商品代码（如 CSV1C、30th-P）[^1^]。
- **编号外卡**：卡号超出系列分母的 SR/HR/UR/FUR 等卡（如 128/127 中的 128）。
- **完整卡名（name_full）**：含前后缀的卡名（"火箭队的喵喵ex""大师球〔ACE SPEC〕"）。
- **种名（species）**：宝可梦本名（"喵喵"），仅用于检索。
- **规则框（Rule Box）**：ex/超级进化ex/光辉/V 类/GX/V-UNION 等卡面规则文本框；拥有规则框的宝可梦是效果文本中的检索目标。
- **V-UNION**：四张部件卡（左上/右上/左下/右下）组合为一只宝可梦的特殊卡（超梦/甲贺忍蛙/苍响，仅开放赛制）。
- **快照（snapshot）**：某一生效日起的赛制合法性集合（标记 + 能量种类 + 白名单 + 禁卡表 + 视作覆盖）。
- **schema_version**：导出契约的结构版本（SemVer），与数据日历版本（vYYYYMMDD.N）双轨并行（见 FR-6/FR-7）。
- **draft/active**：数据入库两阶段状态。

---

## 6. 功能需求

### FR-1 数据采集（Phase 1a）

- FR-1.1 支持从**主数据源**（tcg.mik.moe `/api/v3/card/*`，D1 = 路线 B）抓取指定系列/全部卡牌，原始响应以 append-only 方式落盘 `raw/`，含 `fetched_at / source / content_hash`。
- FR-1.2 **降级与交叉源**：官方小程序接口数据最全但有 JWT+AES+签名四层防护（M0 实测不可得，D1 已否决抓包路线）；卡级字段**无可用第二 CN 结构化源**（v1.5 调研确认：TCGdex zh-cn 仅系列壳、卡级 0%，52poke 维基非结构化），卡级校验以 DB vs raw 同源自验（FR-2.3）+ A2/A3 人工卡面比对替代；task 046 起 **ptcd EN 卡级 JSON 为对账第二源**（非 CN 数据源，仅经 EN 桥做字段级对账，不回写）；**系列级跨源对账**（TCGdex zh-cn 系列壳：系列名 + 卡数）自 Phase 2 起落地。
- FR-1.3 限速（默认 ≥1s/请求）、失败重试（指数退避、最多 3 次）、断点续传（按 card 级任务粒度）。
- FR-1.4 **三清单日志**（借鉴 type-null/PTCG-database[^9^]）：每次抓取产出 `scraped`（成功）/ `question`（可疑：字段缺失、解析异常）/ `missing`（应有但未抓到）三份清单并记入 `scrape_runs`；`question` 清单必须人工归零后方可置 active。

### FR-2 标准化与校验（Phase 1a）

- FR-2.1 原始 JSON → Pydantic 模型 → 字段归一（能量符号、罕贵度、赛制标记、卡号格式）。
- FR-2.2 入库两阶段：先入 `status=draft`，通过全部校验后置 `active`。
- FR-2.3 校验规则（任一失败即阻断并出报告）：
  - 必填字段非空（卡名、卡号、赛制标记、卡牌种类、text_raw）。**豁免**：基本能量的 regulation_mark 可空（卡面本就无标记）；源数据本身缺失时（先例：SSP-195 洗翠的沉重球 mik description 为空——单卡源数据缺口，非管线丢失；v1.33 扩展至 regulation_mark：30thC-136~157 历代复刻 22 张 raw regulationMark 空串=赛制标记时代之前本真无标记）DB 忠实反映源数据、记 note 不判失败，报告中如实列明卡号；
  - 枚举值合法（属性、卡牌种类、罕贵度在词表内）；
  - 能量成本符号合法且保序；
  - 按系列对账（**条目自身 setCode 归属 + `(setCode, cardIndex)` 全局去重**口径）：mik 会把产品附赠能量卡在多个系列的 cards 列表重复列出，但条目 setCode 指向其原生系列（如 CS1DC/CS3DC 列表中的 8 张基本能量 setCode='CSAC'）——按目录 cardsNum 直接对账会产生假缺口（M1 实测 15 个），必须按去重口径：期望数 = 去重后条目数，入库数 == 期望数（M1 实测 12,420 == 12,420，129 系列 100% 通过）；
  - 特殊组合完整性（V-UNION 4 部件齐全、方位互斥；同名多组按 card_id 每 4 件切组——M1 实测 CSEC 莫鲁贝可V-UNION 两组 8 件）；
  - 抽样比对（每系列 ≥5% 抽样，卡名+HP+招式名一致率 100%）：多源时为与降级源跨源比对；**本期（D1=路线 B 单源）为 DB vs raw 同源自验**，报告中如实注明；**系列级跨源对账**（TCGdex zh-cn 系列壳）自 Phase 2 起补齐；**卡级跨源对账**已由 task 046 经 ptcd EN 卡级 JSON 实装（五字段白名单 + 豁免五档 + 差异四分类，CLI `reconcile-en`），TCGdex zh-cn 卡级 0% 现状不变（仍为潜在第三源）。
  - text_raw 逐字保真（v1.28，task 044）：全库 DB `text_raw` vs raw `description` **逐字比对**（非抽样）——ingest 变换链固化为零变换（`text_raw = description or ""`），任何不一致即管线/源缺陷；text_raw 与 description 双空按规则 1 同源数据缺失豁免记 note；raw_dir 缺失时跳过。
  - **校验面口径（v1.34，2026-09-19）**：`status=deprecated` 的卡不参与任何校验规则（含系列对账计数）——deprecated 首次实有数据 = mik 下架 8 条字段全等双重列示（7 条 `-1` 后缀同号宝可梦 + CSVH5C-NaN1 能量，逐字段 diff 仅 cardIndex 差异，用户拍板置 deprecated：行保留可溯源、不删）。
- FR-2.4 派生计算：name_group 归组、evolution_chain_id、has_rule_box、is_tera、is_basic_energy、mentions / union_part_of 关系抽取（见 6.3）。

### FR-3 合法性引擎（Phase 1b）

- FR-3.1 支持按**日期 + 赛制（standard/open，开放字符串兼容历史第三赛制）**查询合法卡池：`legal_at(date, format) -> card_id 集合`。返回语义：赛制标记合法的卡返回其 card_id；白名单卡按 `name_group` 匹配，返回该名下**全部入库印刷行**的 card_id（消费方如需唯一代表文本，用 `effective_text()` 解析到最新印刷）。
- FR-3.2 合法性判定顺序（任一命中即定）：
  1. **禁卡表**（按名称+特性/招式名匹配）→ 不合法；
  2. **白名单**（按 `name_group` 匹配，按赛制各自独立清单）→ 合法；
  3. **赛制标记"视作"覆盖**（`mark_overrides`，按 card_id 精确匹配，如天空之柱 CSM2D-339 视作 B）→ 以覆盖后的标记继续第 4 步判定；
  4. **赛制标记 ∈ 快照 `allowed_marks`** → 合法；
  5. **基本能量**：`is_basic_energy=TRUE` 且能量种类 ∈ 快照 `allowed_basic_energy_types`（当前 standard 8 种；open 9 种含妖[^13^]）→ 合法。
  基本能量不走赛制标记路径，种类合法性完全由快照维护，**不做全局特判**（妖能量为标准赛制反例）。
- FR-3.3 白名单旧卡使用时，文本按"最新描述"解析：提供 `effective_text(card_id, date)`，返回最新印刷文本 ∪ 生效勘误。`latest_text_overrides` 仅随**当前快照**维护（维护时机见 FR-5.1 后处理步骤）；**历史快照的 override 一经生成即冻结**，保证 S5 历史回放不漂移。
- FR-3.4 同名计数规则引擎（v1.7 形式化）：输入卡表（card_id 列表，可重复），逐条判定输出结构化违规（供 CLI 与 SDK 双后端复用的纯函数核）：
  1. **deck_size**：卡表总数 ≠ 60 → `deck_size` 违规（detail 记实际数）；
  2. **name_limit 双层判定**：① 单 card_id 数量 ≤ 其 `deck_limit`；② 同 name_group 总数 ≤ **组上限**——组上限 = 4（组内含 V-UNION 部件时）否则 max(成员 deck_limit)。普通卡 4/4；◇ 卡（deck_limit=1）同名 ≤1（不同名 ◇ 可共存，无全局限制）；V-UNION 部件各 ≤1 且组总 ≤4。**基本能量（`is_basic_energy`）不受同名上限约束**（官方规则：基本能量不列入 4 张限制）；
  3. **ace_spec_limit**：全卡组 `is_ace_spec` 卡总数 ≤ 1（跨卡名全局约束）；
  4. **radiant_limit**：全卡组 `rule_box_type=radiant`（光辉）卡总数 ≤ 1（跨卡名全局约束）；
  5. 跨插画同名（"博士的研究"/"老大的指令"）经 name_group 归组后按 ② 计数——归组规则按简中官方赛制页注释维护[^1^]。注：繁中赛制页另有"寶可裝置3.0 與 寶可齒輪3.0 視同名"规则[^8^]，系繁中朱&紫起译名变更所致；**简中不存在该译名对，此规则不适用**，不进入简中归组规则表。

### FR-4 查询 CLI（Phase 1a 起）

```
ptcgdb search --name 喵喵 --mark G,H,I,J --limit 100 --offset 0
ptcgdb get CSV1C-009
ptcgdb legal --date 2026-08-01 --format standard
ptcgdb export --out dist/            # 导出十四件套（见 FR-7）
ptcgdb stats                         # 各系列/标记卡数对账
```

- FR-4.1 `search` 复用 SDK `search_cards`，支持 `--name`、逗号分隔 `--mark/--set`、`--card-type`、三态 `--has-rule-box/--no-has-rule-box` 与 `--is-tera/--no-is-tera`、`--limit`（默认 100）和 `--offset`（默认 0）；输出 `{"meta":{"limit":N,"offset":M,"returned":R},"data":[Card...]}`，R 仅本页条数，不伪装总数。空结果 `data=[]` 且退出 0。
- FR-4.2 `get CARD_ID` 复用 SDK `get_card`，命中输出单个 Card JSON 并退出 0；未命中 stderr 输出卡号并退出 1。两命令成功退出 0，数据库不存在/无法打开退出 2，参数错误由 Typer 退出 2；缺库不得隐式创建空文件。CLI 不额外过滤 status，查询语义与 SDK 一致。

### FR-5 更新机制（Phase 1c）

- FR-5.1 **L0 新卡**：每日总量探测（系列应有卡数 vs 当前数），有增量触发抓取 → draft → 校验 → active。合入后执行两个后处理：①刷新当前快照的 `latest_text_overrides`（白名单旧卡 → 最新印刷 card_id）；②增量重建 name_group / mentions 等派生关系。cron 漏跑（如机器未开机）不做逐日补偿，下次运行时幂等补齐即可。**英文桥挂账探测（v1.43，task 076）**：mik 新主系列的英文桥（`nameEn`）常滞后于发售日发布且发布不改 cardsNum——增量探测天然看不见，misses 挂账（英勇手镯等）只能等人工。L0 每轮（非 dry-run，dry-run 维持零额外请求承诺）对 `config/bridge_pending.yml` 配置化的挂账系列强刷 product-detail（每系列 1 请求，详情照常 force 落盘 raw），比对上游 `nameEn` 覆盖数 vs 库内 `cards.name_en` 非空数，上游 > 库内 = 桥已发布 → `bridge` 事件 + 通知留痕（单系列异常隔离 warning 不阻断）。**清偿不在探测内自动做**，runbook：`scrape cards --set X` → `ingest --set X`（`nameEn`→`name_en`）→ `validate --set X` → `activate` → `remap-decks`（映射缺口自动清偿）；桥全部清偿后从配置清单摘除该系列。
- FR-5.2 **L1 赛制**：每日对赛制页、公告列表页、**开放赛制"特别的卡牌"外链页**做**正文提取后**的 hash 快照比对（剔除页脚/时间戳等动态区块，避免假阳性）；变更 → 抓新内容 → 自动生成结构化**变更提案** `proposals/YYYYMMDD_*.yaml`（解析出的标记集合/能量种类/白名单/禁卡表/视作覆盖/生效日期 + 原文链接）→ 人工确认 → `apply` 生成新快照。**旧快照永不删除**。
- FR-5.3 **L2 勘误/规则**：人工维护 YAML（errata、rules_documents），导入脚本入库；每次新包发售后 2 周内主动检查一次勘误公告。**供给侧闭环（v1.31，task 047）**：L1 公告监控标题命中勘误类关键词（勘误/补充说明/订正/更正）时，needs_manual 提案附带 `errata_drafts` 草稿骨架（config/errata yml 同形，errata_id/card_id/effective_from/corrected_text 留空不猜、notice_url 已填），人工核对公告后填写移入 `config/errata/` 由 `legal-errata` 消费；`ErrataSeed` 拒空串守卫未填草稿不可误导入。
- FR-5.4 赛季日历：每 2~3 个月赛季开启时强制全量对账（库内合法性判定结果 vs 赛制页**按赛制分别**逐卡核对——标准白名单 26 种 / 开放白名单 32 种各自核对）。
- FR-5.5 变更通知：本地桌面通知（必选），webhook（可选），附 diff 摘要。

### FR-6 版本化与回滚（Phase 1b）

- FR-6.1 **双轨版本化**（对齐 MTGJSON[^17^]）：数据版本 = `vYYYYMMDD.N`（每次合入递增，写入 CHANGELOG.md 与 manifest）；结构版本 = `schema_version`（SemVer，存 `meta` 表与 manifest.json；当前 **3.0.0**，v1.39 起）。每次合入生成 manifest（来源、时间、变更卡数、DB hash）。既有库执行迁移链时 meta 版本幂等升级，不被既有旧值固定。赛事身份统一对应 **user_version 14**；尚未执行迁移的真实库与旧 dist 仍各自保留 schema 2.0.0 / user_version 13，不混写快照版本。**v1.40（task 067）manifest 增 `data_version`（整数，单调）：导出边界比对本次与上一 dist 的内容指纹（契约 JSONL 八件 checksum + legality data；parquet/db 为派生品不入指纹，避免 built_at 类易变字节假漂移），指纹不变沿用旧值、变化 +1，并附 `data_changes` 计数差集（{key: {from, to}}，无变更空表）；`version`（日历轨）每构建重取 `v{YYYYMMDD}.{data_version}`（FR-6.1「每次合入递增」落实）——下游盯 version 看发布新鲜度、盯 data_version 单调性看内容变更，均可主动检测「参考面刷新」，不必重算对账。首次发布从 1 起、changes 留空（基线即第一版）；旧 dist 无该字段按 0 兼容。**v1.44（task 080）manifest 增 `data_revisions`（记录级修订日志）**：文件级指纹之外，对契约 JSONL 八件逐记录做主键 → 行内容哈希 diff（cards.card_id / sets.set_id / tournaments.tournament_id / decks.deck_id / deck_appearances.appearance_id / relations.(card_id,relation_type,related_card_id,kind) / deck_cards.(deck_id,card_id,group_key)，同键冲突加出现序后缀 / pairings.(tournament_id,phase,round,table_no)），变更文件落 `{added, removed, changed, changed_ids, truncated}`——changed_ids 为变更主键清单（截断上限 500，超出 `truncated: true`）；指纹未变（无内容变更）或首次发布时为 `{}`。补齐 data_changes 行数差集对**就地内容修订**（行数不变，如卡文本订正、archetype_name 漂移）不可见的缺口，下游凭 changed_ids 判断存量包是否需要重算。**
- FR-6.2 **字段纪律**：导出契约与 SDK 返回模型**只加字段、不改语义、不删字段**；破坏性变更必须升 schema major，并在 CHANGELOG 四段式（Added / Changed / Deprecated / Removed）中以 Deprecated 段**提前一个版本预告**。v1.38 补记 task 039 `effect_tags` list→dict 为 **schema 2.0.0**；旧 list 输入继续由 Card before-validator 兼容，读出结构统一为 dict。v1.39 的 **schema 3.0.0** 将旧 EN deck ID 退役为 `deck_id_aliases` / `legacy_ids` 别名，不再保留新旧重复实体；`appearance_id` 与 `legacy_ids` 为增量字段，读取旧 dist 时分别按 `None` / 空数组兼容。
- FR-6.3 回滚 = 切换到上一版本 DB 文件；raw 层只追加不覆盖，清洗逻辑可整体重跑。
- FR-6.4 schema 演进用 **`PRAGMA user_version` + `migrations/` 顺序编号 SQL 脚本**（轻量、与 raw 可重跑互补）；Alembic 延后至 schema 真正频繁演进时再引入。**每个脚本与其 user_version 更新在同一事务执行（v1.38）**：中途异常整体回滚，不留临时表/视图等对象，修复后可安全重跑。migration 014 的结构 SQL 与后续 raw 驱动旧实体迁移必须在同一 SQLite 事务完成，预检或写入任一步失败均回滚到 user_version 13，不得半迁移仍标 14。

### FR-7 导出契约（Phase 1b）

dist/ **七件套**（对齐 MTGJSON/Scryfall 惯例[^17^]）：

```
dist/
├── manifest.json      # {version: "v20260801.1", schema_version: "3.0.0", built_at,
│                      #  db_sha256, counts: {cards, sets, snapshots, relations},
│                      #  data_version（内容指纹变化才递增，task 067）,
│                      #  data_changes（计数差集 {key: {from, to}}，无变更 {}),
│                      #  data_revisions（记录级修订日志，task 080：变更文件 →
│                      #  {added, removed, changed, changed_ids, truncated}，无变更 {})}
├── cards.jsonl        # 一行一卡，cards 表全字段（含 text_raw）
├── sets.jsonl         # 系列表全字段（下游按系列过滤必需）
├── relations.jsonl    # card_relations + name_groups + cards_name_group（进化链/同名/mentions/union）
├── legality.json      # {meta, data: {snapshots: [...], errata: [...]}} 全部快照：标记集/
│                      # 能量种类/白名单/禁卡表/mark_overrides/生效期（"赛制=卡池集合+规则覆写"
│                      # 结构，借鉴 ryuu-play[^20^]）+ 勘误表（供 JSONL 后端 effective_text）
├── ptcg-cn.db         # 只读 SQLite 快照（WAL checkpoint 后复制；可以 immutable 模式打开）
├── checksums.sha256   # 上述全部文件的 SHA-256（完整性校验）
└── schema.md          # 字段字典：由 Pydantic 模型半自动生成（model_json_schema）+ 人工注释，
                       # CI 做一致性检查防漂移
```

- 文件级 meta 约定：`legality.json` 顶层为 `{meta: {schema_version, built_at}, data: {...}}`；JSONL 文件首行可选 meta 注释行。
- Phase 2 扩展（v1.10，只加不删）：追加**赛事四件套** `tournaments.jsonl` / `decks.jsonl` / `deck_appearances.jsonl` / `deck_cards.jsonl`（deck_cards 行附 `group_key` / `stat_scope` 冗余列，JSONL 消费方免联表）；manifest.counts 加四项；schema.md 附统计 canonical SQL 全文与复算示例（FR-9.6/9.7）。v1.39 起 `deck_appearances.jsonl` 增加 `appearance_id`，`decks.jsonl` 的每个 DeckRecord 增加 `legacy_ids` 数组；`appearance_key`、teamName、player_ref 不新增到 SDK，旧 dist 缺增量字段时按空值兼容。
- Phase 4 起增出 `cards.parquet`（v1.27 实装，task 043）：**第十四件**，cards 表全列（effect_tags JSON 原样为字符串列，下游自解析），pyarrow 直写；胜率统计 OLAP 下游（DuckDB）直读免灌库。`checksums.sha256` / `manifest.json` 同步登记；`--no-parquet` 开关供精简环境跳过，发布件不得残留旧 cards.parquet 或其 checksum 登记；启用时行数必须等于 cards.jsonl。只出 cards 一件——赛事四表 parquet 化等下游真有 DuckDB 分析需求再议。
- **发布原子性（v1.38）**：在 dist 同级临时目录完整构建并校验后替换发布；构建或替换失败时既有 dist 逐字节保持不变，临时对象清理后可重跑。
- 消费指引（写入 schema.md）：JSONL 适合全量灌库/流式分析；**规则语义（legal_at / effective_text / validate_deck）请走 SDK**（FR-8），避免下游自行实现导致语义漂移。

### FR-8 下游 SDK（Phase 1b 起）

`ptcgdb.sdk`：**SQLite 与 JSONL 双后端、同一接口**（对齐 TCGdex"静态数据与 API 同数据"思路[^18^]）。

```python
from ptcgdb.sdk import open_db, open_jsonl

db = open_db("data/ptcg-cn.db")          # 或 open_jsonl("dist/")
db.schema_version                         # -> "3.0.0"；下游启动时断言主版本兼容

# —— 点查与检索 ——
db.get_card("CSV1C-009")                  # -> Card | None
db.search_cards(name="喵喵",               # 模糊匹配 name_full / species
                marks=("G", "H", "I"),
                card_type="pokemon",
                has_rule_box=True,
                is_tera=True,
                set_ids=("CSV10C",),
                limit=100)                # -> list[Card]
db.get_set("CSV10C")                      # -> Set
db.list_sets(era="朱&紫")                 # -> list[Set]

# —— 合法性（一等公民，纯函数语义）——
db.legal_at(date="2026-08-01", format="standard")   # -> LegalityPool
#    LegalityPool: card_ids: frozenset[str]; snapshot_id: str;
#                  by_name_group: dict[str, list[str]]
db.effective_text("CSM2D-339", date="2026-08-01")   # -> EffectiveText
#    解析优先级：勘误（最新生效）> 最新印刷 > text_raw

# —— 版本与历史 ——
db.snapshots(format="standard")           # -> list[Snapshot]；S5 历史回放入口
db.changelog(since="2026-07-01")          # -> list[ChangeEntry]

# —— 卡组校验（v1.12 实装，task 026；双后端同一契约）——
db.validate_deck(deck=[...60 个 card_id], date="2026-08-01", format="standard")
#    -> DeckReport: ok: bool; deck_size: int; format: str; date: date;
#                   snapshot_id: str; violations: list[Violation]
#    Violation: kind ∈ {deck_size, unknown_card, not_legal, banned,
#                       name_limit, ace_spec_limit, radiant_limit,
#                       evolution_chain}; detail: str; cards: list[str];
#                  count: int | None（实际数量，供 AI 策略消费）
#    合法性层：banned / not_legal 互斥（禁卡优先），按 card_id 逐卡报告，
#    count = 卡表内 copies 数；无覆盖快照抛 LookupError

# —— 赛事统计（v1.10，FR-9.7，task 029；薄封装 canonical SQL）——
db.stats_usage(date_from="2026-05-01", date_to="2026-08-01", as_of="2026-08-01",
               scope=("pokemon", "supporter", "stadium"), division="master",
               usage_basis="decks", min_n=5)     # -> list[CardStat]
db.stats_winrate(..., layer="auto", mirror="exclude")
db.stats_wws(..., k_a=20, k_b=10)
db.stats_card("沙奈朵ex")                        # 单卡逐赛事钻取
#    CardStat: group_key: str; display_name: str; value: float; n: int;
#              basis: str; layer: str; low_confidence: bool（frozen）

# —— 赛事卡组查询（v1.29，task 045；双后端同一契约）——
db.get_deck("mik_moe:610080")                   # -> Deck | None
db.list_decks(archetype="沙奈朵", date_from="2026-07-16", date_to="2026-08-28",
              mapping_status="full")            # -> list[Deck]（默认 full=统计口径）
#    Deck: deck_id / legacy_ids / archetype_id / archetype_name / deck_code /
#          mapping_status / mapped_ratio / source / cards: list[DeckCardRecord] /
#          appearances: list[DeckAppearance]（含 appearance_id、tournament_date 冗余）
#    get_deck 先查 canonical deck_id，再经别名解析 old_deck_id；list 只回 canonical
#    窗口 = 存在出战条目其赛事日期 ∈ 闭区间（日期 NULL 不进窗口，不猜）；
#    mapping_status=None 不过滤；deck_id 升序 + limit/offset 分页
```

**Violation 语义全集（v1.7 定死）**：

| kind | 判定规则 |
|---|---|
| `deck_size` | 卡表总数 ≠ 60（FR-3.4 ①） |
| `unknown_card` | card_id 不在库（v1.7 新增，additive） |
| `not_legal` | 卡不在该日期/赛制合法卡池内（且未命中禁卡表） |
| `banned` | 命中快照禁卡表（名称 + 特性/招式名限定匹配，FR-3.2 第 1 步）——与 `not_legal` 互斥，禁卡优先报告为 `banned` |
| `name_limit` | 违反 FR-3.4 ② 双层计数（单 card_id 超 deck_limit，或同名组超组上限） |
| `ace_spec_limit` | 违反 FR-3.4 ③（ACE SPEC 全卡组 >1） |
| `radiant_limit` | 违反 FR-3.4 ④（光辉全卡组 >1；v1.7 新增，additive） |
| `evolution_chain` | **预留类型**——官方卡组构筑规则无进化链完整性要求，当前规则集不产生该违规；保留枚举供未来赛制/特殊规则启用，`validate_deck` 默认不返回 |

设计原则：

1. **返回类型一律 frozen Pydantic model**，不暴露 ORM 对象与 session——schema 演进不 break 下游的关键。
2. **规则语义只由 SDK 实现**，SQLite/JSONL 双后端行为一致（同一查询集跑两遍的契约测试保证）。
3. 校验类接口返回**结构化 Violation 列表而非抛异常**——AI 模拟器需要把违规原因喂给策略。
4. `schema_version` 显式暴露，下游一行断言即可防御不兼容升级。

**卡表输入格式（v1.12 新增，task 026；CLI `ptcgdb deck-check --file` 消费）**：YAML 单文件——

```yaml
format: standard        # 可选；CLI --format 覆盖，默认 standard
date: 2026-08-01        # 可选；CLI --date 覆盖，默认当天
cards:                  # 必填：card_id → 数量映射，展开后总数应 = 60
  CSM1aC-001: 4
  CSV10C-025: 2
```

退出码契约：ok 退出 0，有违规退出 1，输入/快照错误退出 2。

### FR-9 赛事卡组与统计基建（Phase 2 扩展，v1.8 新增，task 027 起）

- FR-9.1 **采集范围**：CN 主源 = mik.moe 赛事 API（2023 广州大师赛以来官方积分赛：城市赛/高级赛/超级赛/大师赛，组别 Master/Senior/Junior）；EN 辅源 = Limitless TCG 官方 API（线上赛）+ 主站 HTML（官方大赛上位卡组），备选补充 = TopDeck.gg 免费 API（v1.13）；JP 壳源 = players.pokemon-card.com（名次 + 卡组码，卡表渲染后置），JP 对齐候选 = PokecaBook/ポケカ飯 等卡组聚合站（v1.13）。**只入能映射到简中环境的卡组**：CN 源卡标识 = setCode+cardIndex 与本库主键一致（零映射成本）；EN/JP 卡组按卡名映射率分档 `mapping_status`（full ≥95% / partial <95% / unmapped 0%），统计层仅消费 full。
- FR-9.1a **EN/JP 对齐与筛选口径（v1.13，task 028 调研定稿）**：**内容时代对齐**——简中环境滞后国际（实测：国际已进 Mega 阶段、简中刚退 F），对齐判据不是赛事日期而是**卡级映射**（deck 全量映射简中卡池即视为"简中环境可复现"）；日期窗口仅作成本先验（当前窗口 = 国际 G/H/I 赛季，2025-04 旋转生效 ~ 2026-04-09，随简中退标节奏滚动更新）。**质量筛选，不是有什么拿什么**：①赛事等级——官方系列赛（Regional / International / Special Event / League Cup / EN 卡亚洲联赛 Master Ball·Korean·Premier Ball League ≥32 人，Master 组为主口径），线上 code 赛与小型店赛不收（娱乐卡组比例高、赛制执行松，污染样本）；②名次——大赛 Top Cut 全量、League Cup Top 8（与 CN mik top64 上位口径同构，且 top-cut 转化率天然可得）；pairings 逐局数据不受名次筛选限制全量保留（WR A 层）。EN/JP 样本统计口径标签 `basis=intl_aligned`，不与 CN 样本混同；映射率分布随采集报告如实记录。**主站通道落地口径（v1.15，task 028 收尾）**：Limitless 主站 HTML 人工收录的线下大赛 Top Cut 以独立 source `limitless_site` 入库（basis 同 intl_aligned，migration 010）；standings 为全交表，按**名次截断**（worlds/international/special/regional/master_ball_league/korean_league ≤32、premier_ball_league/league_cup ≤8；tier 正则 + 截断 + 拒收清单统一配置化为 `config/site_tournament_rules.yml`，采集端与入库端共用单一事实源，新增联赛/调整截断 = 改配置零代码，v1.18）；record 三列 NULL 不猜（无比分）；topcut_slots = 截断后名次数物化；EN 卡亚洲联赛照收（task 033，v1.18），JP 卡国内赛事（Japan Championships/Champions League/JCS，日文卡名 EN 桥走不通）limitless_site 通道维持拒收——**v1.20 起改由 JP 对齐二期专用通道接入（task 037：聚合站壳 + 官方 deck confirm 卡表，红线定向放宽与成本守卫见 FR-9.5）**。**decklist 映射链 paren_strip 回退层（v1.15）**：ptcd(set,number) 定位或 name_fallback 经 name_en 桥 0 命中时，剥英文卡名尾部括号修饰（如 "(PAL 172)"）再试一轮，仍无候选照旧 unmapped 不猜。**对齐窗口泛化（v1.21，task 037）**：`alignment_window()` 已泛化为按赛区取值（region 参数），段匹配 = CN 当前段标记 ⊆ 赛区段标记（超集含 JA GHIJ 过渡期，窗口仅成本先验不变）。**JP 聚合站通道落地（v1.21 续，task 037 T7）**：`source=pokemon_card_jp` 入库（basis=jp，migration 009/010 视图已映射）；tournament=一个聚合站 event（店×日×场次），date=文章发布日（≈举办日，旋转边界 ±数日风险以卡组赛制标记交叉校验兜底）；tier = `config/jp_tournament_rules.yml` 分类 slug 档 + **标题 override**（`title_tier_overrides`：PJCS 无独立 slug、混在 champions 分类，标题含「ジャパンチャンピオンシップス」→ pjcs）；映射链 = JA 名→`cards.name_ja` 名字级（库内无 JP 印刷级桥；**多候选裁决（v1.21 续，task 037 T9 实跑校准）**：候选先判 name_group——同组（同名再版）照 EN 链先例 env 收窄 → 最新印刷（T9 首跑 ambiguous 占 92%，根因核查 226 个 distinct ambiguous 名候选 100% 落单一 name_group、零真分歧），跨组 = 真分歧不猜维持 ambiguous miss），未映射全量落 deck_card_misses（no_ja_name_match / ambiguous_ja_name / unknown_card_id）。**在线公开赛收编（v1.35，task 057，2026-10-02 拍板）**：FR-9.1a ①「线上赛不收」定向开口——Limitless 平台自办在线公开赛（名称不命中官方系列赛正则者）满足 ≥64 人 + 非休闲场（拒收正则）+ 日期 ∈ 2025-04-11~2025-08-31（pre-Mega 段）者收编，tier=online_open（coef 0.5）；分类规则配置化 `config/api_tournament_rules.yml`（min_players/tiers 正则/拒收/date_range 同档共置，fail-fast 校验，采集端与 ingest 端共用）；名次不截断（在线赛全交表照收，与 API 通道官方档一致）；pairings 全量保留（本档核心价值 = matchup 供给）。**扩窗（v1.42，task 070，2026-11-07 拍板）**：date_range 扩至 2025-04-11~2026-11-08（pre-Mega 段 + GHIJ 校准窗），档内新增窗内线下非官方档赛事（周赛等，≥64 人非休闲场照收，catch-all 语义 = 平台收录的非官方档赛事，不区分在线/线下）；供给实证 = 真实 API 窗内离线 ≥64 人赛事抽样 8/8 全有 pairings（220–556 行/场）、2025 年场次 >1 年仍全量——v1.35「Mega 后段再议」就此议定（仅限该窗；Mega 中段名义入区间但无采集窗/raw 供给，不构成事实开口）；动机 = 下游 J 标窗格级校准 n（用户拍板：pairings 落地优先，卡组映射 partial 可接受）。**GHIJ 收割窗（v1.41，task 069，2026-11-07 拍板）**：baseline 对齐窗（EN 种子段止 2026-04-09）不覆盖 J 时代——自 2026-09-16（CN J 标生效日）追加滚动收割窗，右端 = 轮询当日；`monitor tourneys` limitless 通道每轮追加一次断点续传收割（force=False，既有 raw 零请求，新发布场次才抓），官方档分类判定不变（online_open 2026 段维持 v1.35「后段再议」未放宽——窗内在线赛供给实测≈0：21 场全 <64 人且 pairings 端点抽样 404）。**实证更正（2026-11-07 晚，task 070 预研）**：初版记录的「API pairings 按场次发布且会衰减」系**探测主机错误**（limitlessapi.com 非官方镜像）所致——真实 API（play.limitlesstcg.com）2025 年场次 >1 年后仍全量服务（4,701 行实测），窗内离线 ≥64 人赛事抽样 8/8 全部有 pairings（220–556 行/场），供给无衰减；GHIJ 窗 pairings 的真实闸门是分类口径（v1.35 online_open date_range 止 2025-08-31 + 官方档名称正则不含非官方档赛事名），非供给缺失。收割轮机制保留（新发布场次自动收编），紧迫性论据作废。
- FR-9.1b **赛事环境推导与落库（v1.13 续，task 028）**：三家赛事数据源均不携带环境标号（CN mik 例外，自带 regulationMark/formatEnd）——`tournaments.env` 统一由**赛事日期 ∩ 赛区旋转日历种子**（`config/tournament_envs.yml`，append-only，官方公告核实后追加新段）推导落库（migration user_version 8 加列）；未命中（早于收集起点/日历缺口）→ env=NULL + 记 monitor 异常，不猜。落库后以**卡组内卡牌最大赛制标记 ∈ env.allowed_marks** 交叉校验，不符告警不拒收。**共享卡组最早环境裁决（v1.39）**：EN 两通道与 JP 的 ingest 和 remap 共用同一卡组当前赛事与 DB 已有出战中的最早非 NULL 赛事日期；后抓到的更早赛事触发重映射，较晚赛事不得覆盖既有更早环境，完全无日期时 `env_marks=NULL` 不猜，同日按 `tournament_id/appearance_id` 决胜。mik 卡 ID 不需 env 映射，保留交叉校验。**范围收口（2026-08-04 拍板）**：收集与维护以当前简中比赛环境为起点，历史赛事不回填、历史日历段不补录；FR-9.1a 的 EN 对齐窗口属当前环境参照数据，随简中环境演进滚动前移（下次旋转时评审种子与窗口）。
- FR-9.2 **数据模型**：§7.5 tournaments / decks / deck_appearances / deck_cards 四表。**mik deckId 实测为内容实体**（同一套 60 张清单按内容去重，可被多名选手/多场赛事共用）——内容（decks）与出战条目（deck_appearances）分表，名次/积分/选手/A 层战绩挂出战条目（v1.10 续，task 027 实测订正）。卡组构成**保真全量存 60 张**（含能量，供 `validate_deck` 复用做真值校验）；`card_id` 可空 + `raw_name` 保真，映射不上的卡不猜测。
  - **出战身份（v1.39）**：`appearance_id` 是公开稳定 ID，由 `tournament_id + appearance_key` 确定性哈希生成；`appearance_key` 是内部源侧键，数据库约束 `appearance_id` 唯一且 `(tournament_id, appearance_key)` 唯一，旧 `(deck_id,tournament_id,rank)` 主键退役，`rank=-1` 等源事实原样保留。mik 键 = 排序后的全队 `players.pinCode` + 当前 deckId（teamName 与队员顺序不入身份；无 pinCode 时仅可审计降级并告警）；Limitless API = tournament + player，Limitless site = player + decklist_id，JP = 官方 deck_code。完全相同重复行映射同一 ID；同 key 出现不同 rank/record 等冲突事实时中止该赛事，不后写覆盖。
  - **EN 内容身份（v1.39）**：两通道抽取 `(name,set,number,count)`，number 统一字符串、空 set/number 统一 NULL，按 `(name,set,number)` 聚合 count 后以排序 canonical JSON + SHA-256 生成 deck ID，保留各自源前缀；JP 同形聚合重复同卡 count，mik 源 deckId 不改名。archetype、section、数组顺序、decklist_id、CN card_id、env、fetched_at 不进入 EN 内容身份，不跨 EN 源前缀合并。
  - **旧 ID 别名（v1.39）**：raw 驱动合并旧 EN 实体时写入 `deck_id_aliases(old_deck_id,new_deck_id)`，只保留 canonical deck；appearances 按稳定出战身份重挂接，同一源出战去重，不同选手/队伍不合并，deck_cards 复制同一内容单份绝不相加。导出 DeckRecord 增加 `legacy_ids`，`get_deck` 先查新 ID 再解析别名，其他查询与统计不返回旧实体。
- FR-9.3 **统计范围（硬约束）**：使用率/胜率统计**仅含宝可梦、支援者、竞技场**（card_type / trainer_subtype 判定）；**能量、物品、宝可梦道具不进统计**。统计粒度 = **name_group**（跨印刷同名合并，与 FR-3.4 计数口径一致）。
- FR-9.4 **统计指标体系（v1.9 定稿）**：三指标，统计单元 = **name_group × 时间窗**（默认滚动赛季），仅消费 `stat_scope ∈ {pokemon, supporter, stadium}` 且 `mapping_status='full'` 的卡组。**赛事赛制口径（v1.45，task 082，2026-12-20 拍板）**：eligible 赛事范围只含 **标准赛制**（`tournaments.format = 'standard'` 正向过滤；未知赛制 NULL/未来新值不进池，不猜）——mik 城市赛存在 regulation=Expanded 开放赛制场次（regulationMark=EXP，卡组可含退标卡），上游字段保真入库不动，统计消费侧排除；全库仅 mik 10 场 expanded 受影响，其余源 format 全 standard 零漂移；三指标 + drilldown + matchup 六个 canonical SQL 的 eligible 与 engine.py 内联 eligible 片段（meta n_tournaments / excluded_no_archetype / layer 判定 / matchup 范围）统一口径，`v_tournament_weights` 视图加 format 列承载（migration 015，jsonldb 同步）。公共权重：
  - **卡组名次权重** w_d：官方积分优先（mik points / Limitless points），无则 1/rank；赛事内份额化 w̃_d = w_d / Σ_{d∈t} w（跨赛事可比）；
  - **赛事权重** W_t = tier 系数（开放词表 `config/vocabularies/tournament_tiers.yml`：大师赛/PJCS=4、超级赛/CL=2、高级赛/Regional=1.5、城市赛=1）× log10(参赛人数) × 时间衰减（半衰期 90 天：0.5^(天数/90)）。**参赛人数不可得时人数因子中性化（v1.21 续，task 037，2026-08-16 拍板）**：JP 聚合站通道不携带参赛人数（participant_count=NULL，106/106 场），`v_tournament_weights` 静态权重件改为 `participant_count IS NULL → tier_coef 单因子`（人数因子置 1，migration 012），不猜人数；CN/EN 各源均有人数，口径零漂移。
  1. **加权出场率 WUR**：`WUR(c) = Σ_t W_t·Σ_{d∋c} w̃_d / Σ_t W_t`——该卡在加权卡组中的出场份额。主口径 = 携带卡组数（**出战条目数 deck_appearances**——同一内容多套出战按多次计，与 mik deck-static-by-tour 的 variant count 口径一致、可直接对账）；副口径按 count 张数加权（报告注明）。v1.39 起 WUR、WR-A/B、WWS 与 drilldown 均以 `appearance_id` 连接/分组，禁止同 deck/tournament/rank 的多出战统计坍缩。
  2. **胜率 WR（按数据可得性分层）**：**A 层**（Limitless，有 record/pairings）：`WR(c) = (wins + 0.5·ties) / (wins + losses + ties)`（携带 c 的卡组逐局战绩）；pairings 可得时**剔除镜像对局**（双方同含 c）并注明口径。**镜像剔除口径（v1.25，task 041 实装）**：`--mirror exclude` 时**仅消费 pairings 覆盖的赛事**，以逐局（pairings.winner）为单位判定「双方卡组同含 c（name_group 口径）」→ 镜像局剔除，WR(c) = 非镜像局中携带方的逐局胜率；`--mirror include`（默认）维持 standings `record_*` 汇总口径。两种口径数据源不同（逐局 vs 汇总），meta 各自标注数据源与覆盖赛事数，**不追求数值相等、互不混算**。**B 层**（mik，无逐局对阵——swiss 端点仅赛事进行中可用）：**代理胜率 = top-cut 转化率** `CR(c) = 加权 top-cut 携带 / 加权总携带`，与 `deck-static-by-tour` 的 topcutTimes/share 抽样对账。**B 层要求 participant_count（v1.21 续，task 037）**：top-cut 转化率与基准转化率 q0（topcut 名额/参赛人数）均以人数为分母，且 JP 通道只收上位卡组（CR 恒 1 无信息量）——canonical SQL（winrate_b/wws）对 participant_count NULL 的赛事直接排除，故 JP 样本 WR/WWS 不可用、仅产 WUR。
  3. **加权胜率 WWS**：`WWS(c) = WUR(c) × WR_adj(c)`——WR_adj 为**贝叶斯收缩胜率**：A 层 `(W + k·0.5)/(N + k)`（k=20 等效局数，向 50% 收缩）；B 层 `(T + k·q0)/(U + k)`（q0 = 赛事基准转化率 = topcut 名额/参赛人数，k=10 等效卡组）。低样本卡向基准收缩，出场率叠加后突出"高出场 × 高胜率"的环境核心卡；业务解释 = **该卡对环境胜利的贡献份额**。
  每个指标输出附带**样本量 n 与口径标签**（A/B 层、镜像口径、主/副口径）；n 低于阈值（词表定）打 `low_confidence` 标记。**模拟对战结果永远落独立库**（既有红线），赛事统计派生表在主库。
  4. **matchup 对阵矩阵（v1.25，task 041）**：统计单元 = **archetype_name × archetype_name**（有向：行 = 视角方），数据源 = pairings 逐桌对阵 ⋈ deck_appearances（`v_pairing_players` 视图）——`MR(a→b) = (wins + 0.5·ties) / n`（携带 a 的卡组对携带 b 的卡组的逐局胜率，平局计 0.5）。**不按 mapping_status='full' 过滤**：matchup 消费源站卡组归类名，不依赖卡级映射；meta 回显说明。输出长表 archetype / opponent / n / wins / losses / ties / winrate / low_confidence；样本仅 pairings 覆盖赛事（limitless 通道）。
  5. **archetype 粒度（v1.26，task 042）**：三指标（WUR/WR/WWS）canonical SQL 统一 `:granularity` 命名参数（`card`=默认现状 / `archetype`）。archetype 粒度统计单元 = `decks.archetype_name`（源站归类名，开放字符串不建词表不归并同名不同写），权重公式/窗口/basis/时间衰减**不变**；**卡组级去重**——每出战条目每 archetype 一权重（不再按卡展开）；`stat_scope` 卡级过滤不适用（忽略并在 meta 回显）；archetype_name NULL/空的出战条目排除并计数回显 `excluded_no_archetype`（不设「未命名」桶，不虚构归类）。**跨语言命名分裂不治理**：basis=cn（中文归类名）/ intl_aligned（英文）各自命名同源一致；`--basis all` 混合时分裂如实呈现 + meta 警告；跨语言归一（经卡组核心卡 name_group 桥接）后置。JP 源 archetype 全空 → basis=jp 返回空 + 回显排除数，不报错。
- FR-9.5 **采集纪律**：mik 2s/请求，只拉上位卡组（rank-individual 默认 64/页与 top64 对齐）；Limitless 匿名额度 50req/5min 内；players 壳数据低频、卡表渲染单独评估。**JP deck confirm 端点定向放宽（v1.20，2026-08-14 拍板，task 037）**：pokemon-card.com 仅 `/deck/confirm.html/deckID/{码}` 端点对 **JP 对齐窗口内（JA 旋转日历 GHI 段 2025-01-24~2026-01-22 含过渡期）官方赛事上位卡组码**（聚合站收录为入选依据）开放定向批量解析——限速 5s/请求 + 熔断 + 逐码断点续传 + 请求台账；**成本守卫**：采集前先出请求量估算，超闸门（默认 500 请求，task 037 开工可拍板调整）降级只收最高等级场次（PJCS/チャンピオンズリーグ）；闸门判定落**采集计划快照** `data/raw/pokemon-card-jp/plan.json`（v1.21 续，task 037 T7：decision/window/selected_codes/gate，scrape 尾部落盘，ingest 据此执行降级过滤——degraded 时只收 champions 分类 event，快照缺失按 full 宽容）；其余官方站页面维持既有抽样红线（≤35 请求、≥2s/请求、绝不批量）不变。**隐私最小化**：player_ref 只存官方选手编号（pinCode），不存昵称等个人信息。
- FR-9.6 **可复算性契约（v1.10，task 029 设计）**：任何对外公布的统计指标，必须能由**库存事实 + 公开公式**复算——"metrics are derived, never stored as truth"。
  - **事实完整性**：权重全部输入落库——tournaments 存 tier_coef（物化自词表）/ participant_count / topcut_slots / date，decks 存 rank / points / record 三列，deck_cards 存 count / stat_scope 并可联 cards_name_group 得 group_key；SQL 消费方**不读词表文件**即可完成复算。
  - **派生非真相**：统计结果只以**视图/查询**形态存在；未来若加缓存表必须标注 derived 且支持一键重建。既有红线不变：模拟对战结果永远落独立库。
  - **canonical SQL 单一事实源**：三指标的标准参数化 SQL 存 `ptcgdb/stats/sql/*.sql`（`:as_of` / `:date_from` / `:date_to` / `:scope` 等命名参数），CLI、SDK、schema.md 附录三处共用同一文件；下游 SQL 用户复制即得与官方一致的口径。
  - **口径版本化**：meta 表记录 `name_group_rules_hash` 与 `tournament_tiers_hash`（词表 SHA-256 前 12 位），manifest.json 同步——跨库比对复算结果先核对口径版本。
  - **as_of 回显**：时间衰减依赖查询时点，一切统计输出（CLI/JSON/SDK）的 meta 必须回显 as_of、窗口、scope、division、口径标签、词表 hash，保证结果可原样重放。
  - **数据质量门（入库即强制）**：①deck_cards 的 count 合计 = 60（is_team/异常赛制登记豁免名单）；②(deck_id, card_id, raw_name) 唯一；③tournament_id / deck_id 采用 `{source}:{源侧id}` 口径防跨源碰撞；④mapping_status 阈值固化（full ≥95%）；⑤appearance_id 唯一、(tournament_id, appearance_key) 唯一，别名 new_deck_id 必须指向 canonical decks；⑥导出前 `PRAGMA foreign_key_check` + `integrity_check` 通过。
  - **精度约定**：计算全链 float64；CLI 表格展示四舍五入 4 位，JSON/CSV 输出全精度。
- FR-9.7 **统计与查询接口（v1.10）**：
  - **物化视图**（随迁移落库，导出 DB 自带）：`v_stat_deck_cards`（deck_cards ⋈ decks ⋈ deck_appearances ⋈ tournaments 四表联查 + 范围过滤[`mapping_status='full'` ∧ stat_scope 三类] + group_key 预联，行粒度 = 出战条目 × 卡；v1.39 起携带 `appearance_id`）、`v_tournament_weights`（赛事静态权重件 tier_coef × log10(participant_count)；衰减因子由查询参数 as_of 计算）。视图只封装过滤与连接，**不含业务公式**——公式只在 canonical SQL。
  - **CLI**（`stats` 升级为子命令组，裸 `ptcgdb stats` 兼容旧对账行为）：
    ```
    ptcgdb stats overview                        # 原"各系列/标记卡数对账"（兼容）
    ptcgdb stats usage   [--as-of D] [--from D --to D | --window-days 90]
                         [--scope pokemon,supporter,stadium] [--tier ...] [--division master]
                         [--usage-basis decks|copies] [--granularity card|archetype]  # v1.26
                         [--min-n 5] [--format table|json|csv]
    ptcgdb stats winrate [--layer auto|a|b] [--mirror exclude|include] [--granularity card|archetype] [公共参数同上]
    ptcgdb stats wws     [--k-a 20] [--k-b 10] [--granularity card|archetype] [公共参数同上]
    ptcgdb stats card <卡名>                      # 单卡钻取：逐赛事出场/名次/转化历史
    ptcgdb stats matchup [--min-n 5] [--format table|json|csv]  # matchup 对阵矩阵（v1.25，task 041）
    ptcgdb query "<SELECT ...>" [--format table|json|csv] [--limit 500]
    ```
    `ptcgdb query` 以 SQLite 只读 URI（`mode=ro`）打开，仅放行 SELECT/WITH 语句（拒绝写操作与 ATTACH），是下游"像写 SQL 一样查库"的官方入口。
  - **默认口径**：`division=master`、排除 is_qual / is_team 场次（`--include-qual` / `--include-team` 显式放开）；scope 默认三类全含。**division 未知不排他（v1.14 续）**：division IS NULL 的赛事（Limitless 不暴露组别）不因 division 参数被排除——未知不虚构、也不误杀。**basis 口径（v1.14）**：`--basis cn|intl_aligned|all`（默认 cn——EN/JP 对齐样本不与 CN 混同，FR-9.1a），canonical SQL 统一 `:basis` 命名参数，CLI/SDK meta 回显。
  - **SDK**（FR-8 Phase 2 追加，见 FR-8 接口草图）：`db.stats_usage() / stats_winrate() / stats_wws() / stats_card(name)` 薄封装同一 canonical SQL；v1.25 追加 `db.stats_matchup()`（matchup 矩阵，task 041）；v1.26 三指标加 `granularity` 参数透传（task 042）；v1.29 追加**卡组查询** `db.get_deck(deck_id)` / `db.list_decks(archetype=None, date_from=None, date_to=None, mapping_status='full', limit=100, offset=0)`（task 045）——返回 frozen `Deck`（decks 内容实体 + `cards: list[DeckCardRecord]` + `appearances: list[DeckAppearance]`，出战条目冗余 `tournament_date` 便于窗口消费）；`mapping_status` 默认 `'full'` 封装统计口径（FR-9.1 只消费 full），显式传 None 不过滤；窗口语义 = 存在出战条目其赛事日期 ∈ [date_from, date_to] 闭区间（日期 NULL 的赛事不进窗口结果，不猜），两界均空不过滤；排序 deck_id 升序、limit/offset 分页稳定；JSONL 后端懒加载赛事四件 JSONL（首次调用才读盘）。v1.39 起 AppearanceRecord / DeckAppearance 增加 `appearance_id`，DeckRecord 增加 `legacy_ids`；DB/JSONL `get_deck` 均先查新 ID 再解析旧 ID 别名，list 只回 canonical deck，旧 dist 缺字段兼容，`appearance_key` / teamName / player_ref 不进入 SDK。
  - **导出追加**：见 FR-7（赛事四件套，只加不删）。
- FR-9.8 **赛事数据刷新管线（v1.17，task 031）**：赛事数据与新卡同享可持续增量维护——
  - **ingest 窗口守卫**：`ingest-limitless` / `ingest-limitless-site` 写库前判定赛事日期 ∈ EN 对齐窗口（与采集端同一 `alignment_window()` 单一事实源，FR-9.1a 成本先验）；窗口外 → 计数跳过（不写 tournaments/decks/deck_cards/pairings，**不删既有行**）；有 list/索引条目但日期缺失 → 照入库 + warning（不猜）。**缺 list/索引条目拒收（v1.36，task 058）**：赛事 ID 在 list/索引页 raw 中查不到（元数据不可得：date 恒缺失、窗口守卫与分类规则均无法执行）→ 拒收入库（API 通道计 `skipped_no_list_entry`、site 通道计 `skipped_no_index_entry`，warning 留痕，不写库不删既有行）——取代 v1.17~v1.35 的「最小入库不猜」放行分支（索引页 TTL 刷新收窄后旧 ID 永久消失，该分支会让已清除的窗口外残留每次全量 ingest 吃回，2026-10-17 SEASAC 幽灵赛事教训）。开关 `enforce_window`（CLI `--enforce-window/--no-enforce-window`，默认开）。依据：raw 层 append-only，窗口外残留 raw 永存（2026-08-08 冒烟残留教训），守卫保证重跑 ingest 不吃回已清除数据。**多窗语义（v1.41，task 069）**：`ingest_limitless` 接受 `windows` 显式列表（`[(from, to), ...]`），传入时取代单一 alignment_window()，赛事日期命中任一窗即入库——monitor GHIJ 收割轮传 [baseline 对齐窗, GHIJ 收割窗]（FR-9.1a v1.41），直调 CLI 不传时行为不变。
  - **L0 remap 钩子**：L0 有新系列合入（activated 非空）时，快照后处理前自动跑 `remap_decks`（v1.16 引擎，幂等、partial→full 单调升级）；resolved>0 时摘要并入同一 CHANGELOG 版本块并 emit 通知事件；留痕 = `deck_card_misses.resolved_*` + CHANGELOG。卡库未增长不触发（手动 `remap-decks` 仍可用）。
  - **词表变更重算（`ptcgdb recaliber`）**：比对词表 hash vs meta 现值（FR-9.6 口径版本化）；无漂移报 unchanged；有漂移 → 全量重物化 `tournaments.tier_coef`（tier 列值不动只重映射系数，tier 未命中词表置 NULL 不猜）→ meta hash 刷新 → data_version 递增 + CHANGELOG Changed 块。视图引用 tier_coef 列查询时计算免重建；manifest.caliber 随下次 export 自动刷新。
  - **增量编排（`ptcgdb monitor tourneys`）**：`--source mik|limitless|site|all`（默认 all）编排既有采集+入库一站跑完——mik 断点续传轮询（既有 raw 零请求）→ ingest-tourneys（**收集起点底线守卫（v1.34，2026-09-19 拍板）**：自动带 `date_from=cn_collection_start()` = 日历 cn 段最早 effective_from（当前 2026-07-16），退赛前积压 raw 不入库；旋转追加新段后取最早段不漂移）；EN 双通道按 `--refresh-days N`（缺省 14 = 赛后约 7 天 decklist 延迟公开 + 余量）对近 N 天窗口**强制重抓**（force + 收窄 date_from）→ ingest（窗口守卫开）；`--dry-run` 只打印计划零请求。限速/熔断复用各采集器既有配置（FR-9.5）。

### FR-10 对战模拟数据契约（Phase 4，v1.27 新增，task 043；骨架级，细表结构后置）

- **隔离红线重申**：模拟对战结果**永远落独立 SQLite 库**（建议路径 `data/sim.db`，下游可自选），卡牌主库 `ptcg-cn.db` 对下游只读、永不被模拟侧写入；sim 库不进入导出契约、不公开分发。
- **关联键**：sim 库经 `card_id` / `name_group` 与主库、导出件、统计层同一命名空间互联；模拟侧引用卡组的自描述形态 = **60 张 card_id 列表 + 合法性快照 id**（`legality.json` snapshot_id），保证任意结果可按当时环境复现。
- **方向性三层骨架**（意向，供下游规则引擎项目对齐；**本 repo 不建表不实现**，细结构在规则引擎项目启动时定稿并回写本节）：`sim_runs`（一次模拟配置：引擎版本/策略/种子/卡组引用）→ `sim_matches`（卡组×卡组对局集：局数/胜负平汇总）→ `sim_games`（逐局结果：先后手/回合数/胜方）。
- **本 repo 侧的配套**：效果标签层（§6.4，tag_card detail 精确定位消费面）+ `validate_deck` 结构化违规（Violation 喂策略，§FR-8）+ `cards.parquet`（OLAP 直读，FR-7）即为模拟基建的全部数据接缝；规则引擎与 AI 策略本身是下游项目（§1.3 非目标边界不变）。

## 6.2 同名归组规则（name_group，数据建模硬约束）

以下全部视为**不同名**：ex 后缀（獒教父 vs 獒教父ex）、ACE SPEC 标志（大师球 vs 大师球 ACE SPEC）、owner 前缀（喵喵 vs 火箭队的喵喵）。
以下视为**同名**：不同插画/人物的"博士的研究"、"老大的指令"[^1^]。
归组 key = 规范化完整卡名；`species` 单列用于检索。归组规则表人工维护、可追加。
V-UNION：4 个部件卡面同名（如"超梦V-UNION"），归同 name_group，但 deck_limit 按部件各 1 另计（部件间关系见 6.3 `union_part_of`）。

## 6.3 卡牌关系（card_relations）

`relation_type ∈ {evolves_from, evolves_to, mentions, reprint_of, union_part_of, name_group}`。
- evolves_*：由 evolves_from_text 解析生成。**训练家宝可梦（owner）进化链内部封闭**——同 owner 宝可梦只能由同 owner 宝可梦进化而来（火箭队的/莉莉艾的/竹兰的/玛俐的/N的 等所有 owner 组均适用，不限火箭队）[^16^]，校验器依赖此约束。
- mentions：卡名词典全文扫描自动生成 + 抽样人工审核，服务于 AI 检索 combo。
- reprint_of：跨系列同名卡归组。
- union_part_of：V-UNION 部件 → 组合体（配合 `union_position` 方位字段，4 部件齐全性见 FR-2.3）。

## 6.4 效果文本策略（本期边界）

- `text_raw` 逐字保留，**绝不做术语规范化**（朱紫起"气绝"改"昏厥"，新旧卡用词不同）；检索层另建同义词索引。
- 本期仅叠加**粗粒度标签**，不做效果 DSL。**词表口径（v1.22，task 038 定稿；v1.24 起 29 个）**：意图标签 29 个（按对战意图分类：draw/search/mill/discard_recover/hand_disrupt/damage_boost/spread/heal/protection/status/energy_accel/energy_move/energy_disrupt/gust/switch/bounce/removal/ko/copy/lock/modifier/evolution/special_behavior + coin_manipulate/bench_attack/win_condition/special_summon/counter_shift_self + cooldown（v1.24，task 040 抽检拍板自 lock 拆出：lock=对手向封锁/无效化，cooldown=自身招式使用节奏限制——下一回合无法使用/无法连续使用，非封锁语义））+ 机制 flag 3 个（coin_flip/once_per_turn/conditional，落 detail.flags 不占意图标签数），词表文件 `config/vocabularies/effect_tags.yml` 为唯一事实源，**开放追加**——新标签/新措辞 = 只改词表零代码（原「词表 ≤20」上限废止，硬上限无工程意义，实证驱动优先）。标注方法 = 规则打底（词表模式匹配，确定性 + 幂等可重跑）+ 人工兜底（零命中/模式冲突入 question 清单核销，不猜）。谜之化石类"训练家卡当宝可梦"等特殊行为卡以 effect_tags 的 special_behavior 标注。范围以简中当前环境（F 之后）为准，旧机制（GX/棱镜/TAG TEAM 等）整理性打标从简。
- `cards.effect_tags` 填充结构（v1.23）：`{"tags": [...], "detail": {"attacks": {"<下标>": [...]}, "ability": [...], "text": [...], "flags": [...]}, "labels": [...]}`——tags = 卡级去重意图标签集（检索/统计消费面，命中顺序 = 词表顺序）；detail = 分项明细 + 机制 flag（规则引擎精确定位消费面）；labels = mik 机制标签原样保留（一击/连击/汇流/古代/未来/究极异兽等，ingest 派生，v1.23 追加键）；空对象 = 已标注无命中，NULL = 未标注。
- **句级切分与句级打标（v1.32，task 049，2026-08-28 三项拍板）**：`EffectTagDetail` 追加 `sentences` 键（只加不删，随 cards.jsonl/parquet 自动带出 + schema.md 契约行同步）——`[{"kind": "attack|ability|trainer|energy", "attack_index": int|null, "text": 句原文逐字, "tags": [...], "sentence_class": "effect|rule_reference|flavor"}]`。切分 = 确定性规则零 NLP 模型：句末符 `。！？` 与换行（括号深度 0 处）为边界，括号 `（）()【】「」[]［］` 内不切；**括号包裹整句 = 规则引用句 rule_reference，只标句类不打意图标签**（根治规则引用句混入效果句的误标类问题，吼叫尾 lock 同类）；句原文逐字取自源段不改写，text_raw 逐字保真不受影响（切分为派生层）。既有段级字段（tags/detail.attacks/ability/text/flags）口径不变——两层并存不冲突，消费方可选粒度。零命中效果句沿用归类清单人工兜底流程（unknown=0 方可收官）；flavor 类保留占位（当前打标语料无 flavor 文本实例）。**分层红线**：db 到句级切分 + 句级标签为止，参数化解析（抽几张/检索什么类型）不上移，归下游 DSL 定义库。
- **核销与守卫（v1.24，task 040）**：词表条目可选 `exclude` 键 = 段级否定守卫（段文本命中任一 exclude 即整段不打该标签，如「无法…能量…附着」之于 energy_accel——否定语境归 lock 承载）。误命中治理方法论：多命中桶审查（CLI `tag-effects-audit`，标签×pattern 分桶 + 确定性取样）→ 拍板收窄 → 误伤核销（零命中归类补齐至 unknown=0）→ 幂等复跑。已落档的收窄口径：lock 封锁行为锚定（裸「无法/不能」废止）/ ko 排除「使用」（`使(?!用)`）/ spread 排除自伤（`(?<!这只宝可梦)也造成`）/ modifier 限定变更类（裸弱点/抗性词废止）/ hand_disrupt 对手向锚定（己方滤牌/cost、检索展示句、张数比较句、「放回对手的手牌」反向回手均不算手牌博弈）。导出 schema.md 附 EffectTags/EffectTagDetail 模型契约行（只加不删）。
- **扩展流程（v1.22；L0 钩子 v1.24 实装，task 040）**：新卡/新机制经 L0 入库自动打标（L0 管线第 5 步：activate 后对新系列复跑标注器），零命中文本入 question 清单随 L0 报告浮出（unknown 卡号同时进 CHANGELOG extra_items）→ 人工归类三出口（旧标签新措辞 → 追加 pattern / 新意图类别 → 追加标签条目 / 无需打标 → 核销理由落报告）→ 幂等复跑生效，已标卡零漂移。首个实战检验点 = 2026-09-16 30周年庆典补充包。
- 效果 DSL 属于下游规则引擎职责，与静态数据分离（TCG ONE 先例[^19^]）。

---

## 7. 数据模型（Phase 1 全量）

设计原则：①合法性 = 赛制标记 + 快照动态判定，不落布尔值；②原文与派生分层；③同卡多印刷独立成行；④枚举一律开放字符串 + 词表文件，不写死（超级进化ex、FUR 罕贵度等新机制直接进库）；⑤导出与 SDK 字段只加不删（FR-6.2）。

### 7.1 `sets` 系列表

简中商品编号体系多样：CS（日月/剑盾）、CSV（朱紫）、独占编号（收集啦151 旅）、CSVH（嗨皮组合）、CBB（宝石包）、SM-P/SV-P/30th-P（特典）等；"30周年庆典"简中版未划分系列[^15^]，`era` 词表需可追加（含"未划分"取值）。

**主键口径（M1 实测）**：mik 源对特典系列（SMP/SSP/SVP/30thP）的 product 级 `setCode='PROMO'`（内部分组值），与目录 setId 及卡级 setCode 不一致；**sets 行主键一律用目录 set_id**（= 卡级 setCode，如 `30thP`），否则 sets 行与 cards.set_id 错位、对账必炸。mik 垃圾占位日期 `0001-01-01` 归一为 NULL（迁移 003）。

| 字段 | 类型 | 说明 |
|---|---|---|
| set_id | TEXT PK | 商品编号，如 CSV1C（= 朱&紫"亘古开来"） |
| name_zh | TEXT | 系列名（"亘古开来""共逐荣光"等） |
| era | TEXT | 太阳&月亮 / 剑&盾 / 朱&紫 / 特典 / 未划分（开放词表） |
| release_date | DATE | 发售日 |
| regulation_mark | TEXT | 该系列卡牌的赛制标记 |
| expected_count | INT NULL | 官方公布收录数（对账用）。mik 源口径 = `cardsNum` = **含编号外卡的全量数**（M1 实测 CSM2aC=194 = 编号内 171 + 编号外 SR 23）。**注意：cardsNum ≠ 卡面分母**（v1.11 task 030，A2 实测翻案：CS4DaC cardsNum=441 vs 卡面分母 414），卡面分母见 `card_face_total` |
| expected_secret_count | INT NULL | 官方公布的编号外卡数（SR/HR/UR/FUR 等超出分母部分）；mik 源无拆分数据**留 NULL** |
| card_face_total | INT NULL | **卡面分母（种子口径，v1.11 新增）** = 商品主列表收录数。来源优先级：①人工实测（A2 比对数据点）② TCGdex zh-cn 壳 `cardCount.official`（过 sanity 门才播种）③ CBB* 宝石包按包播种（PPNN 复合编号，分母=包内卡数）。种子文件 `config/set_card_face_totals.yml`；未覆盖系列留 NULL（不猜测） |
| source / fetched_at | TEXT | 溯源 |

### 7.2 `cards` 卡牌主表

**编号与主键规则**：
- `card_id = {set_id}-{number}`；`number` 为纯序号（保留前导零，如 `009`；编号外卡用官方实际印刷序号，如 `128`），印刷分母另存 `number_display`（如 `009/127`）。
- 特典卡：`set_id` 取卡面商品编号（如 `30th-P`），`number` 取 PROMO 序号（如 `001`），即 `30th-P-001`。
- 同 `set_id + number` 撞车（同号异画/促销复刻）：`card_id` 追加 `-a`/`-b` 后缀并人工登记原因（罕见情况）。
- 白名单旧卡：每次历史印刷独立成行、归属其原系列；合法性按名称归组判定而非 card_id（见 FR-3.1）。

| 字段 | 类型 | 说明 |
|---|---|---|
| card_id | TEXT PK | `{set_id}-{number}`，如 CSV1C-009 |
| set_id | TEXT FK | |
| number | TEXT | 纯序号（保留前导零，如 009） |
| number_display | TEXT | 卡面印刷编号展示（如 009/127、PROMO_001/30th-P）。**v1.11 口径**：分母 = `sets.card_face_total`（种子覆盖系列，= 卡面分母）；种子未覆盖系列**只显示分子不带分母**（不再用 mik cardsNum 伪装卡面口径）；CBB* 宝石包按包分母（PPNN/包内卡数）。分子始终 = cardIndex 逐字 |
| name_full | TEXT | 完整卡名（含 ex/火箭队的前后缀） |
| species | TEXT NULL | 宝可梦种名（检索用） |
| owner | TEXT NULL | 训练家宝可梦归属（"火箭队""莉莉艾""竹兰""玛俐""N"等，开放词表） |
| card_type | TEXT | pokemon / trainer / energy |
| regulation_mark | TEXT | G/H/I…（卡面原值；"视作"覆盖不走本字段，见 mark_overrides） |
| rarity | TEXT | 罕贵度（开放词表，兼容 FUR 等新罕贵） |
| stage | TEXT NULL | 基础/1阶/2阶/VMAX/VSTAR/V-UNION（开放；v1.33 追加历代复刻机制值 Level Up/LEGEND/Mega Evolution/BREAK Evolution，mik 原值恒等保留循 VMAX 先例，均不产生 rule_box 覆盖） |
| hp | INT NULL | |
| types | JSON | 属性数组（通常为 1 个，前瞻兼容双属性；词表含 草/火/水/雷/超/斗/恶/钢/妖/龙/无） |
| evolves_from_text | TEXT NULL | 卡面印刷原文 |
| evolves_from_id | TEXT NULL FK | 解析出的卡牌引用 |
| evolution_chain_id | TEXT NULL | 派生：同链共享 ID |
| rule_box_type | TEXT NULL | ex / gx / tag_team_gx / radiant / v / vmax / vstar / v_union / mega_ex（前瞻）…（开放词表） |
| has_rule_box | BOOL | 派生查询位 |
| is_tera | BOOL | 太晶/星晶宝可梦标志（ex 的附加属性，rule_box_type 维持 ex 不变）。**v1.33 派生口径（task 054，F-03 再翻案）**：**ingest 主信号 ∪ mapping 层并集**——①ingest 时 mik `pokemonAttr.ancientTrait=="Tera"` 直接派生（task 054 实测该信号一直存在，v1.11「mik 无太晶信号」注记作废；raw 158 张全 ⊂ ptcd 判定集）；②mapping 层 `map-tera`（`external_ids(mik_en)` 桥 → ptcd EN 卡 `subtypes` 含 `Tera`）补 ptcd-only 差集（8 张）并覆盖无 ancientTrait 的情形；30thC 等无 EN 桥系列以太晶信号①为唯一来源。v1.11 口径（ptcd 唯一源）保留为重 ingest 富化携带语义的一部分：重 ingest 不降级既有 is_tera。太晶"备战区不受招式伤害"规则文**不在 text_raw**（mik 源不含规则框文本），结构化归 Phase 3 |
| union_position | TEXT NULL | V-UNION 部件方位：左上/右上/左下/右下；部件组合关系见 card_relations.union_part_of |
| prize_cards | INT | 昏厥时对手获得奖赏卡数，默认 1（ex=2；TAG TEAM GX=3、V-UNION=3〔仅开放赛制〕；超级进化ex=3〔前瞻，简中尚未发售〕） |
| deck_limit | INT | 卡面/机制固有上限：默认 4；ACE SPEC=1；光辉=1；V-UNION 部件各=1（以卡面规则框为准）。赛制级禁限（禁卡=0 张）由快照叠加判定，不改写本字段 |
| is_ace_spec | BOOL | |
| abilities | JSON | [{name, text}] 数组（兼容一卡多特性） |
| attacks | JSON | [{name, cost:[{type,count}] 保序, cost_modifier NULL/"+"（v1.4 增量）, damage_base INT NULL, damage_modifier NULL/+/-/×, effect_text}] |
| weakness | JSON NULL | {type, value} |
| resistance | JSON NULL | {type, value}（可空） |
| retreat_cost | INT NULL | |
| trainer_subtype | TEXT NULL | 物品/支援者/竞技场/宝可梦道具 |
| provides | JSON NULL | 能量卡：提供的能量类型数组（特殊能量含效果文本于 text_raw） |
| is_basic_energy | BOOL | 派生：基本能量（草/火/水/雷/超/斗/恶/钢/妖；妖仅日月时代发行）。合法性按快照 `allowed_basic_energy_types` 判定（FR-3.2），**无全局特判** |
| text_raw | TEXT | 卡面文字逐字保留（特性/招式/训练家效果文）。**不含规则框文本**（mik 源不提供；GX/V/ex/太晶等规则框机制由 `rule_box_type`/`prize_cards`/`is_tera` 结构化承载） |
| effect_tags | JSON NULL | 粗粒度标签（6.4；v1.23 起填 {tags, detail, labels} 结构，task 038/039） |
| alias_of | TEXT NULL FK | **v1.11 新增**：mik 双重列示别名指向正本 card_id（实测 16 张字母编号基本能量 = 同系列数字编号条目的 raw 逐字段全等重复列示，卡面以数字编号为准；CS4DaC/CSVL1C 各 8）。alias 行保留（主键与总数口径不动），统计/去重场景应跟随正本 |
| name_en / name_ja / name_zh_tw | TEXT NULL | 跨语言映射（Phase 2 填充；name_en 来源 mik raw 英文桥 + TCGdex 交叉校验，name_ja 来源 dexId 链日文物种名 + 形态/机制词表（v1.6，v1.5 同 ID 共构作废）+ pokemon-card.com 抽样核对；**name_zh_tw 预留不填充**，v1.5 取消繁中方向） |
| source | TEXT | official_miniprogram / mik_moe / manual… |
| fetched_at | DATETIME | |
| status | TEXT | draft / active / deprecated |

**JSON 字段语义示例**（`attacks` / `weakness` / `resistance`，以本节为准）：

```json
"attacks": [
  {"name": "喷射火焰", "cost": [{"type": "火", "count": 2}, {"type": "无", "count": 1}],
   "cost_modifier": null, "damage_base": 90, "damage_modifier": null, "effect_text": ""},
  {"name": "猛撞", "cost": [{"type": "无", "count": 1}],
   "cost_modifier": null, "damage_base": 20, "damage_modifier": "+",
   "effect_text": "掷1次硬币若为正面，追加20点伤害。"},
  {"name": "双重爆发GX", "cost": [{"type": "水", "count": 2}, {"type": "无", "count": 1}],
   "cost_modifier": "+", "damage_base": 50, "damage_modifier": null,
   "effect_text": "追加1个任意属性能量时，追加50点伤害。（TAG TEAM GX 追加费用形态，卡面印刷 WWC+）"}
]
"weakness": {"type": "水", "value": "×2"}
"resistance": {"type": "斗", "value": "-30"}
```

- `damage_base` 为卡面固定伤害数值；无固定伤害时（如"造成附加能量数×30 点伤害"）为 NULL，`damage_modifier` 取 `+` / `-` / `×`，具体数值由 `effect_text` 表达，本期不做结构化。
- `cost_modifier`（v1.4 增量字段，字段只加不删）：cost 尾部 `"+"` = 追加费用标记（TAG TEAM GX 实测形态 "WWC+"，追加能量触发追加效果），无追加费用时为 NULL；非尾部 "+" 属未知形态，解析器抛错不猜测（M1 实测口径，task 005）。
- `weakness.value` / `resistance.value` 按卡面原样存字符串（"×2" / "-30"）。

### 7.3 其余表

```sql
card_relations(card_id, related_card_id, relation_type, confidence, source,
               PRIMARY KEY(card_id, related_card_id, relation_type));
-- relation_type ∈ {evolves_from, evolves_to, mentions, reprint_of, union_part_of, name_group}

name_groups(group_key PK, display_name, rule_note);          -- 同名归组 + 特殊规则注释
cards_name_group(card_id, group_key);

legality_snapshots(                                           -- 环境快照
  snapshot_id PK, format TEXT,            -- standard / open（开放字符串，兼容历史第三赛制）
  effective_from DATE, effective_to DATE NULL,
  allowed_marks JSON,                     -- ["G","H","I"]
  allowed_basic_energy_types JSON,        -- ["草","火","水","雷","超","斗","恶","钢"]；开放赛制含"妖"
  whitelist_cards JSON,                   -- [{name_full, note}]（按赛制独立）
  banned_cards JSON,                      -- [{name, ability_or_attack, note}]
  mark_overrides JSON,                    -- [{card_id, mark, note}] 卡级"视作"覆盖（天空之柱视作B）
  latest_text_overrides JSON,             -- 白名单旧卡 → 最新文本 card_id（历史快照冻结）
  source_url TEXT, created_at DATETIME);

errata(errata_id PK, card_id FK, effective_from DATE,
       corrected_text TEXT, notice_url TEXT);                 -- 不覆盖 text_raw

rules_documents(doc_id PK, title, version_label, effective_from,
                source_url, local_path, note);                -- 规则书/赛场规则/公告

scrape_runs(run_id PK, source, started_at, finished_at,
            card_count, ok_count, question_count, missing_count,
            lists_path, status, manifest_hash);               -- 三清单日志（FR-1.4）+ manifest

external_ids(card_id FK, system TEXT, external_id TEXT,
             PRIMARY KEY(card_id, system));                   -- Phase 2 跨语言对齐（v1.5）：
                                                              -- system ∈ {mik_en, tcgdex, pokemon_card_jp}

meta(key PK, value);                                          -- schema_version 等库级元信息（FR-6.1）
```

**索引**（服务 S1 检索场景）：`cards(name_full)`、`cards(set_id)`、`cards(regulation_mark)`、`cards(species)`、`cards(status)`、`cards(is_basic_energy)`、`cards(is_tera)`；`card_relations(related_card_id)`；`legality_snapshots(format, effective_from)`。

### 7.4 规模估算

简中至今全卡池（含多罕贵复刻、编号外卡、基本能量的全部印刷行——基本能量按全量印刷入库并以 `is_basic_energy` 标记）**实测 12,420 张行**（M1 对账，条目 setCode 去重口径；129 系列），standard（G/H/I + 白名单）合法子集**实测 5,320 张**、open 12,413 张（M2 `legal_at('2026-08-01')`）；纯文本形态下 SQLite 数据库与 JSONL 导出合计 <100MB，SQLite 无压力。

---

### 7.5 赛事卡组（Phase 2 扩展，v1.8 新增，FR-9）

```sql
tournaments(
  tournament_id  TEXT PRIMARY KEY,   -- {source}:{源侧id} 口径（mik: tournamentId；limitless: id；pcc: event_holding_id），防跨源碰撞（FR-9.6）
  source         TEXT NOT NULL,      -- mik_moe / limitless / limitless_site / pokemon_card_jp
  series_id      TEXT,               -- mik 系列 id（可空）
  name           TEXT NOT NULL,
  tier           TEXT,               -- city/advanced/super/master/cl/pjcs/regional…（开放词表 config/vocabularies/tournament_tiers.yml）
  tier_coef      REAL,               -- 物化自词表的 tier 系数（FR-9.6 事实完整性：SQL 消费方免读词表）
  division       TEXT,               -- master/senior/junior/无（开放词表）
  date           DATE,               -- 举办日
  location       TEXT,
  participant_count INTEGER,
  topcut_slots   INTEGER,            -- 淘汰赛名额（B 层 q0 = topcut_slots / participant_count 的分子；mik 源 = deck-static topcutTimes 最外档列向合计反推物化，v1.19）
  format         TEXT,               -- standard / open
  regulation_mark TEXT,              -- 赛制标记区间（GHI…）→ 直连合法性快照判定语境
  format_end     TEXT,               -- 截止系列（CSV10C）
  env            TEXT,               -- 赛制标记集合（GHI…）：赛事日期∩赛区旋转日历段推导，未命中 NULL（FR-9.1b，migration 008）
  is_qual        BOOLEAN,            -- 独立预选赛/资格赛场次，不含大赛内部预赛阶段（统计默认排除，--include-qual 放开）
  is_team        BOOLEAN,            -- 双卡组/团体赛制（统计默认排除，--include-team 放开）
  official_url   TEXT,               -- 官方公告链接（交叉核对）
  fetched_at     DATETIME);

decks(
  deck_id        TEXT PRIMARY KEY,   -- {source}:{源侧id} 口径；**卡组内容实体**（同一套 60 张清单全源一行：
                                     -- mik deckId 按内容去重，可被多名选手/多场赛事共用——v1.10 续实测订正）
  archetype_id   TEXT,               -- variantId / 自动归类 id（内容级：mik deck/detail 的 variant 字段）
  archetype_name TEXT,               -- 卡组归类名（沙奈朵…）
  deck_code      TEXT,               -- 小程序分享码（可空）
  mapping_status TEXT NOT NULL,      -- full(≥95%) / partial / unmapped（FR-9.1）
  mapped_ratio   REAL,
  source         TEXT NOT NULL,
  fetched_at     DATETIME);

deck_appearances(                    -- 一次真实出战；同 deck/tournament/rank 可有多条（统计"卡组数"的口径单元）
  appearance_id  TEXT NOT NULL PRIMARY KEY, -- 公开稳定 ID：tournament_id + appearance_key 确定性哈希（v1.39）
  appearance_key TEXT NOT NULL,        -- 内部源侧出战键，不进入 SDK
  deck_id        TEXT NOT NULL REFERENCES decks(deck_id),
  tournament_id  TEXT NOT NULL REFERENCES tournaments(tournament_id),
  rank           INTEGER NOT NULL,     -- 源名次原样保留，含未知的 -1，不伪造
  points         REAL,
  player_ref     TEXT,               -- 官方选手编号（pinCode；隐私最小化，不存昵称）
  record_wins    INTEGER,            -- A 层逐局战绩（Limitless standings 按 选手×赛事；可空 = 源无此数据）
  record_losses  INTEGER,
  record_ties    INTEGER,
  source         TEXT NOT NULL,
  fetched_at     DATETIME,
  UNIQUE(tournament_id, appearance_key));

deck_id_aliases(                     -- 旧 EN deck ID → canonical deck；只保查询别名，不保留重复实体（v1.39）
  old_deck_id    TEXT NOT NULL PRIMARY KEY,
  new_deck_id    TEXT NOT NULL REFERENCES decks(deck_id));

deck_cards(
  deck_id        TEXT NOT NULL REFERENCES decks(deck_id),
  card_id        TEXT REFERENCES cards(card_id),  -- 可空：映射不上不猜
  count          INTEGER NOT NULL,
  raw_name       TEXT NOT NULL,      -- 源侧原始卡名（保真）
  stat_scope     TEXT NOT NULL,      -- pokemon / supporter / stadium / other（派生过滤位，FR-9.3）
  PRIMARY KEY(deck_id, card_id, raw_name));

pairings(                            -- 逐桌对阵（v1.14，task 028；WR A 层与镜像剔除的事实源；v1.25 task 041 起经 v_pairing_players 视图被消费）
  tournament_id  TEXT NOT NULL REFERENCES tournaments(tournament_id),
  phase          INTEGER NOT NULL,   -- 1=瑞士轮 2=淘汰赛
  round          INTEGER NOT NULL,
  table_no       INTEGER NOT NULL,   -- 桌号（列名避 SQLite 关键字 table）
  player1        TEXT NOT NULL,      -- 源侧选手标识（limitless 用户名）
  player2        TEXT NOT NULL,
  winner         TEXT,               -- 胜者选手标识；NULL/空串=平局或未报（不猜）
  fetched_at     DATETIME,
  PRIMARY KEY(tournament_id, phase, round, table_no));

deck_card_misses(                    -- 映射缺口标识（v1.16，task 032；对内运维表，不导出）
  deck_id        TEXT NOT NULL REFERENCES decks(deck_id),
  raw_name       TEXT NOT NULL,      -- 源侧原始卡名（保真）
  raw_set        TEXT NOT NULL DEFAULT '',   -- 源侧 set 码（可缺归一 ''）
  raw_number     TEXT NOT NULL DEFAULT '',   -- 源侧编号（可缺归一 ''）
  resolved_name_en TEXT,             -- ptcd 定位出的规范英文名（ptcd_miss 时 NULL）
  miss_kind      TEXT NOT NULL,      -- no_cn_printing / ptcd_miss / ambiguous（预留；开放字符串）
  resolved_card_id TEXT REFERENCES cards(card_id),  -- NULL=未解；remap 命中回写
  first_seen_at  DATETIME,
  resolved_at    DATETIME,           -- NULL=未解
  PRIMARY KEY(deck_id, raw_name, raw_set, raw_number));
```

- **migration 014 结构回填（v1.39）**：重建 `deck_appearances` 时完整保留既有行；无法从旧复合行推定源侧身份时不猜，使用 `(deck_id,tournament_id,rank,player_ref,rowid)` 生成确定性 legacy `appearance_key`，并由 tournament 与该 key 生成 legacy `appearance_id` 作为过渡身份。后续 raw 驱动迁移按 FR-9.2 重算 canonical 身份、合并旧 EN 实体并写别名；结构迁移本身不扫描 raw、不重算 EN 哈希、不合并或删除出战。`deck_id_aliases.old_deck_id` 保留旧查询入口，`new_deck_id` 必须引用现存 canonical decks。

- **pairings 消费视图（v1.25，task 041，migration 013）**：`v_pairing_players` = pairings ⋈ deck_appearances 双侧关联（`tournament_id` 相同 ∧ `player_ref = player1/player2`），逐局解析双方 deck_id / archetype_name / 胜负。防御规则：同一 (tournament_id, player_ref) 多条 appearance → 该侧选手整侧剔除（不猜），剔除计数随 meta 回显。视图只封装连接、不含业务公式（v_stat_deck_cards 先例）。

- **映射缺口标识与可刷新（v1.16，task 032）**：双通道 ingest 对每个未解析条目同步幂等 upsert `deck_card_misses`；`backfill-misses` 以 DB 现存 NULL 行为锚去 raw 反查 set/number 做一次性回填（不重跑 ingest-limitless——已清除的窗口外残留 raw 仍在）。**可刷新性依据：映射是卡身份判定而非环境合法性判定，卡池增长只让 partial→full 单调升级、永不降级**——简中进 Mega 环境后 `remap-decks`（未解 miss 用当前卡池重跑映射链，命中回写 deck_cards[同 card_id 冲突合并张数]+重算 mapping_status，幂等）升级历史缺口；赛事 env 列保持历史事实不受刷新影响；SQLite 视图查询时计算，统计层免重建。task 031 将 remap 挂 L0 新卡入库后钩子。

- `tournaments.topcut_slots` 反推（v1.14）：pairings 落库后由 phase=2 去重选手数反推更新（limitless 源）。**mik 物化口径（v1.19，task 034）**：mik 无 pairings，topcut_slots = deck-static-by-tour raw 的 topcutTimes（五档累计：冠军/top2/top4/top8/top16）最外档列向合计，经校验链物化（已有值不覆盖；participant_count 空/0、is_team、static 缺失/空/全 0 → 维持 NULL 跳过；合计非单调、外档 > 人数、外档 ∉ {4,8,16,32} → question 不猜）；历史与增量共用 ingest-tourneys 尾部钩子 + `backfill-topcut [--fetch]`。无 pairings 且无 static 数据的源维持 NULL 不猜。**limitless_site 物化口径（v1.15）**：主站通道无 pairings，topcut_slots = SITE_CUT_LIMITS 截断后名次数直接落库（39 场全覆盖）。

- 物化视图（v1.10，FR-9.7）：`v_stat_deck_cards`（四表联查[deck_cards ⋈ decks ⋈ deck_appearances ⋈ tournaments] + 统计范围过滤 + group_key 预联，行粒度 = 出战条目 × 卡；migration 014 起携带 `appearance_id`）、`v_tournament_weights`（赛事静态权重件）随迁移落库、导出 DB 自带；视图只封装过滤与连接，业务公式只在 canonical SQL（`ptcgdb/stats/sql/`）。**basis 口径列（v1.14；v1.15 加 limitless_site→intl_aligned，migration 010）**：两视图加 basis 列（source→basis 映射：mik_moe→cn / limitless→intl_aligned / limitless_site→intl_aligned / pokemon_card_jp→jp），`--basis` 过滤与 meta 回显均以视图列为准，EN/JP 样本不与 CN 混同（FR-9.1a）。
- 派生统计（task 028+）：按 name_group × 赛事/时间窗聚合的使用率、名次加权分、top-cut 转化率；只消费 `stat_scope ∈ {pokemon, supporter, stadium}` 且 `mapping_status='full'` 的卡组（"卡组数" = 出战条目数，见 deck_appearances）。
- `deck_cards` 保真全量（60 张）落库——validate_deck 真值校验（task 026）与统计复用同一事实源；统计层的范围过滤只发生在聚合查询。

## 8. 架构与管线

```
┌──────────────┐   ┌──────────────┐   ┌──────────────────┐
│ tcg.mik.moe   │   │ 官方小程序    │   │ 赛制页/公告页/    │
│ (主源, D1=B)  │   │ (不可得, P2)  │   │ "特别的卡牌"外链  │
└──────┬───────┘   └──────┬───────┘   └──────┬───────────┘
       ▼                  ▼                  ▼
┌─────────────────────────────────────────────────┐
│ raw/  append-only 原始层（JSON/HTML + manifest）  │
└──────────────────────┬──────────────────────────┘
                       ▼
┌─────────────────────────────────────────────────┐
│ normalize/  Pydantic 校验 + 字段归一 + 派生计算    │
└──────────────────────┬──────────────────────────┘
                       ▼
┌─────────────────────────────────────────────────┐
│ SQLite（WAL）  draft → 校验 → active              │
│ migrations/ = PRAGMA user_version + 顺序 SQL     │
└──────┬───────────────────────────────┬──────────┘
       ▼                               ▼
┌──────────────┐              ┌─────────────────────┐
│ CLI (typer)  │              │ dist/ 导出（七件套）  │
└──────┬───────┘              │ manifest.json       │
       ▼                      │ cards/sets/         │
┌──────────────┐              │ relations.jsonl     │
│ ptcgdb.sdk   │              │ legality.json       │
│ open_db /    │              │ ptcg-cn.db (ro)     │
│ open_jsonl   │              │ checksums.sha256    │
└──────────────┘              │ schema.md           │
                              └─────────────────────┘
┌─────────────────────────────────────────────────┐
│ monitor/  每日 cron：总量探测 + 页面hash → 变更提案 │
└─────────────────────────────────────────────────┘
```

**技术栈**：Python 3.12；httpx（HTTP）+ tenacity（重试）；**Pydantic v2**（管线校验 + SDK 返回模型）；**SQLAlchemy 2**（持久层——持久层与校验层语义分离，不采用 SQLModel，避免与 Pydantic 版本耦合的已知问题）；schema 迁移 = `PRAGMA user_version` + 顺序 SQL 脚本（FR-6.4）；Typer（CLI）；pytest + 契约测试 + 双后端一致性测试；ruff；sqlite-utils（Ad-hoc 辅助，可选）。无外部服务依赖，全本地运行。

**目录结构**：

```
ptcg-cn-db/
├── pyproject.toml
├── ptcgdb/
│   ├── orm/             # SQLAlchemy 2 表定义（持久层）
│   ├── schemas/         # Pydantic 模型（校验层 + SDK 返回模型，frozen）
│   ├── scrapers/        # miniprogram.py / mikmoe.py / regulation.py
│   ├── normalize/       # 字段归一、能量符号、归组、进化链/太晶/能量派生
│   ├── validate/        # 对账与校验规则
│   ├── legal/           # 合法性引擎（快照判定、视作覆盖、同名计数）
│   ├── monitor/         # L0/L1 监控与提案生成
│   ├── export/          # 七件套导出 + checksums
│   ├── sdk/             # open_db / open_jsonl 双后端（FR-8）
│   ├── migrations/      # 顺序编号 SQL 迁移脚本
│   └── cli.py
├── data/
│   ├── raw/             # append-only 原始响应
│   ├── ptcg-cn.db
│   ├── snapshots/       # DB 版本快照
│   └── proposals/       # L1 变更提案
├── config/
│   ├── vocabularies/    # 属性/罕贵度/标签/owner 词表
│   ├── name_group_rules.yml
│   └── legality/        # 人工维护的快照 YAML
├── tests/
└── CHANGELOG.md         # 四段式：Added / Changed / Deprecated / Removed
```

---

## 9. 更新机制细则（对应 FR-5）

### 9.1 三级自动化

| 级 | 对象 | 流程 | 人工量 |
|---|---|---|---|
| L0 | 新卡 | 每日总量探测 → 增量抓取 → draft → 校验（含三清单归零）→ active | 每包 ~30 分钟确认 |
| L1 | 赛制 | 页面 hash 监控（赛制页 + 公告列表页 + **开放赛制"特别的卡牌"外链页**）→ 提案 YAML → **人工 review** → apply 新快照 | 每次 ~10 分钟 |
| L2 | 勘误/规则 | 人工 YAML → 导入 → 校验 | 每次 ~15 分钟 |

### 9.2 变更提案格式（L1 产物示例）

```yaml
proposal_id: 2026-09-16-standard-rotation
detected_at: 2026-09-16T08:00:00+08:00
source_url: https://www.pokemon.cn/tcg-rules-regulation
parsed:
  format: standard
  effective_from: 2026-09-16
  allowed_marks: [H, I, J]
  allowed_basic_energy_types: [草, 火, 水, 雷, 超, 斗, 恶, 钢]
  whitelist_added: [...]
  whitelist_removed: [...]
  banned_changes: []
  mark_override_changes: []        # 视作覆盖的增删（card_id 级）
raw_excerpt: <赛制页正文节选>
status: pending_review
```

### 9.3 规则文档版本化

规则书/赛场规则/规则调整公告 → `rules_documents` 表（版本标签、生效日、原文路径）。规则引擎（Phase 3+）按规则版本参数化。勘误经 `errata` 表按生效日叠加，`effective_text()` 统一解析优先级：**勘误（最新生效）> 最新印刷文本 > 原始 text_raw**。

### 9.4 失败与降级

- 主源（mik.moe）改版/停服 → 降级人工导入 / 寻求第二镜像；官方小程序接口有四层防护（M0 实测），不作为降级指望。解析器配**契约测试**（固定字段断言），静默失败视为事故。
- 数据冲突仲裁：官方源 > 社区镜像 > 人工录入；每条数据带 `source + fetched_at` 溯源。
- 新弹发售前预读官方商品页，提前扩充词表（罕贵度、rule_box_type、owner），避免新机制入库即校验失败（如 30周年庆典的 FUR 罕贵[^15^]）。

---

## 10. 验收标准（Phase 1a/1b/1c）

| # | 标准 | 度量 |
|---|---|---|
| A1 | 覆盖完整 | 当前快照覆盖系列入库，系列级对账（含 expected_secret_count）100% 通过；白名单逐卡核对无缺（数量随当前快照种子，分赛制核对）；standard/open 缺任一当前快照或无系列可对账即 FAIL，不得跳过假绿 |
| A2 | 字段正确 | 抽样 100 张与官方小程序卡面逐字段比对，字段级准确率 100%（text_raw 逐字一致） |
| A3 | 机制字段 | ex/特性/规则框/ACE SPEC/**owner（`config/vocabularies/owners.yml` 开放词表驱动，不写死组数）/V-UNION 部件**/进化链字段覆盖抽样 50 张特殊卡全部正确；**太晶：简中暂无样本（M1 全量实测未触发），样本出现后补验**；prize_cards 与官方规则一致（ex=2；TAG TEAM GX=3、V-UNION=3 用开放赛制样卡核对；**超级进化ex=3 为前瞻规则，简中发售后补验**） |
| A4 | 合法性引擎 | `legal_at('2026-08-01', standard)` 结果与赛制页逐卡一致；构造用例 ≥12 组全部通过（含：博士的研究跨插画、ACE SPEC、各 owner 前缀、**妖能量：standard 不合法 / open 合法**、**视作B 覆盖：天空之柱 CSM2D-339 合法而同名其他印刷不合法**、开放赛制 32 种白名单抽样）；standard/open 缺任一当前快照即 FAIL |
| A5 | 更新机制 | 模拟一次赛制页变更 → 提案生成 → apply → 新快照生效；旧快照可查询；历史快照 override 冻结验证 |
| A6 | 回滚 | 故意制造一次脏合入 → 一键回滚至上一版本，数据无损 |
| A7 | 导出契约 | dist/ 十四件套生成；`checksums.sha256` 校验通过；`manifest.json` 含双轨版本号；JSONL 可被下游脚本流式读取；导出异常记 FAIL 但不阻断 A8 |
| A8 | SDK 契约 | `open_db` 与 `open_jsonl` 双后端对同一查询集（含 `legal_at` / `effective_text`）返回一致结果（契约测试）；返回类型不暴露 ORM 对象；`schema_version` 可读；standard/open 缺任一当前快照即 FAIL |

**测试策略**：pytest 单测（归一/归组/合法性判定）+ 契约测试（解析器）+ **SDK 双后端一致性测试** + 黄金样本（20 张手工核对的卡牌 JSON 做回归基线，覆盖 ex/太晶/ACE SPEC/V-UNION/妖能量/视作覆盖卡各至少 1 张）。

---

## 11. 里程碑

| 里程碑 | 内容 | 预估 |
|---|---|---|
| M0 | D1 决策 + 主源接口可行性验证（抓包 1 个接口跑通） | 1 天 |
| M1 (1a) | schema + raw 层 + 首批全量入库 + 校验报告 | 3~4 天（主源走通时）；若 M0 否决小程序路线、改走 mik.moe 镜像为主源，+1~2 天 |
| M2 (1b) | 环境快照 + 合法性引擎 + 版本化/回滚 + 导出七件套 + SDK 基础 | 3~4 天 |
| M3 (1c) | L0/L1 监控管线 + 提案生成 + 通知 | 2 天 |
| M4 | 验收（A1~A8）+ 文档收尾 | 1 天 |
| M5 (P2) | 数据质量收口（先行部分）：derive 跨系列进化解析（技术债） | 1 天 |
| M6 (P2) | 跨语言映射 EN+JP：EN 桥提取 + TCGdex 接入/系列级对账 + JP 填充与官方抽样核对（v1.5，不做繁中） | 2~3 天 |
| M7 (P2) | 同名计数引擎 + 卡组校验器 SDK（`validate_deck` 双后端）+ 验收 | 2~3 天 |
| M8 (P2) | A2/A3 卡面人工比对（需用户在场，收尾做）+ Phase 2 收官文档 | 0.5~1 天 |
| M9 (P2 扩展，v1.8/v1.10/v1.13 拆分) | 赛事卡组管线 + 统计基建（FR-9）：**M9-1** CN mik 采集入库（task 027）→ **M9-2** 统计与查询层：迁移 004（三表 + 视图）+ canonical SQL + `stats` 子命令组 + `query` 只读 SQL + 导出三件套（task 029）→ **M9-3** EN Limitless 对齐窗口接入（task 028；FR-9.1a 筛选口径：官方系列赛 + Top Cut，卡级映射对齐简中环境）；JP 壳可选后置；统计范围 = 宝可梦/支援者/竞技场 | 3~4 天 |
| M10 (P2 扩展，v1.20) | JP 对齐二期：**M10-1** trainer 日文名表补强（task 036，卡级路线前置：TCGdex JA 重抓 + 挂接词表 + ACE SPEC 后缀剥离）→ **M10-2** JP 卡级管线（task 037，聚合站壳 + 官方 deck confirm 卡表，红线定向放宽 + 成本守卫；产出 basis=jp 卡级统计） | 4~6 天 |
| M11 (P3，v1.22/v1.24) | 效果粗粒度标签层：**M11-1** 词表定稿（task 038）→ **M11-2** 标注器全库首标（task 039）→ **M11-3** 抽检核销与管线收官（task 040：exclude 段级守卫 / 多命中桶审查 / L0 自动打标钩子 / 导出契约同步 / 99 张人工抽检） | 3~4 天 |
| M12 (P4，v1.25) | 统计深化与模拟基建（范围拍板 2026-08-23：模拟基建 + 统计深化、统计先行，sim 契约骨架深度）：**M12-1** pairings 消费层（task 041：镜像剔除实装 + matchup 对阵矩阵 + v_pairing_players）→ **M12-2** archetype 级统计（task 042：三指标 :granularity 参数）→ **M12-3** cards.parquet 导出 + sim 骨架契约 FR-10（task 043） | 3~4 天 |

---

## 12. 风险登记册

| 风险 | 概率 | 影响 | 缓解 |
|---|---|---|---|
| 小程序接口有签名/风控，抓包失败 | 中 | 高 | M0 先做可行性验证；降级 tcg.mik.moe 全量镜像（其数据同源自官方[^7^]） |
| 抓包小程序接口违反其服务条款 | — | — | **D1 已否决该路线（M0）**，风险不成立；若未来重估抓包路线，须重新显式权衡：仅只读抓取 + 严格限速，被限制即退回镜像路线 |
| 官网改版导致解析器失效 | 中 | 中 | 契约测试 + 告警；raw 层可重放 |
| 漏看勘误/赛制公告 | 低 | 高（污染模拟结论） | hash 监控（含"特别的卡牌"外链）+ 赛季日历全量对账双保险 |
| 数据字段与卡面不符（源站自身错误，有先例[^9^]） | 中 | 中 | 双源交叉校验 + 三清单日志 + A2 抽验 |
| 版权问题 | — | — | 卡面文本版权归宝可梦（上海）/TPC；**仅限本地研究与工具自用，数据库不公开分发**（本项目不采集卡图） |
| 简中套装结构与国际版不一致导致映射错位 | 高 | 低（Phase 2 才用） | 卡级桥字段逐卡对齐（mik 英文桥）天然免疫套装结构差异；external_ids + 置信度分档 + TCGdex 交叉校验 + 官方 JP 抽样核对 |
| 新弹引入简中首次出现的机制（30周年庆典：超级进化/FUR 罕贵/GX 复刻[^15^]） | 高 | 低 | schema 开放字符串 + 词表可追加；发售前预读商品页扩词表（9.4） |
| TCGdex 实装 zh-cn 卡级数据（已收录全部系列壳、set_id 与本库一致，卡级 0%——2026-08-01 实测）[^11^]，自建数据层价值下降 | 低 | 中 | 持续跟踪；届时可转为"消费 TCGdex + 自维护简中合法性/赛制差异层"——合法性引擎与 SDK 是本项目的差异化价值，不受影响 |

---

## 13. 附录 A：当前赛制白名单快照（官方赛制页，2026-09-16 版）[^1^]

**标准赛制标记**：G、H、I、J + **8 种**基本能量卡（草/火/水/雷/超/斗/恶/钢）。
**开放赛制**：太阳&月亮/剑&盾/朱&紫全系列 + 商品编号 30thC（带赛制标记）/30thDC/30th-P（建模为 allowed_marks 含 J，v1.34 拍板）+ 特典 + **9 种**基本能量（含妖）[^13^]。

**~~特典卡（18 种，30th-P）~~**：2026-09-16 版起移出白名单（30th-P 已带 J 标直接合法）。历史清单（2026-07-16 版）：妙蛙种子 001、小火龙 002、杰尼龟 003、菊草叶 004、火球鼠 005、小锯鳄 006、草苗龟 010、小火焰猴 011、波加曼 012、藤藤蛇 013、暖暖猪 014、水水獭 015、木木枭 019、火斑喵 020、球球海狮 021、敲音猴 022、炎兔儿 023、泪眼蜥 024（PROMO_xxx/30th-P）。

**过去系列卡牌（标准赛制 26 种 + 各种基本能量）**：宝可梦捕捉器、宝可梦交替、宝可装置3.0、宝可梦中心的姐姐、博士的研究、裁判、超级球、巢穴球、反击捕捉器、反击增幅器、粉碎之锤、改造之锤、高级球、活力头带、讲究腰带、精灵球、老大的指令、能量回收、能量输送、能量再利用、能量转移、朋友手册、伤药、神奇糖果、西餐厨师、学习装置、各种基本能量卡。

**过去系列卡牌（开放赛制 32 种）**：在标准 26 种基础上多出捕虫少年、离洞绳、谜之化石、模仿少女、能量签、千金小姐 共 6 种（2026-08-01 按赛制页正文逐名核定；种子文件 `config/legality/open-2026-07-16.yml` 为结构化事实来源）。

**特殊同名规则**：博士的研究、老大的指令 —— 不同人物/插画均视同名。

**赛制标记"视作"覆盖（已知先例）**：天空之柱（CSM2D 339/342）赛制标记视作 B[^13^]；完整清单以赛制页"特别的卡牌"外链为准。

**开放赛制禁卡表（同日版）**：玛夏多（特性：破罐破摔）、阿塞萝拉、全满药（按名称+特性/招式名匹配生效）。

## 14. 决策记录

- **D1 数据源路线**：✅ 已定（2026-08-01，M0/task 001）= **路线 B：tcg.mik.moe 为主源**。依据：官方小程序接口有 JWT 登录态 + 请求/响应 AES 加密 + 签名四层防护，还原需反编译 wxapkg，超出 M0 验证标准且有服务条款风险；mik.moe `/api/v3/card/*` 无鉴权明文 JSON、字段完整（含 effectId 归组、regulationLegal 交叉校验、英文映射等意外收获）。接口文档见 `docs/data-sources.md`。

（原 D2 存储位置已确定为项目内 `data/`，不再是待决策项。）

## 15. 参考来源

[^1^]: 宝可梦中国官网 · 赛制（更新日期 2026-07-16）：https://www.pokemon.cn/tcg-rules-regulation
[^2^]: 宝可梦卡牌简中首次禁牌公布（2023-05）：https://www.iyingdi.com/tz/post/5260892
[^3^]: 关于宝可梦卡牌赛制调整和规则调整的说明（2025-12-07）：https://www.pokemon.cn/tcg/other/19843.html
[^4^]: 简中PTCG更新解析（什么值得买，2026-07-01）：https://post.smzdm.com/p/axkge7z3
[^5^]: 宝可梦中国官网 · 集换式卡牌游戏产品页：https://www.pokemon.cn/category/tcg/product
[^6^]: 卡表公开！宝可梦卡牌官方小程序"宝可梦卡牌会员"（2026-03-10）：https://www.pokemon.cn/tcg/other/post_15.html
[^7^]: Cryst's Cards Database · 关于我们：https://tcg.mik.moe/about
[^8^]: 繁中训练家网站 · 赛制：https://asia.pokemon-card.com/tw/rules/regulation/
[^9^]: GitHub · type-null/PTCG-database（EN/JP/繁中爬虫，明确亚洲站不含简中）：https://github.com/type-null/PTCG-database
[^10^]: GitHub · PokemonTCG/pokemon-tcg-data：https://github.com/PokemonTCG/pokemon-tcg-data
[^11^]: GitHub · tcgdex/cards-database（10+ 语言、MIT；zh-cn 列入路线图）：https://github.com/tcgdex/cards-database
[^12^]: 神奇宝贝百科 · 赛制标记H的卡牌：https://wiki.52poke.com/wiki/Category:赛制标记H的卡牌
[^13^]: 宝可梦中国官网 · 2023-11-06 赛制公告（开放赛制 9 种基本能量含妖；"天空之柱"赛制标记视作 B）：https://www.pokemon.cn/tcg/other/2023110601.html
[^14^]: 宝可梦中国官网 · 2024-05-19 公告（太阳&月亮限定赛制）：https://www.pokemon.cn/tcg/other/17158.html
[^15^]: 神奇宝贝百科 · 30周年庆典（2026-09-16 全球同步，新罕贵度 FUR，历史卡复刻）：https://wiki.52poke.com/wiki/30%E5%91%A8%E5%B9%B4%E5%BA%86%E5%85%B8%EF%BC%88TCG%EF%BC%89
[^16^]: 神奇宝贝百科 · 朱&紫系列（简中太晶/古代未来/ACE SPEC/训练家宝可梦收录进度）：https://wiki.52poke.com/wiki/%E6%9C%B1%26%E7%B4%AB%E7%B3%BB%E5%88%97%EF%BC%88TCG%EF%BC%89
[^17^]: MTGJSON v5 Changelog（多形态导出、双轨版本化、checksums、四段式变更日志）：https://mtgjson.com/changelogs/mtgjson-v5/
[^18^]: TCGdex 开发者文档（REST/SDK/Query 构建器、静态数据与 API 同数据）：https://tcgdex.dev/
[^19^]: GitHub · axpendix/tcgone-engine-contrib（TCG ONE 效果 DSL 实现，静态数据与效果分离先例）：https://github.com/axpendix/tcgone-engine-contrib
[^20^]: GitHub · keeshii/ryuu-play（赛制 = 卡池集合 + 规则覆写的声明式建模）：https://github.com/keeshii/ryuu-play
