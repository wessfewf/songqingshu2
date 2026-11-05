# songqingshu2 Skill路由

先读本库 [AGENTS](../../AGENTS.md)、[创作工作流](../../创作工作流.md) 和 [当前状态](../../当前创作状态.md)。本轮章名任务统一使用 [yitian-chapter-titles](yitian-chapter-titles/SKILL.md)，依据宋青书现行正文与作者最新指令执行。

迁移状态说明：提交 6fd53d6b666dd8967e7152835557db30003a162d 由其他端原样迁入 yitian2 的整套 Skill。除本轮明确更新的命名入口外，下方与相关文件中的顾长衡人物、反噬金手指和源仓路径尚未适配宋青书项目，不是本书事实或默认许可；本次保留该提交，不把它作为命名研究来源。

**原著一致性升级（2026-11-05）**：本书的原著是金庸《倚天屠龙记》，原书是旧 GitHub 同人。Work规划／Codex正文依 [yitian-canon-butterfly v3](yitian-canon-butterfly/SKILL.md) 和 [八类原著覆盖规则](../../docs/CANON_COVERAGE.md)；原著文本与版次未提供时只能给待核候选，不得报“原文核验通过”。原有剧情规划与正文主Skill已加本项目专属优先规则，顾长衡与反噬系统不适用。工作入口见 [资料索引](../../project/01_原著核验.md)。机械校验器以 tools/check_canon_coverage.py 为准，结构检查与实际原著阅读不是一回事。

**Pro定大方向 → Work逐章框架 → Codex正文 → 作者采用/授权 → ChatGPT归档。** 方法不负责自动调度应用，不假设跨窗口共享记忆。

## 主流程

| 本轮任务 | 负责交付 | 默认追加/边界 |
| --- | --- | --- |
| 大方向、阶段、下一章构思、逐章或批次框架、施工卡、改线、后续讨论 | [yitian-plot-planning](yitian-plot-planning/SKILL.md) | **先默认加载 [canon-butterfly](yitian-canon-butterfly/SKILL.md)完成原著人物/行动前置检查，再加载 [crisis-expectation](yitian-crisis-expectation/SKILL.md) 和本书适配，设计事件动力；涉及章节分配再结合serial-pacing。** Pro上位/Work逐章，不重新做两套规划 |
| 新章、补写、连续正文 | [yitian-chapter-writing](yitian-chapter-writing/SKILL.md) | 默认完整武侠文风＋本书番茄适配；最后核章名；按有效框架不重新规划。作者授权自行构思、补全缺失框架时，实际构思环节须加载crisis-expectation |
| 局部改稿、整章精修、去机械表达 | [yitian-revision-executor](yitian-revision-executor/SKILL.md) | 只按实际问题追加专项，不扩大授权；事件重构才用crisis-expectation，不把只改台词变成改线 |
| 起章名/改名/批量审名 | [yitian-chapter-titles](yitian-chapter-titles/SKILL.md) | 本库现行命名入口；逐章核正文，正式更名同步文件与索引，不调用剧情规划 |
| 单章/多章/整稿只读审查 | [yitian-text-audit](yitian-text-audit/SKILL.md) | 沿用[16_审校规则](../../16_审校规则.md)，review与batch_review均只交证据；反馈紧迫感、期待感、平、拖、路遇串联仍可用pressure_review |
| 正式归档 | [归档协议](../../docs/ARCHIVE.md) | 非Skill，不生成新剧情 |
| 架构/Skill维护 | [维护协议](../../docs/SKILL_MAINTENANCE.md) | 读方法不等于启动它写正文 |

## 正文批量审查（2026-10-13）

“审前N章”“整本体检”“让Work批量审稿”使用[yitian-text-audit](yitian-text-audit/SKILL.md)，多批加读[分批协议](yitian-text-audit/references/batch-protocol.md)。未指定范围才默认manifest全部正式正文；明确单章/局部则不扩大。先逐章完整阅读，再定点核证，最后检查跨批依赖并去重；不能拿目录、摘要或脚本遍历代替实审。

