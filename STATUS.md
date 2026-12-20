# STATUS.md — 开发进展

> 开始工作前先读本文件。只记录当前状态、有效决策和未关闭事项；完整历史见 [2026-10-25 归档](docs/archive/STATUS-2026-10-25.md)，任务细节见 `tasks/done/` 与 `reports/`。
>
> 最近更新：2026-12-19（数据轮询日；task 082 于 2026-12-20 完工）；PRD v1.45；实时库 user_version=15 / schema_version=3.0.0。

## 当前状态

**task 082 DONE：统计池排除非标准赛制赛事（PRD v1.45）。** 12 月窗 19 场合格赛事混入 2 场 expanded（mik 城市赛开放赛制场次，全库 10 场第三赛季起；上游 regulation=Expanded 保真入库无错，缺口在 eligible 无 format 过滤）——六个 canonical SQL 与 engine.py 内联 eligible 统一 `format = 'standard'` 正向过滤（未知赛制不进池），v_tournament_weights 加 format 列（migration 015，jsonldb 同步）；dist 契约不动不升 schema major。TDD（golden T7 期望值不变 + 显式排除测试），全量 **1345 passed** + ruff 净；真实库升 user_version=15，12 月窗合格口径 19→17。

**task 081 DONE：文档摘要一致性检查。** 新增只读脚本 `tools/check_doc_consistency.py`，以 STATUS 当前数据为源核对 README/AGENTS 摘要数字，实时库与 dist 快照分口径；CI 在 PR 上拦截漂移。全量 **1344 passed** + ruff 净。

**task 080 DONE：manifest 记录级修订日志（PRD v1.44）。** 下游诉求：data_changes 行数差集对**就地内容修订**（卡文本订正、archetype 漂移，行数不变）不可见，校准包无法判断存量是否重算。导出边界在文件指纹之外对契约 JSONL 八件做记录级内容 diff（每文件主键 → blake2b-64 行哈希；deck_cards 同键冲突出现序后缀），manifest 增 `data_revisions`（变更文件 → {added, removed, changed, changed_ids, truncated}，changed_ids 截断 500；指纹未变/首发布 {}）——纯增量字段不升 schema major，data_version 指纹驱动语义不变。TDD 5 项新测试，全量 **1322 passed** + ruff 净；首次随下次 export 入包。

**task 077 DONE：修复 rollback 备份选择优先级反转（task 064 回归，生产级隐患）。** 11-13 轮询后验收首现 A6 FAIL：根因为 task 064（11-07 23:53 合入，当晚 23:17 验收的 36 分钟后）修同日 .10>.9 时把版本化备份标 0 / 临时备份（before-*/pre-*/base）标 1，`max()` 下任何临时备份恒胜，与注释声明的「版本化优先」相反；064 单测只覆盖纯版本化排序故漏网。生产 `data/versions/` 混档，彼时 `legal rollback` 会选中 8 月 2 日 pre-task019 旧库（15MB）——**回滚即毁库风险随本修复消除**。修复 = `_key` 优先级对调（版本化 1 / 临时 0 按名兜底），补混合目录 + 纯临时目录回归测试 2 项；1317 全量绿 + ruff 净，复跑 accept A1/A4–A8 全 PASS（A6 正确选中 v20261113.1 复原）。

**task 071 DONE：对齐窗九池 36 格 n 盘点（只读；`tools/census_alignment_cells.py` + `reports/alignment-cells-census-20261108.md`）。** 口径逐行对齐下游 `t105_aligned_recheck.py`：池内总对局 1,492、n≥20 仅 8/36 格、n≥100 仅 4/36 格 → **哨兵将落 WAIT**（RUN 门 18 格）；用户预期「10–15 格 n≥100」未达。漏斗定位根因：窗内 intl_aligned master 组 45,999 行中 **59% 双侧不在九池**（Basic Box / Dhelmise / Slowking / Mega Excadrill 等国际线上主流构筑）——真实侧 meta 与 CN WUR 九池错位，数据侧供给/映射/视图均已齐（task 070），提功效只能下游扩判定池（下游拍板项，不在本仓）。**task 073 触发条件判定：跳过**——瓶颈在判定池口径而非卡级映射（哨兵输入本就是 archetype_name）。

