# 《倚天宋青书》重写版写作 Skill 路由

本目录从 `wessfewf/yitian-song-qingshu` 的固定版本迁入现有有效方法，不是新一轮 Skill 开发。来源及适配范围见 [Skill迁移记录](../../references/Skill迁移记录.md)。

先读 [项目入口](../../AGENTS.md)、[创作工作流](../../创作工作流.md) 和 [当前创作快照](../../当前创作快照.md)。本目录只回答怎么写；新库的正文、真实状态和作者最新决定优先。源仓库旧章、阶段冻结方向及卡内原著经历不能当成本重写当前事实或已确认未来方案。

## 主流程与按需专项

| 本次请求 | 主流程 | 按问题追加的方法 |
| --- | --- | --- |
| 按有效框架新写正文 | [chapter-writing](yitian-chapter-writing/SKILL.md) | 默认配合 [jinyong-style](yitian-jinyong-style/SKILL.md)；人物、对白、战斗按本章实际需要读取 |
| 局修、执行作者反馈、整章表达精修 | [revision-executor](yitian-revision-executor/SKILL.md) | 只围绕明确问题；不因修句重新设计剧情 |
| 阶段方向、章纲、分章、改线 | [plot-planning](yitian-plot-planning/SKILL.md) | 默认配合 [crisis-expectation](yitian-crisis-expectation/SKILL.md) 及 [serial-pacing](yitian-serial-pacing/SKILL.md)；已有有效框架不由正文端重开规划 |
| 单独起、改章节名 | [revision-executor](yitian-revision-executor/SKILL.md) | 定点读取 [章节命名](yitian-chapter-writing/references/chapter-titles.md) |
| 只评价、只读复核 | 项目入口规定的只读范围 | 对事件平、拖、缺少牵引的问题读 [危机与期待审查页](yitian-crisis-expectation/references/audit-and-handoff.md)，其他专项按问题选用；评价不自动授权改稿 |
| 已授权归档 | [项目入口](../../AGENTS.md) 与 [工作流](../../创作工作流.md) | 归档不是新写 Skill，不重做章节规划 |

## 新章的最小读取包

首次进入或缺少上下文时，读取入口、当前快照、上一章足以承接的正文、Work最新有效框架、一个主Skill及真正相关人物卡／专项。已读未变内容复用；出现具体疑点才补台账、旧章或原著资料。一个主流程负责交付，专项结论并入同一次检查，不接力全章重写。

完整分工遵循项目工作流：Chat Pro逐段大纲 → 作者与Chat／Work收敛唯一有效稿 → Work按实际故事自然分章 → Codex连续写作、自修与实测 → 作者确认或明确授权归档 → 回写实际状态，再调整下一自然批。用户本轮授权例外按当前指令执行，不把一次例外变成永久改制。

## 专项入口

- [人物表现](yitian-character-portrayal/SKILL.md)：需要关键决策、重要对白或高压反应的人格差异时，按 [七人人物索引](yitian-character-portrayal/references/INDEX.md) 定向读卡。仅提及或普通短答不批量加载。
- [对白](yitian-dialogue-writing/SKILL.md)：重要交流的信息组织、谈判试探或关系互动需要细化时读取；普通对白不触发全覆盖终审。
- [战斗](yitian-combat-writing/SKILL.md)：复杂交锋、群战、追逃、空间与胜负条件。
- [人物关系](yitian-character-relationship/SKILL.md)：实质关系转变或作者专项检查；稳定关系日常互动不自动加载。
- [原著与蝴蝶效应](yitian-canon-butterfly/SKILL.md)：原著成立条件有具体疑点时定点查证；不恢复被正文改变的结果。
- [传统武侠文风](yitian-jinyong-style/SKILL.md)：完整创作默认表达层，不决定知情、胜负或当前状态。
- [危机与期待](yitian-crisis-expectation/SKILL.md)：规划任务的事件结构专项，配合 [项目适配](yitian-crisis-expectation/references/project-profile.md)；[案例库](yitian-crisis-expectation/references/canon-cases.md) 按难点选读，不每章通读。
- [连续节奏](yitian-serial-pacing/SKILL.md)：在同一份规划中复核章节功能、回报分配和重复，不另造第二套主方案。

## 资料与授权边界

人物卡只供稳定表现方法，实时位置、伤势、知情、物件和能力从本库快照及tracking读取。迁入的旧章例证、原著证据评级和源项目冻结方向均保留出处层级，不能由复制文件自动升级为新库事实。

本轮已允许内部交接；实际收到且需保存的有效框架可依项目工作流放入handoff并标明版本、范围和状态。未收到完整内容的总纲／71卡只登记来源与待办，不假称全文已存。此项为本轮明确授权适配，不沿用源仓“施工卡一概不入库”的旧存储限制。

新写或修订默认仍是草稿。作者明确授权的归档按入口执行，不把“已写出”“审读建议”“已授权归档当前稿”混为用户逐章终审。未经确认的候选Skill规则不迁入，也不因本次开头反馈增设新的永久写作规则。

共用保真、修改与交付要求见 [写作约定](写作约定.md)。
