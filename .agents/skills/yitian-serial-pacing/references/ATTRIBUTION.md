# 方法来源与许可证说明

`yitian-serial-pacing` 是围绕《倚天：我宋青书，执掌武当》既有 Skill 架构专门重新设计的规划端复核工具，不是上游 Skill 的复制版。

核对日期：2026-09-14。以下来源仅用于说明方法出处，不将上游的默认触发、交付要求或工作流直接引入本项目。

## 来源一：D1124423017/story-forge

- 仓库：[D1124423017/story-forge](https://github.com/D1124423017/story-forge)
- 参考文件：[SKILL.md](https://github.com/D1124423017/story-forge/blob/main/SKILL.md)
- 参考文件：[references/pacing-doctor.md](https://github.com/D1124423017/story-forge/blob/main/references/pacing-doctor.md)
- 许可证：[MIT License](https://github.com/D1124423017/story-forge/blob/main/LICENSE)
- 上游实际版权声明：`Copyright (c) 2026 story-forge contributors`

本项目只吸收并改写以下方法思想：

- 多层级节奏诊断。
- pressure / choice / cost / residue / next pressure，即压力、选择、代价、余波与下一压力之间的联系；不将其强制套入所有章节。
- chapter forward motion，即章节结果怎样产生后续推动力。
- whole-book rhythm variation，即长篇阅读中的节奏变化。
- repeated beat、dragging setup、event-list narration、reveal timing 与 chapter hook，分别用于识别重复节拍、拖长铺垫、流水账、信息揭露时机和章节钩子问题。
- 战争线在战斗、后果、指挥、疲劳、补给和安静代价之间变化。

本次核对的 Git blob SHA：

| 文件 | Blob SHA |
| --- | --- |
| SKILL.md | `76188d90ec6bc0ef3937a80ddae7eae1545f9f2f` |
| references/pacing-doctor.md | `dbb643e7d154a1d0682086ecbdeaaf62cba92f27` |
| LICENSE | `f97853634ab56add2a07046e9dcd28963a5285ba` |

## 来源二：jwynia/agent-skills

- 仓库：[jwynia/agent-skills](https://github.com/jwynia/agent-skills)
- 参考文件：[skills/creative/fiction/core/story-analysis/SKILL.md](https://github.com/jwynia/agent-skills/blob/main/skills/creative/fiction/core/story-analysis/SKILL.md)
- 该 Skill 的 frontmatter 明确标记 `license: MIT`，`metadata.author` 为 `jwynia`。
- 本次核对的 Git blob SHA：`be94ddafad83e3a5ddfa665068944ad4c0e772ec`。

只选取 Novel Chapter Analysis 中以下七项并重新设计：

1. Position in Narrative Arc：章节在阶段中的具体工作。
2. Narrative Momentum：前章承接与继续阅读动力。
3. Plot Threading：主线与支线的实际推进。
4. Character Continuity：人物线的延续与推进；不接管人格、关系事实。
5. Information Flow：新信息的出现时机与行动后果。
6. Pacing Elements：相邻章节的功能、压力与速度差异。
7. Connection Tracking：前章遗留、本章改变与后章条件。

上游该部分原有八项，本项目不选用其中的 POV and Voice。上游原本用于完稿后评估；本项目将上述方法适配为由 `plot-planning` 调用的规划端复核，不继承其原有调用时机或全部检查规则。

## 改写与后续使用边界

本项目 Skill 不大段复制上游原文；所有执行规则均围绕《倚天：我宋青书，执掌武当》的既有 Skill 架构重新组织。来源不决定小说事实，也不成为第二套剧情规划主流程。

如果未来加入上游具有版权意义的 substantial copied text，必须按相应 MIT 要求保留适用的版权和许可声明。当前归因不替代未来实质复制时的许可义务，也不为“许可证完整”引入与本 Skill 无关的大段上游内容。