**task 072 DONE：六系列 cardsNum 缩水核查清偿。** 逐系列实测 delta == deprecated 计数全中（CS5.5C/CSV1C/CSV3C/CSV5C/CSV7C/CSVH5C = 1/2/1/1/2/1，合计 8 = 09-19 拍板 deprecated 的 8 条下架双重列示；active == upstream 全中，全库无其他 shrunk）→ 备份后修正 6 行 `sets.expected_count` 对齐上游去重值——**L0 suspicious 6 项清零**（此前每轮恒报），六系列 validate 十规则全过。dist sets.jsonl 的 expected_count 随下次导出入包（按边界本轮不重建）。

**task 069 DONE：对齐窗 pairings 常规轮询（PRD v1.41）。** GHIJ 收割窗（2026-09-16 起滚动）挂进 `monitor tourneys` limitless 通道——新发布的官方档赛事 pairings 自动收编，不再受 API 按场次衰减丢失；HTTP 404 全通道改确定性缺失语义（不重试不计熔断）。同日 task 063 采集韧性收官（429 退避、熔断冷却、raw 原子写、swiss 同秒快照、ingest-tourneys 底线守卫）。062/067/068 此前已 DONE（赛事身份统一、数据版本治理、GHIJ pairings 1,063 行 A1 交付）；**065 DONE——第二轮 review 技术债 059–065 全部清偿收官**；pytest 弃用警告清零。队列清空，回到运维/轮询节奏。**

**task 076 DONE：监控 nameEn 桥探测（PRD v1.43）。** mik 英文桥滞后发布且不改 cardsNum 致 L0 增量探测天然不可见——`config/bridge_pending.yml`（初始 CSV10.5C/10.6C）+ `ptcgdb/monitor/bridge.py` 落地：L0 非 dry-run 每轮强刷挂账系列详情比对上游 nameEn 覆盖 vs 库内 name_en，发布 → `bridge` 事件 + 通知 + CLI 回显；**探测不自动清偿**，runbook 手动（scrape→ingest→validate→activate→remap，英勇手镯等 misses 自动清偿）；单系列异常隔离、dry-run 零额外请求承诺不破。1315 全量绿 + ruff 净。

**当前数据（2026-12-19，本轮轮询后）**：

- 卡牌实时库：**140 系列，13,690 行**（13,682 active + 8 deprecated；12-19 SVP 578→583、30thP 34→40 已激活）。
- 赛事实时库（2026-12-19 轮询后）：1,294 tournaments / 86,447 decks / 122,632 appearances / 2,465,030 deck_cards / 210,480 pairings；本轮 mik 净增 +59 场新赛事（新抓 1,984 raw，以城市赛与已收编赛事的迟到卡组表为主）；limitless accepted=228（fetched=2）；limitless_site 索引页刷新（fetched=10）无窗口内新赛事。mapping_status full 72,221 / partial 14,226（全部卡组已评级）；未清偿 misses 65,334（remap 本轮 resolved=0，≈ deck_cards NULL 65,236，96%+ 为 limitless 源 Mega 时代无简中印刷预期缺口）。
- 合法性：4 份快照，standard 当前 G/H/I/J。真实验收 A1/A4–A8 全 PASS，见 `reports/acceptance-20261121.md`。
- dist schema 3.0.0：**v20261219.6 / data_version=6**，赛事快照 1,294 场 / 86,447 套卡组 / 122,632 条出战 / 210,480 桌；十四件套计数与实时 SQL 全对平；`data_revisions`——cards.jsonl added=11（SVP +5、30thP +6）/ changed=1，tournaments added=84、decks added=5,380（diff 基准为上个导出 v20261121.5）。
- **3710 口径**：第 1 页 64 队忠实入库 351 行出战（raw rank 全 -1 保真；共用卡组 `mik_moe:688431` 两队各一条独立 rank=-1 出战）；整场 108 队——**task 075 确证补抓不可行（2026-11-08）**：mik v3 已删除该赛事（rank page-2 实探 code=400「该赛事不存在」，秋季场预赛改号 3754/正赛 3734），第 2 页 44 队永久不可恢复，3710 以 top64 为最终状态；3754 随常规轮询自然收编。
- **mik 源**：2026-10-31 停摆结论已于 11-07 翻案——v3 卡牌/赛事 API 全部恢复，按原管线正常轮询（详见「当前运维与技术债」首条）；areazero 新域维持不采集政策。
- 测试基线：**1345 passed**（task 082 后）、ruff 全净。