普通review与新增batch_review保持read_only。默认聊天报告；作者明确授权才可保存`reviews/text-audit/<run-id>/`内的审查材料，不能改正文、设定、规划、正式台账或原著放行回执。未实际启动子Agent就写单Work分轨审查，不冒称多人盲审。零问题合法，不用AI率、固定钩子或问题配额验收。

[Work启动交接](../../handoff/Work_正文批量审查.md)｜[本书核查表](yitian-text-audit/references/yitian2-checklist.md)｜[证据报告](yitian-text-audit/references/evidence-and-report.md)｜[来源与取舍](yitian-text-audit/references/SOURCES.md)。不为每章增加固定二审，不改变原生产分工。

## 原著推演的默认触发

discussion、stage_plan、chapter_plan默认加载canon-butterfly；每次构思都核相关原著人物行动，按本书变化逐项推演，记录顾的记忆与准备。完整规则见该Skill“构思前置检查”，入口硬要求见AGENTS 2.1。正文只核有效框架的接口，遗漏则定点补核；不强制所有原著人物照常入场，不把核验变成第二个主规划。

## 危机与期待的默认触发

“下一部分怎么写”“下一章框架”“给施工卡”“自己规划后续”“光明顶路上没有紧迫感”等自然语言请求，按实际任务选择discussion、stage_plan、chapter_plan或只读pressure_review。前三种规划模式的defaults已经包含新技能，使用者不必再手工指定crisis功能。

先读 [技能主文件](yitian-crisis-expectation/SKILL.md) 和 [顾长衡适配](yitian-crisis-expectation/references/project-profile.md)。需要具体参照时选读 [原著五十例](yitian-crisis-expectation/references/canon-cases.md)，审读看 [审查与交付](yitian-crisis-expectation/references/audit-and-handoff.md)。不每章重复通读全部案例，也不把技能中的示例当成新剧情授权。

普通review可按问题加crisis或expectation；两者映射同一技能，读取列表去重。纯事实核验用canon_check，不为一个事实问题启动阶段规划。配置只生成读单，不证明已读或已启动其他应用。

## 专项

| 专项 | 触发 | 不负责 |
| --- | --- | --- |
| [crisis-expectation](yitian-crisis-expectation/SKILL.md) | 规划默认；事件平、路遇可删、画外不推进、危机接力、期待空转 | 擅改事实/采用稿、封金手指、凭空杀人、另起一套大纲 |
| [serial-pacing](yitian-serial-pacing/SKILL.md) | 连续章作用、回报/压力、现场同构、期待拖延 | 新剧情、事实、战力、正文；不重复设计主悬事 |
| [canon-butterfly](yitian-canon-butterfly/SKILL.md) | 实际构思默认前置检查；原著疑点或条件已变时定点延伸 | 全书例行考据、重新定大纲 |
| [character-portrayal](yitian-character-portrayal/SKILL.md) | 重要个性对白、决策、高压反应 | 当前能力/伤势/关系状态 |
| [character-relationship](yitian-character-relationship/SKILL.md) | 拜师、结盟、信任、决裂、感情实质变化 | 普通短答、稳定性格 |
| [dialogue-writing](yitian-dialogue-writing/SKILL.md) | 成段交流，包括医治、引路、教学、熟人相处与谈判；孤立短答不强制展开 | 改剧情、强加互怼、每句必须独特 |
| [combat-writing](yitian-combat-writing/SKILL.md) | 正式战斗、追逃、阵法、救援 | 一般拿物动作、另造战力体系 |
| [jinyong-style](yitian-jinyong-style/SKILL.md) | 完整正文或明确文风任务；保留pro-final-v1.0全部13部分 | 仿写原著段落、剧情/关系改线 |

## 默认文风的两层读取

