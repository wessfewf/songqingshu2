# 设计选择与来源核对

> 本页保留2026-10-13源仓 yitian2 的研究与设计记录，下文“本库”、36章、金手指v3.0均属该历史语境。songqingshu2 已在主Skill和本书核查表中重新绑定事实入口；源仓测试与研究不冒称本库新验收，源小说设定不适用。

核对日期：2026-10-13。目标基线：`wessfewf/yitian2@e2b7ff0363bfd60cd4f94adee8cdd7dd939e7e2b`。这里只记录维护时的证据，不作为日常全量阅读清单。

## 结论：精选融合，不整搬，不全叠

本库已有事实体系、原著覆盖关卡、对白与文风专项和Chat/Work/Codex分工。缺的是一个有范围、版本、完整覆盖、跨批状态、反证裁决的**只读审查主入口**。因此保留现有规范，重写一个轻量协调层，而非安装别人的写作系统。

## 外部方法

| 来源与本轮实读范围 | 借鉴/不迁移 |
| --- | --- |
| [oh-story / story-review](https://github.com/zenstory-ai/oh-story-claudecode/blob/main/skills/story-review/SKILL.md)：读取入口的模式、权限、降级和基准部分；[batch-review](https://github.com/zenstory-ai/oh-story-claudecode/blob/main/skills/story-review/references/batch-review.md)：全文，blob `72520b67606ed6181c7a308e8bcb74b435d1ac24` | 借鉴跨批开放项与能力降级。改成每run独立状态、逐章覆盖和版本检查；不迁移自动部署、强制钩子/评分、作者记忆系统和既定代理路径。 |
| [zero-inheritance-review](https://github.com/NKRGXZ/novel-writer/blob/main/zero-inheritance-review/SKILL.md)：全文，blob `f13165e0685c52c4ff2e204807cf3a84353e4467` | 借鉴首读与逻辑核查分离、只交证据。取消强制双代理和确认后自动修订链；单Work不冒充独立盲审，双代理同意不自动等于事实。 |
| [writing-with-ai-agents](https://github.com/lq252392/writing-with-ai-agents)：README中的连续性/文笔分工与工作流 | 仅作为分维度审查的设计参照；已有同类专项，不另安装，不声称实测了其审查效果。 |
| [novel-architect](https://github.com/zhougz520/novel-architect)：README的模型判断/确定性脚本职责、信号与状态保护 | 借鉴“脚本只核记录，模型负责文学判断”的分工。未迁移其CLI、信号门禁、自动修复/提交或项目数据库；不把批量信号汇总冒充精读。 |
| [novel-writer-agent](https://github.com/ZBA-z/novel-writer-agent)：README的30章审查、问题配额与AI检测目标 | 仅比较，不采用固定30章、至少100问题、AI率门槛或全链路自动生成。作者设定优先，不把作者所有输入当成待反驳假设。 |

这是一份按本书约束独立撰写的实现，没有复制第三方代码、整段模板、小说文本、专用Agent配置或安装脚本；上述为方法出处而非性能背书。以后若直接复制上游文本/代码，必须另核该版本许可并保留其要求的声明；本文件不替代许可。

## 本库沿用与新增

沿用AGENTS/WORKFLOW的唯一生产链、16号审校规则的P0/P1/P2、当前金手指v3.0、现行文风/对白参考、正文manifest和原著覆盖协议。对本轮36章状态只作定点语义核对，不把整部正文已审查写入任何记录。

新增：`yitian-text-audit` 主Skill、分批/证据/本书核查细则、只读清单脚本、机械测试、行为验收规格、Work启动交接。review与batch_review都保持read_only；其他生产/原著覆盖路由不变。

工程测试只能证实路径、版本、覆盖记录与引文验证行为。行为案例是验收规格，未由真实Work跑完前不得称文学测试已通过。此次安装也不等于Work已审完第1—36章。