## 当前任务队列

| 任务 | 状态 | 范围 |
|---|---|---|
| 082 | DONE | 统计池排除非标准赛制赛事（PRD v1.45）：eligible 统一 format='standard'，migration 015 视图加 format 列，真实库 user_version=15 |
| 081 | DONE | 文档摘要一致性检查：STATUS 为源核对 README/AGENTS 实时库与 dist 快照数字，CI 拦截漂移 |
| 080 | DONE | manifest 记录级修订日志（PRD v1.44）：data_revisions 记录级 diff 补 data_changes 行数差集的就地修订盲区，TDD 5 项，1322 全绿 |
| 079 | DONE | .scratch 治理：删 31 个历史整库备份（4.2GB）+ 站方 cookie 残留，.gitignore 收口整体忽略；目录结构遵循 PRD §8 无需重组 |
| 078 | DONE | 运维残渣清理：accept-work 5.1GB 验收副本清空、versions 清退 supersede 临时备份 431MB（保留 before-task070 为最新 DR 点）、STATUS 3710 表述对齐 075 |
| 077 | DONE | 修复 rollback 备份选择优先级反转（064 回归）：版本化备份优先于临时备份，补混合目录回归测试；生产 legal rollback 毁库隐患消除 |
| 061 | DONE | JP 自愈与 Brave Bangle/CBB/isQual 外部事实核销 |
| 062 | DONE | 赛事身份统一：appearance 身份、EN 旧实体合并、3710 修复、dist 3.0.0 |
| 067 | DONE | 数据版本治理：manifest data_version 单调递增 + data_changes 差集（PRD v1.40） |
| 068 | 部分落地 | A1 已交付（GHIJ pairings 1,063 行入 dist，data_version 2）；online_open 2026 放宽与 mik 侧待后续拍板 |
| 069 | DONE | 对齐窗 pairings 常规轮询：GHIJ 收割窗挂 monitor（PRD v1.41）、404 确定性缺失语义、ingest 多窗守卫 |
| 070 | DONE | GHIJ 窗非官方档 pairings 收编：online_open 扩窗至 2026-11-08（PRD v1.42），accepted=225，pairings +66,163 |
| 071 | DONE | 对齐窗九池 36 格 n 盘点：池内 1,492 局、n≥100 仅 4 格 → 哨兵 WAIT；根因 = 国际 meta 与 CN 九池错位（下游口径项）；073 判定跳过 |
| 072 | DONE | 六系列 cardsNum 缩水清偿：delta==deprecated 8 条全中，expected_count 对齐上游，L0 suspicious 清零 |
| 074 | DONE | 核销 30th-P 白名单 needs_manual 提案：J 标快照已覆盖，status 置 superseded |
| 075 | DONE（供给性阻塞确证） | 3710 第 2 页不可补：mik v3 已删除该赛事（预赛改号 3754），top64 为最终状态 |
| 076 | DONE | 监控 nameEn 桥探测（PRD v1.43）：bridge_pending.yml + bridge.py 挂 L0，发布即事件，清偿 runbook 手动 |
| 063 | DONE | 采集与 raw 层韧性：429 退避、熔断冷却恢复、raw 原子写、swiss 同秒快照、清单页 24h TTL、ingest-tourneys CLI 底线守卫 |
| 064 | DONE | 统计/合法性/SDK 契约：九项 P2 清偿（参数校验、meta 契约、GBK、jsonldb 流式+索引、双后端 outerjoin、caliber、rollback、deprecated、勘误口径） |
| 065 | DONE | 归一/映射/校验/运维收尾：P2 全部清偿收官，弃用警告清零（059–065 技术债批次完结） |

