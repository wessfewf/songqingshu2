# songqingshu2 Skill路由

先读 [AGENTS](../../AGENTS.md)、[工作流](../../创作工作流.md)、[当前快照](../../当前创作快照.md) 与实际相关正文。只选一个主Skill负责交付，专项提供必要方法，不另起重复规划或默认获得写入权。

原著＝金庸《倚天屠龙记》；原书＝旧宋青书同人。yitian2的13套Skill及目录内研究已迁入，本库另有章节命名Skill，共14套。当前默认适配已改为宋青书；顾长衡专用资料仅留明确的历史入口。见 [迁移与边界](../../docs/MIGRATION.md)。

## 主任务

| 任务 | 主入口 | 执行边界 |
| --- | --- | --- |
| Chat阶段总纲／详细叙述性纲领／逐章章纲 | [剧情规划](yitian-plot-planning/SKILL.md) | 总纲与详细叙述性纲领均由Chat规划、Work前置审读、Chat整合、作者最终采用；叙述性纲领采用后Chat直接拆章，Work按需审执行性，作者不重复审批纯拆分 |
| Codex新写与连续正文 | [正文创作](yitian-chapter-writing/SKILL.md) | 按有效框架和真实前文；读完整武侠文风与本库适配，成稿后命名 |
| 局修或整章精修 | [修订执行](yitian-revision-executor/SKILL.md) | 按实际授权范围；仅改措辞不扩大成改线 |
| 全部或局部章名 | [章节命名](yitian-chapter-titles/SKILL.md) | 本库唯一现行命名入口；通用webnovel-chapter-titling只作参考 |
| 单章、多章与批量只读审稿 | [文本审查](yitian-text-audit/SKILL.md) | 逐段实读；不给固定问题配额；未授权不改正文、台账和核验回执 |
| 原著疑点及蝴蝶效应 | [原著核验](yitian-canon-butterfly/SKILL.md) | 复用已有研究，具体变动定点查源；不自动启动全书考据 |
| 正式归档 | [工作流的归档步骤](../../创作工作流.md) | 以具体稿采用／归档授权为准；读回核验 |
| 方法与Skill维护 | [AGENTS](../../AGENTS.md)、[迁移说明](../../docs/MIGRATION.md)、[Skill修改日志规范](../../docs/skill-change-log/README.md) | 作者要求实际更新Skill时，规则与日志同步提交；日志只供维护复盘，不是剧情输入 |

Skill维护任务须先读取上述[日志规范](../../docs/skill-change-log/README.md)，核对历史变更是否已合并、是否与现行规则冲突；一次用户明确要求的Skill变更对应至少一条记录。不把一般剧情讨论自动升级成全局规则。**普通规划/正文执行不读修改日志，不在ROUTING.json生产依赖中加入它。**

## 原著入口与强度

[资料入口](../../project/01_原著核验.md) 已登记S01全文八包、出版版次边界和研究资产；[证据索引](../../project/canon-source-index.json) 区分历史复用、本轮实核与待核。完整性校验不能冒称全书内容已审。

实际规划默认先读原著Skill做适用性判断。重大节点从原文独立列具体事项，再逐ID核对方案的改变、画外去向和后续；不是八类各填一句。普通连续批次复用有效清单与报告，仅定点核最新出口、变动或疑点。更名、格式、普通对白局修不自动新增回执。协议见 [CANON_COVERAGE](../../docs/CANON_COVERAGE.md)。

作者批准的改编与原著基线不同，先核新因果，不能凭“原著不是这样”撤销。人物说辞不等于事实；未来规划不等于已写正文；原著底本可用不等于出版版次已认证。

## 专项方法

| 专项 | 使用时机 |
| --- | --- |
| [人物表现](yitian-character-portrayal/SKILL.md) | 重要人物的个性、选择和高压反应；按当前INDEX加载，不拿人物卡代替实时事实 |
| [人物关系](yitian-character-relationship/SKILL.md) | 亲情、婚约、信任、结盟、决裂的实质变化 |
| [战斗](yitian-combat-writing/SKILL.md) | 交锋、救援、追逃、阵法；能力来源和代价均按本书 |
| [对白](yitian-dialogue-writing/SKILL.md) | 成段交流与多人信息；普通回答不机械扩成互怼 |
| [危机与期待](yitian-crisis-expectation/SKILL.md) | 实际构思默认追加；危机、画外推进和成果兑现使用本库project-profile |
| [连续节奏](yitian-serial-pacing/SKILL.md) | 连续事件分配、压力与回报、场景同构和无效拖延 |
| [武侠文风](yitian-jinyong-style/SKILL.md) | 完整正文与明确文风任务；保留传统13部分及原创正例，叠加本库fanqie-wuxia |

危机 [50条原著案例](yitian-crisis-expectation/references/canon-cases.md) 是可复用研究，不是必须复刻的情节清单。文风 [SOURCE](yitian-jinyong-style/references/SOURCE.md)、对白来源锁和规划 [择优方法](yitian-plot-planning/references/choice-review.md) 保留历史来源；旧仓测试或旧应用结果不冒称本库已验证。

## 执行与检查

机器读单见 [ROUTING.json](ROUTING.json)。所有mode引用本库存在的文档；owner只表示默认职责，不证明应用已启动或某模型已切换。工具resolve只生成读单，CLI draft另检查明确框架的原著回执。

审稿使用 [宋青书核查表](yitian-text-audit/references/songqingshu2-checklist.md) 和 [分批协议](yitian-text-audit/references/batch-protocol.md)。未指定范围时才考虑manifest全稿；只审局部时不扩大。真正独立审读、同上下文自查与机器检查分别报告。

已读未变的资料复用；所有专项合并到一次必要复核，不轮流重写同章。正文、草稿、候选规划、已交付稿、作者采用和正式归档分别标状态。共用规则见 [写作约定](写作约定.md)。
