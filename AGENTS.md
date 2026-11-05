# songqingshu2 项目入口

## 唯一身份与最新进度

正式项目为private GitHub仓库 `wessfewf/songqingshu2` 的 `main` 分支；原著指金庸《倚天屠龙记》，原书指`wessfewf/yitian-song-qingshu`旧同人；`yitian2`只供通用方法和原著研究参考，绝不继承顾长衡等小说事实。

**2026-11-05作者最新指令：正式正文仅第01—13章。** 保留第01—12章原字节，归档用户提供的第13章《龙门还有人作证》，删除旧第13章及以后章节和超前未来设定。第14章及以后没有已采用正文或有效未来方案；87章以后继续暂停。唯一正式清单是[manifest](正文/manifest.json)，派生全文见[汇编](汇编/当前正文.md)，即时事实见[快照](当前创作快照.md)。

## 权限与流程

作者拥有剧情、设定及采用权。实际Chat负责GitHub归档、版本和文档管理；Work负责规划、独立审读，Codex负责正文创作和修改；dot只作统筹。无明确授权不得改动或提交正式正文和资料，归档授权不等于独立审读通过，也不意味着未来章节自动采用。

以用户最新明确决定 → 用户采用正文 → 正式manifest/正文 → 派生状态 → 待办 → 原著及历史参考为事实优先级。已删除的未来剧情、奖励、人物关系及施工卡不得重新当作有效设定。即使Git历史、原著研究和通用Skill存在，也不构成未来剧情采用。

## 新任务读取与原著规则

先读本文件、[工作流](创作工作流.md)、[Skill路由](.agents/skills/README.md)及[ROUTING](.agents/skills/ROUTING.json)，再按任务读取相关Skill、最新正文、[当前快照](当前创作快照.md)和必要追踪资料。未变已读内容可复用。规划原著人物与重大事件时按[原著核验Skill](.agents/skills/yitian-canon-butterfly/SKILL.md)复用[研究入口](project/01_原著核验.md)、[证据索引](project/canon-source-index.json)，定点核对人物动机、知情、战力、时空与蝴蝶效应。原著不是恢复被改写剧情的指令。

## 正文与归档约束

正文唯一存于`正文/第XX章_题名.md`，章节唯一清单`正文/manifest.json`；`汇编/当前正文.md`必须由正式章节派生，不可单独改剧情。`drafts/`是草稿，`reviews/`是审稿，`handoff/`是授权交接，`tracking/`是现行事实。

授权归档后保持作者稿字句，更新manifest、汇编、索引、快照和实际变化的记录；运行`python tools/check_project.py`及人工定点检查，GitHub push后读回核实private、main、SHA及正文内容。历史提交可以留作追溯，但不能在当前树保留并行的旧正式章节。