061–065 共用设计：`docs/superpowers/specs/2026-10-25-技术债分批清偿-design.md`；067/068 任务档已建于 `tasks/`。task 048 官方 Q&A 因无可用供给已于 10-25 删除，不再安排专项或历史回扫。

### task 062 运维教训

- `ingest-tourneys` 直连 CLI **不带 `--date-from` 时无收集底线守卫**（底线只在 monitor 编排路径自动注入）：2026-11-04 误将全量历史 mik raw（含 2,880 场退赛前赛事）入库，从备份还原后重跑收口。**已于 task 063 结构性清偿**：直连 CLI 无 `--date-from` 时拒绝入库（退 2），显式 `--allow-full-history` 可全量重放，monitor 路径不受影响。
- migration 014 性能：1.9M 行规模下相关子查询/OR join 会退化为小时级全表扫描，事务内临时索引 + 预聚合表是既定解法（详见 `tasks/done/062`）。

## 入口

| 内容 | 位置 |
|---|---|
| 权威设计 | `docs/简中PTCG卡牌数据库_PRD与技术方案.md`（v1.44） |
| 工程约定 | `AGENTS.md` |
| 任务队列与规范 | `tasks/`、`tasks/README.md`、`tasks/done/` |
| 数据源 | `docs/data-sources.md` |
| 代码 | `ptcgdb/`（结构见 AGENTS 与 PRD 第 8 章） |
| 实时数据 | `data/ptcg-cn.db`、`data/raw/`（raw append-only） |
| 导出快照 | `dist/`、`dist/manifest.json`（gitignore） |
| 历史与证据 | `docs/archive/STATUS-2026-10-25.md`、`reports/` |

## 里程碑

M0–M12 均已完成：

- **M0–M4 / Phase 1**：主源选型、卡牌库、合法性快照与回滚、导出/SDK、L0/L1/L2 更新机制、A1–A8 验收。
- **M5–M10 / Phase 2**：进化解析、EN/JP 映射、同名计数与卡组校验、人工比对、CN/EN/JP 赛事管线和可复算统计。
- **M11 / Phase 3**：29 意图标签 + 3 机制 flag、段级/句级标注、人工抽检与 L0 自动打标。
- **M12 / Phase 4**：镜像剔除、matchup、archetype 粒度、cards.parquet 和模拟数据契约。

当前处于运营维护与技术债清偿阶段；下游对战模拟引擎不属于本仓库实现范围。

## 当前有效决策

- 主源为 tcg.mik.moe；不采集卡图、不公开分发数据库。CN 以 2026-07-16 为收集起点，历史 raw 可保留但 ingest 受底线守卫。
- `text_raw` 逐字保真；raw append-only；合法性由版本化快照动态判定；主库对下游只读，模拟结果独立落库。
- EN/JP 样本按 `basis` 与 CN 隔离；统计只消费约定范围和 full 卡组；canonical SQL 是指标公式单一事实源。
- EN 在线公开赛只收 pre-Mega 对齐段、≥64 人、非休闲场；mik swiss 只是积分榜快照，仅 raw 留存，不入 pairings。
- 下架的 8 条重复列示置 deprecated 不删行；无 list/索引条目的 EN 赛事拒收入库，防止窗口外幽灵赛事吃回。
- open 2026-09-16 商品条款以 allowed_marks +J 建模，MP-001 偏差留痕。
- 监控轮询由用户手动启动，不设置定时任务。

历史拍板及日期见归档和对应任务档，不在正文重复展开。

## 当前运维与技术债

