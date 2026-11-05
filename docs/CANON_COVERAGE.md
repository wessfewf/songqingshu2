# 原著核验协议 v2

仅适用wessfewf/songqingshu2。原著＝金庸《倚天屠龙记》；原书＝旧宋青书同人。本协议修复v1的旧研究漏接、八类空泛填表及跨项目事实混入，不批准剧情或归档。

## 1. 资料、核验与采用分开

作者此前提供的S01全文八包已经找回；八包哈希与原清单相符，重组结果与S01原哈希一致。完整性验证不等于本轮逐字读完全书，出版版次仍未认证。见 [资料入口](../project/01_原著核验.md) 与 [机器索引](../project/canon-source-index.json)。

sources保存文本身份、可用性、版次状态和各包范围；research_assets保存已迁原著案例、研究方法和待映射历史资产。只有evidence的具体条目可被回执引用。材料存在、历史已核、本轮读过、作者采用是不同状态。

不设全书已核的放行开关。沿用S01且无已知版本争点用source_text_only；声称特定出版版独有事实用edition_specific，相关源须已认证。已知异文影响关键结果时登记阻断，不能靠改策略字段绕过。

## 2. 证据字段

每条记录id、event、claim、source_id、locator、statement_type、verification、provenance、limits；跨事件复用需明确applicable_events。

- locator含asset_id、start、end、asset_sha256；段号对应实际资产。跨包判断拆为多条，网页P号不能冒充S01。
- statement_type为narration（叙述所见）、character_statement（谁声称什么）或interpretation（分析推断），不作可信度评级。
- verification为direct_checked、historical_reused或pending。充分可追溯的旧核对可在原范围复用；出现新矛盾、条件变动时补核，不伪称重读。
- 直接核验绑定现存report_path与report_sha256，或含reader_id、checked_at、asset_sha256、start、end的read_record。历史核对绑定repo、commit、path、blob_sha；本地原样资产可另填local_path供Git blob核对。
- 用人物说辞或推断建立清单事项时，另填qualification，保留说话者、时点及范围。后续揭示另列证据，不倒灌当时人物知情。

案例只提取原著情节层；结构作用与迁移建议仍是分析。另一同人的事件记录留作历史资产，不转成原著事实或本书采用决定。

## 3. 源头清单：八类落到具体事项

使用 [清单模板](../templates/canon-inventory.template.json)。先读事件前后原文，独立于方案列items：id、category、subject、baseline_claim、evidence_ids、importance。白龟寿的生还知情、二十四字赌约、谢逊自备船与船工是不同事项，不能压成一句“角色已覆盖”。

八类：actor角色、faction阵营、relationship关系、martial武学、object物件资源、information信息、timeline时间地点、aftermath余波。source_windows说明实际阅读范围；证据须在相应窗口内。无关类别可以在exclusions解释，但不能八类全空或用排除吞掉重要事实。

事项数量由事件决定。独立审读先从原文补遗漏，再逐项对比；达到数量或八格齐全都不证明内容完整。

## 4. 处置与因果

回执coverage必须对每个清单ID恰好处置一次，拒绝漏项、重复和未知ID。

| disposition | 要求 |
| --- | --- |
| onscreen | 在目标文本呈现，有可定位plan_anchor |
| offstage | 说明画外位置、知情和继续作用，有目标锚点 |
| altered／cancelled | 有锚点与change_id，写清改变条件、信息路径、行动结果和后续 |
| deferred | 只延后不影响当前成立的支持项，给recheck_trigger；关键前提不能延后核验 |

源头已确认相关的事项不接受not_applicable。与范围无关的类别在源头阶段说明。changes每条有id、changed_condition、information_path、action_consequence、downstream；重要作者选择给decision_ref。

双向核验：原著某项改变后，它的后继前提是否仍在；本书方案是否要求尚未获得的信息、能力或关系。保护作者已经批准的改编，检验其新因果，不强制恢复原桥段。

## 5. 版本与独立审读

[回执模板](../templates/canon-review.template.json) 使用schema_version=2。target绑定方案路径和SHA256；inventory绑定具体清单；evidence_bindings逐条绑定所引证据规范JSON哈希。新增无关证据不作废原回执。dependencies至少绑定当前manifest和实际相关正文，按需加入总纲、快照和跟踪资料；不能只绑摘要而漏正文。

规范JSON：UTF-8、ensure_ascii=False、键排序、分隔符逗号与冒号、禁止NaN，再计算SHA256。

major_change必须是真布尔值；author_id和审读者id明确。重大改线要求不同上下文／执行者独立审读，mode为independent、id不同，并有实际报告及其SHA256。source_first须是布尔true，字符串false无效。报告不能拿目标方案、回执或清单自身代替。

报告正文包含canon-context-sha256:后的完整摘要；摘要由check_canon_coverage.review_context_sha256对schema_version、scope、major_change、author_id、target、inventory、evidence_bindings、dependencies、edition_policy、coverage、changes、blockers及reviewer的id/mode/source_first/verdict计算。这样方案或处置更新后旧报告失效，同时避免报告与回执循环哈希。不要为了过机器检查编造通过记录。

机器只核显式结构、内容绑定和缺口，不能认证阅读理解、身份真正独立或因果质量；真实执行过程和语义报告仍是必要依据。

## 6. 任务强度与放行

Chat主干仍用连续叙述段落；证据是后台依据，不要求交章节卡。普通批次复用同事件清单，只更新真实出口与新增事项。更名、格式、措辞局修不自动新增回执。生活段落可沿用所处事件的有效约束，不为每杯茶新增八类表。

READY：该目标范围证据、处置、因果、真实审读和版本绑定完整，无关键未决；不等于作者采用。PROVISIONAL/pending：有具体缺口，可推进不依赖缺口的讨论。BLOCKED/blocked：存在错误来源或关键矛盾。任何状态不自动修改已归档正文。

## 7. 执行与边界

运行python tools/check_canon_coverage.py --lint检查索引；--inventory后传具体源头清单路径，只检查清单结构与证据引用；--plan后传实际方案路径检查其回执；python tools/route.py --mode draft --plan后传同路径。测试为python -m unittest discover -s tests -p 'test_canon_coverage.py'。

方案保留唯一关联行：canon-review: planning/audits/实际回执.json。--lint成功只表示结构可用；--current不猜方案。测试夹具不是真实原著证据。CLI成功不等于逐段审读完成，旧v1回执须显式迁移不能静默视为v2已核。