完整创作默认读取[yitian-jinyong-style完整版](yitian-jinyong-style/SKILL.md)与[fanqie-wuxia适配层](yitian-jinyong-style/references/fanqie-wuxia.md)。前者保留13部分完整方法和4组原创正例，后者叠加本书修炼简写、反噬直接增功、回报清楚与口语取向，不能用适配页替代完整方法。

修订或只读评价确需文风专项时，也读取这两层，但不改变原任务的修改/只读范围。已读且文件未变可复用。[来源与保留核对](yitian-jinyong-style/references/SOURCE.md)只在维护或溯源时读取，不要求每章加载旧研究包。该适配层仍属于原Skill，不单独计为一个Skill。

## 番茄适配的执行与验收

当前默认叠加层为[fanqie-wuxia](yitian-jinyong-style/references/fanqie-wuxia.md)，旧faloo-wuxia路径只作兼容导航，不再持有第二套现行规则。保留完整13部分底层。重大成果先检查主观体验是否已有，再作保持、补强、延后或无需添加的裁决；不按心理字数验收。

只诊断此问题可用experience_review，仍只读、仍一次综合检查。普通修稿按问题追加文风；不要求每章Work再审。方法对照见[案例](yitian-jinyong-style/references/fanqie-cases.md)，真实验证分工见[验收说明](../../docs/FANQIE_STYLE_ACCEPTANCE.md)。规划继续按作者要求在聊天输出，本次维护不把新规划写库。

## 当前对白条件参考（2026-10-10）

正文、对白、修稿与审读入口已接入[条件参考](yitian-dialogue-writing/references/dialogue-conditions.md)，以[UPSTREAM.lock.json](yitian-dialogue-writing/references/UPSTREAM.lock.json)锁定母版`0.3.0-dialogue-conditions-v1`。这是现有对白Skill的一份参考快照，不是全套母版安装，也不新增第13个Skill。首次需要时读短参考，后续同版本复用；有具体困难才选案例。

本书关系取[武侠适配](yitian-dialogue-writing/references/wuxia-dialogue.md)，[六处带原稿候选](../../research/dialogue-conditions-v1/CANDIDATES.md)只供比较，[20项条件题](../../research/dialogue-conditions-v1/EVALUATION.json)不冒充已通过的文学测试。原文A/B交接继续可读，不再默认重复同两场测试。来源范围和工程验证见[接入说明](../../docs/DIALOGUE_CONDITIONS_ADOPTION.md)，生产使用见[Codex交接](../../handoff/Codex_对白条件化生产使用.md)。

## 读取原则

普通章读当前有效前文、Work框架、相关事实和一个主Skill。卡里出现高手名字不意味着加载所有人物卡；角色真正承担个性表现时才按人物INDEX读取。角色别称不得让顾自动识破真身。

已读且版本未变可复用。专项返回当前问题结论，合并一次检查；不要把流水线变成多个模型各重写全章。没有对应新资料时说明范围，不虚构路径。

当前保留13个迁入Skill，并新增本库章节命名Skill；机器定义见 [ROUTING.json](ROUTING.json)。新增/改名必须同步机器定义、此页和config；一次性选题研究与项目设定不另做Skill。共同保真规则见 [写作约定](写作约定.md)。

## 2026-10-11：交付前择优

实际discussion、stage_plan、chapter_plan在原综合检查中默认读取[择优方法](yitian-plot-planning/references/choice-review.md)，同版本可复用。它检查成立之外的时点、必要性与呈现选择，并回查改后接口；原案、安静回报和最新作者决定都受保护。不加顶层Skill、审批、必改配额或文学评分。[固定来源](yitian-plot-planning/references/CHOICE_REVIEW.lock.json)｜[本书适配与验证边界](../../docs/PLANNING_CHOICE_REVIEW.md)。

只接入这一份方法快照，未迁移整套剧情母版，未改变已有对白来源锁。正文按有效卡写作、纯解释、只读审查、格式和归档仍受各自权限约束；维护不替换已采纳剧情，也不自动把旧原著覆盖回执改为ready。