- **mik v3 API 恢复（2026-11-07 轮询发现）**：10-31 停摆的只是路由/旧 v1 路径（areazero 与 v1 仍 404），**v3 卡牌/赛事 API 已全部恢复可用**（card product-list POST 200 实测；tournament series-list 参数校验 400 = 端点存活）。卡牌侧已正常 L0 全链；赛事侧 `monitor tourneys --source mik` 断点续传正常（1591 新 raw）。此前的政策评估结论仅对 areazero 新域有效，mik 原域按原管线继续。
- **~~Brave Bangle / 英勇手镯~~（2026-11-21 已清偿）**：mik 于本轮补发 CSV10.5C/10.6C 英文桥（nameEn），L0 桥探测（task 076）如期捕获 → runbook 手动清偿：force 重抓两系列 → ingest → validate（十规则全过）→ activate → remap-decks。WHT-80→英勇手镯链路贯通（Brave Bangle→CSV10.6C-082 [ptcd+unique]），两系列 active name_en 174/174 零空缺；Hilda→CSV10.6C-085、Prism Energy→CSV10.5C-086 等新卡同步解挂。remap 全量 attempted=83,300 / resolved=17,966 / decks_affected=15,044。`bridge_pending.yml` 两系列可摘除（下轮 L0 确认零挂账后清理）。另：CSV10.5C/10.6C 的 174 编号外 BWR 罕贵度已入词表（莱希拉姆ex ×2）。
- **CBB 卡面分母（外部证据阻塞）**：CBB1C/CBB2C 仍有实测包冲突，mik 是不同编号多列示而非同号重复；保持只显分子，需新卡面锚或权威逐包清单。isQual 疑点已由 task 061 关闭。
- **deck_card_misses**：多数为 Mega 时代无简中印刷的预期缺口；简中卡池扩展后通过 remap-decks 刷新，不为提高 full 率猜映射。
- **采集瞬断**：22.4 小时回补曾因连续 5 次失败熔断，探源为瞬时网络问题——task 063 已清偿：熔断冷却 60s 半开探测（成功闭合/失败重开），429 统一有限退避，raw 原子写。
- **needs_manual 提案**：~~`data/proposals/20260919_manual-2026-09-19.yaml`（阵营对抗赛奖励规则）仍待人工核销~~ **task 074 已核销（2026-11-08）**：30thP 34 张全 J 标已被 standard-2026-09-16 按标记直接合法覆盖，白名单无需添加，提案 status 置 superseded 留痕。
- **TCGdex 简中卡级供给**：外部观察项，卡级仍为 0%，不是本地阻塞。
- 第二轮 review 的其余 P2 由 063–065 分批清偿，原始清单见 `reports/code-review-tracker-20261005.md`。

## 近期记录

- **2026-12-19 轮询（四通道全绿，卡牌净增 +11）**：L0 收 SVP 578→583、30thP 34→40 激活（blocked=0，remap resolved=0）；mik 一次通过（新抓 1,984 raw，skipped=290,925，blocked=0）；limitless accepted=228 / fetched=2，无窗口内新赛事；site 索引页刷新（fetched=10）无窗口内新赛事，四通道 blocked 全 0。全库净增 +59 tournaments / +1,764 decks / +2,647 appearances / +52,660 deck_cards / pairings +0（1,294 / 86,447 / 122,632 / 2,465,030 / 210,480）；mapping full 72,221 / partial 14,226。L0 有卡变动，重导 dist v20261219.6（data_version=6）。
- **2026-12-06 轮询（全绿零净增）**：L0 无卡变动（activated=[] / blocked=0，bridge_pending 已清空无探测对象）；mik 一次通过（skipped=290,237 全部已有 raw，无新抓）；limitless accepted=225 / fetched=1，无窗口内新赛事；site 索引页刷新（fetched=10）无窗口内新赛事，三通道 blocked 全 0。全库计数与 12-05 持平：1,235 tournaments / 84,683 decks / 119,985 appearances / 2,412,370 deck_cards / 210,480 pairings；mapping full 70,457 / partial 14,226。L0 无卡变动，按边界本轮不重导 dist。
- **2026-12-05 轮询**：L0 无卡变动（activated=[] / blocked=0，bridge_pending 已清空无探测对象）；mik 首轮熔断中止（产物落盘），串行重跑一次通过（新抓 1,973 raw）；limitless accepted=228、site 索引页刷新无窗口内新赛事，blocked 全 0。全库净增 +8 tournaments / +1,862 decks / +2,650 appearances / +55,605 deck_cards / pairings +0（1,235 / 84,683 / 119,985 / 2,412,370 / 210,480）。L0 无卡变动，按边界本轮不重导 dist。
- **2026-11-29 城市赛选手数回填（下游 BattleFrontier 快照阻塞清偿）**：17 场第五赛季城市赛（11-15/11-21/11-22）入库时赛事进行中，detail raw participantCount=0 且 mik 通道断点续传不刷新已有 detail → static_weight 空、进不了合格快照。处置：备份（versions/ptcg-cn-before-participant-backfill-20261129105506.db）→ 按 backfill-topcut 同款模式 force 重抓 17 场 detail（官方 participantCount 64–155，status 全 ended）→ ingest-tourneys 回写 → 视图 static_weight 17/17 非空且全部满足合格口径（master/is_qual=0/is_team=0/basis=cn）。**3817 清退**：与 3824 同名同日的空预告重复（0 出场 0 对阵），mik API 实测 code=400「该赛事不存在」、11-27 最新系列 list raw 已不含 → 按 task 058 幽灵赛事先例删行（删前核零引用，备份可回滚），tournaments 1228→1227。运维教训：mik 通道对「入库时进行中」的赛事不刷新 detail，进行中→结束的 participantCount 0→N 需要定向 force 重抓（本轮脚本 .scratch/backfill_participant_20261129.py）。
- **2026-11-28 轮询（site 通道恢复，全绿收官）**：limitlesstcg.com 域可达性恢复，site 通道断点续跑一次通过（fetched=10 索引页刷新，无窗口内新赛事，11-27 熔断事项关闭）；L0 无卡变动；三通道全量轮询 blocked 全 0、mik 无新 raw（昨日已收齐）。全库计数与 11-27 持平：1,228 tournaments / 82,821 decks / 117,335 appearances / 2,356,765 deck_cards / 210,480 pairings。
- **2026-11-27 轮询（site 通道网络阻塞待续跑）**：L0 无卡变动（activated=[] / blocked=0，英文桥挂账已清空无探测对象）；mik + limitless 双通道完成（blocked 全 0），全库净增 +18 tournaments / +1,754 decks / +2,226 appearances / +51,963 deck_cards / pairings +0（1,228 / 82,821 / 117,335 / 2,356,765 / 210,480）。limitless_site 通道两轮均熔断中止：limitlesstcg.com 全域 TCP 不可达（SSL 握手超时 → 连接超时，本机其余网络正常，11-21 轮询时该域可达，判为瞬断/路由级问题）；已抓 6 张索引页 raw 落盘可断点续传，待网络恢复后 `monitor tourneys --source limitless_site` 续跑。
- **2026-11-21 轮询 + 英文桥清偿（task 076 探测首实战）**：L0 捕获 CSV10.5C/10.6C 英文桥发布事件 → runbook 清偿全链绿（scrape 174+174 force → ingest → validate 十规则 0 failure → activate → remap），WHT-80→英勇手镯贯通，两系列 name_en 零空缺；赛事三通道 mik +68 场（其中未完赛场次 rank 400 确定性缺失，下轮自动补）/ limitless 双通道 / site +10 场，blocked 全 0。dist 重导 v20261121.5（data_version=5），data_revisions 首实战精确命中 348 行就地修订；1322 测试全绿 + accept A1/A4–A8 全 PASS（`reports/acceptance-20261121.md`）。**运维教训：monitor 各通道严禁并行**——本轮并行跑 `monitor tourneys`（all）与 `--source mik` 导致 mik 双进程互踩（Windows 文件锁 PermissionError）+ SQLite 写锁 + 服务端连接拒止连撞两次熔断；串行重跑全部一次通过。
- **2026-11-13 task 079 完成**：目录整理评估结论——结构遵循 PRD §8 无需重组；.scratch 治理：删 31 个历史整库备份副本（4.2GB，与 data/versions 职能重复，DR 点不受影响）+ 站方 cookie 残留 pcl-cookies.txt，.gitignore 零散 pattern 收口为 .scratch/ 整体忽略（本地暂存永不入库）。scratch 4.2GB→9.3MB，git status 噪音清零；依赖检查先行（tests/ptcgdb 仅注释出处引用）。
- **2026-11-13 task 078 完成**：运维残渣清理——accept-work 5.1GB 验收副本清空；data/versions 清退被 supersede 的 pre-task019/pre014 临时备份 431MB（**保留 before-task070**：查清单时发现它是 versions 里最新整库 DR 点，版本化链止于 9 月）；STATUS 3710「扩全场需拍板」对齐 075 最终态。烟测 integrity ok + 计数一致。同日复盘技术债：10-05 台账遗留项全部确认清偿，代码债清零，剩余均为外部等待/拍板类。
- **2026-11-13 task 077 完成**：修复 rollback 备份选择优先级反转（task 064 回归）——`_key` 版本化/临时优先级对调，补混合目录 + 纯临时目录回归测试 2 项；1317 全量绿 + ruff 净，复跑 accept A1/A4–A8 全 PASS。根因详见任务档；生产 `data/versions/` 混档下 `legal rollback` 误选 8 月旧库的风险随之消除。
- **2026-11-15 task 080 完成**：manifest 记录级修订日志（PRD v1.44）——`data_revisions` 记录级 diff（八件契约 JSONL 主键 → 行哈希）补 `data_changes` 行数差集对就地修订（卡文本订正/archetype 漂移）不可见的缺口，下游凭 changed_ids 判断存量包重算；TDD 5 项，1322 全量绿 + ruff 净。同日轮询：mik 国内 +30 赛事/+1,484 卡组（城市赛第五赛季当日 17 场 2,248 卡表），limitless 双通道无新事项；下游三项评估关闭两项（CSM1DC-176 本仓 raw 谱系自始正确、GHIJ pairings 供给系本仓 task 069/070 修复）。
- **2026-11-15 轮询（重点补国内卡表）**：mik 通道净增 +30 tournaments / +1,484 decks / +1,800 appearances / +43,809 deck_cards（blocked=0），近期 33 场国内赛入库——11-08×3 / 11-14×13 / **11-15 城市赛第五赛季当日 17 场**（3769–3792 各店铺场次，2,248 套卡表）；limitless api 与 site 通道均无新事项；L0 无卡变动、英文桥 CSV10.5C/10.6C 仍未发布。注：首轮 mik 监控撞 300s 超时被杀（抓取中段，raw 原子写无损），不限时续跑完成（新抓 1,197 raw）。
- **2026-11-13 轮询**：l0 收 SVP 560→578 激活（data_version v20261113.1），英文桥 CSV10.5C/10.6C 上游仍未发布；赛事三通道净增 +4 tournaments（limitless）/ +1,026 decks / +1,188 appearances / +27,554 deck_cards / +2,289 pairings，blocked 全 0；mik 新卡组为已收编赛事的迟到卡组表，site 通道无新事项。
- **2026-11-08 goal 批次二收官（074/075/076）**：074 核销 30th-P 白名单提案；075 确证 3710 第 2 页供给性阻塞（mik v3 删赛事，top64 为最终状态）；076 英文桥挂账探测（PRD v1.43）落地。总报告 `reports/goal-batch2-20261108.md`，1315 测试全绿 + ruff 净。
- **2026-11-08 task 076 完成**：英文桥挂账探测（PRD v1.43）——bridge_pending.yml + bridge.py 挂 L0 非 dry-run 每轮，发布即 bridge 事件 + 通知；探测不自动清偿（runbook：scrape→ingest→validate→activate→remap）；1315 测试全绿 + ruff 净。同日 074 核销 30th-P 白名单提案、075 确证 3710 第 2 页供给性阻塞（mik v3 删赛事）。
- **2026-11-08 task 075 完成（供给性阻塞确证）**：3710 第 2 页补抓不可行——mik v3 已删除该赛事（实探 1 请求 code=400；秋季场预赛改号 3754、正赛 3734），44 队永久不可恢复，3710 以 top64（64 队 351 行）为最终状态。零库改动。
- **2026-11-08 task 074 完成**：needs_manual 提案（30th-P 白名单）核销——30thP 34 张全 J 标已被 standard-2026-09-16 直接合法覆盖，status 置 superseded 留痕。观察项：`apply_snapshot` 不校验提案 status（effective_from 守卫兜底，低危）。
- **2026-11-08 goal 批次收官（071/072/073 + 监控核查）**：071 对齐窗九池 36 格 n 盘点 → 哨兵 WAIT（池内 1,492 局、n≥100 仅 4 格，根因 = 国际线上 meta 与 CN 九池错位，提功效需下游扩判定池）；072 六系列 cardsNum 缩水清偿（expected_count 对齐上游，L0 suspicious 清零）；073 条件判定跳过；只读监控核查正常（l0 dry-run 空报 / tourneys 计划面双轮齐）。总报告 `reports/goal-batch-20261108.md`，1304 测试全绿 + ruff 净。
- **2026-11-08 task 071 完成**：对齐窗九池 36 格 n 盘点（只读）——池内 1,492 局、n≥20 仅 8 格、n≥100 仅 4 格 → 哨兵 WAIT；根因 = 国际线上 meta 与 CN 九池错位（窗内 59% 对局双侧不在池），提功效需下游扩判定池。073 判定跳过（瓶颈非卡级映射）。1304 测试全绿 + ruff 净。
- **2026-11-07 晚 · 供给实证更正（重要）**：昨日「API pairings 按场次发布且会衰减、185 场无供给」结论**系探测主机错误**（limitlessapi.com 为非官方镜像）——真实 API play.limitlesstcg.com 实测：2025 年场次 >1 年仍全量（4,701 行）、GHIJ 窗内离线 ≥64 人赛事抽样 8/8 全部有 pairings（220–556 行/场）。**185 场的供给真实存在**，闸门是分类口径（v1.35 online_open date_range 止 2025-08-31 + 官方档名称正则）。放宽拍板待用户确认（task 070 预研），mik CN 对局与 JP pairings 供给仍无。
- **2026-11-07 task 069 完成**：GHIJ 收割窗挂 monitor（PRD v1.41）+ 404 确定性缺失语义全通道落地 + ingest 多窗守卫；1276 测试全绿。详见任务档与 CHANGELOG。
- **2026-11-07 task 063 完成**：429 有限退避、熔断冷却半开探测、raw 原子写、swiss 同秒快照、Limitless 清单页 24h TTL、ingest-tourneys CLI 底线守卫（062 运维教训结构性清偿）。
- **2026-11-07 轮询**：mik v3 API 恢复（旧结论翻案——停摆的只是路由/v1），三新系列收编（140 系列 / 13,653 active）+ mik 赛事续传 32 场；limitless 尾窗无新事件。
- **2026-11-06 task 068 A1 交付**：GHIJ pairings 1,063 行入库（4 场 SEASAC，MAX(date) 2026-10-16），data_version 1→2 首实战。
- **2026-10-31 轮询中止**：L0 探测发现 tcg.mik.moe 302 迁移至 areazero.gg 且旧 API 失效；按站方降级公告与 AI 访问政策暂停 mik 侧采集，EN/JP 本轮未跑。详见「当前运维与技术债」首条（11-07 已翻案：v3 恢复）。
- **2026-10-25 task 059 完成**：新增 search/get CLI，修复验收覆盖、快照缺失判定、owner 词表和导出异常隔离；1190 测试全绿，真实 A1–A8 全 PASS。
- **2026-10-25 嗨皮组合 L0**：active 12,908→13,057，sets 133→137；dist 重导 v20261025.1。
- **2026-10-25 赛事轮询**：EN 完成；mik 3710 冲突中止，列 task 062；task 060 已按当前部分入库状态重导 dist，修复后仍需重放。
- **2026-10-25 task 060 完成**：PRD v1.38，迁移事务、原子导出、parquet 契约与 schema 2.0.0 落地；1198 测试全绿。
- **2026-10-25 task 061 完成**：JP 非 60 异常归零且重放幂等；英勇手镯待 2026-11-06 正式供给，CBB 不播种，isQual 疑点关闭。
- **2026-10-25 task 048 删除**：官方 Q&A 无可得供给，不再保留空任务。
- **2026-10-17 task 058**：55/55 mik 系列 raw 回补收官，清退 3 场幽灵赛事并修复窗口守卫；细节见归档。
