# Skill迁移记录

迁入日期：2026-10-30。来源仓库：`wessfewf/yitian-song-qingshu`；固定基准：`6ac5a6f569b4f2b9be6e1a99c304b081e1ab7585`。来源仅为该版本 `.agents/skills/` 中已有文件；未使用另一小说仓库的人物或设定，未纳入未经确认的候选规则，未开发新文风方法。

本次保留11个现行方法Skill及必要引用依赖。人物资料只迁入宋青书、宋远桥、张三丰、俞岱岩、张松溪、张翠山、莫声谷七人；索引按实际本地文件裁剪。旧兼容声线入口无当前依赖，未复制；其他19张人物卡未复制。人物维护DESIGN因现行主Skill明确引用而保留，日常正文不默认读取。

## 适配范围

- Skill路由README按新库入口、真实状态路径与本轮内部交接授权适配；没有更改各方法的触发目的。源仓“卡一概不入库”的存储限制不覆盖本轮明确内部交接授权。
- combat-writing、character-relationship、plot-planning、canon-butterfly只把源编号台账依赖换成本库实际路径；没有复制原后期台账、重新设定剧情或新建空表。
- 七张人物卡及证据说明增加迁移边界；原著经历、旧章冻结方向与证据评级保持历史出处含义，不能作为新01—06状态或本重写已批准未来方案。宋青书旧项目证据链接、张三丰对照的未迁入灭绝卡改为固定SHA外链。
- 命名页保留方法与案例，源第233／249章链接改固定SHA外链；查重入口改本重写manifest。crisis-expectation项目适配页加明示历史示例边界，其方法未改；开篇反馈未被扩写为新的永久Skill规则。
- `.agents/skills/README.md`与共用约定回仓库根需两级`../../`；子Skill需三级、references页需四级。所有本地链接按实际层级检查。
- 新库以自己的正文、作者最新决定和当前快照确定实时事实。Skill不能证明整份71卡或总纲已在本库；规划资料的实际收录情况另看规划来源登记。

## 文件核验

下表的源SHA256来自基准工作区相应文件；目标SHA256来自迁入后实际字节。逐字复制表示本次没有改变内容，不表示本次重新审读每条方法或核验外部原著。源版本、复制与适配边界均可追溯。

| 迁入相对路径（相对`.agents/skills/`） | 处理 | 源SHA256 | 目标SHA256 |
| --- | --- | --- | --- |
| `README.md` | 路径／入口／迁移边界适配 | `c42c49842089c0c922624972e9d2c5b97fb24f12a7504ea24bcb65984a5559d8` | `8e47039ea296c0fc2cfb276fb81eb7e5076aa3b8136e3cfa2c30b7f8b63a22f4` |
| `yitian-canon-butterfly/SKILL.md` | 路径／入口／迁移边界适配 | `0235fb277085c64ff94794edbe4d0034e0d729d7ee2c0bfe73068d6652c3d540` | `943ceef953bfdf79ac2c6303a79839af717c7dece509dba01a236ae9b094e5d4` |
| `yitian-canon-butterfly/agents/openai.yaml` | 逐字复制 | `54db4f58cb6103332dbf85f590357d5d3e8d55f969a56df6fb78130827217b33` | `54db4f58cb6103332dbf85f590357d5d3e8d55f969a56df6fb78130827217b33` |
| `yitian-chapter-writing/SKILL.md` | 逐字复制 | `a886502bf9607cd7ba74beea2c70a20d4e3bd1d93c69dfd811c668ad170fba62` | `a886502bf9607cd7ba74beea2c70a20d4e3bd1d93c69dfd811c668ad170fba62` |
| `yitian-chapter-writing/agents/openai.yaml` | 逐字复制 | `cc4387a16c0113fdfb2e9d28e5f118390098316980847dc3f6134c18d09f4784` | `cc4387a16c0113fdfb2e9d28e5f118390098316980847dc3f6134c18d09f4784` |
| `yitian-chapter-writing/references/chapter-titles.md` | 路径／入口／迁移边界适配 | `9021ddb88399353799ba6c080d232c91e1a8689ca7d914817e0c5e591cbe0d2e` | `ee303eec0b834a45aeeca0edbf6bccaef87daf59ee1a7b7afdaf30924fd6a10c` |
| `yitian-character-portrayal/DESIGN.md` | 路径／入口／迁移边界适配 | `51b05d5f33ef484e520691695472dc692ad6da6059f11af77312ef3de7345709` | `2b2c7c2d8b6f8be32d0213c7e8ce2c40360037999d33ec5e63d889560134108c` |
| `yitian-character-portrayal/SKILL.md` | 逐字复制 | `b45aed3c9916c9a5b0aa9316e489e96fbcaa2d9d8c83486ef583e01a9cf357ce` | `b45aed3c9916c9a5b0aa9316e489e96fbcaa2d9d8c83486ef583e01a9cf357ce` |
| `yitian-character-portrayal/references/CANON-BASELINE.md` | 路径／入口／迁移边界适配 | `842848a37fa7465d86952a8f9fbef2e832dc13457a572d738938cbcec09e8a38` | `40e245672b8cb6ef5311d404d25c6914f4ab66fa80401bd828b0cb085d2b1372` |
| `yitian-character-portrayal/references/INDEX.md` | 路径／入口／迁移边界适配 | `43c55ef8dee8da1411dc31bfb6f036f37432667b97e51daa27ccdc458789603b` | `217e586ded9f77d42c4f3321490d756deff8a497ced71a5d4a071d2a5edcbff8` |
| `yitian-character-portrayal/references/mo-shenggu.md` | 路径／入口／迁移边界适配 | `364cd9a89b792fc65ac61ffbf043965437d68f82bd5601d4f72bffc97a5ddfbf` | `2600cb11d8cb7f8f7f639f20fb0d605941640211a934981f082784b68d92db95` |
| `yitian-character-portrayal/references/song-qingshu.md` | 路径／入口／迁移边界适配 | `857d3023f7f73a7ffa65148c87a237e2a724f69053f2012d3f093df2ab55d5ed` | `6730bd0d6d25aa76fc7635763b007fc67d5b00c9588bb95bff766eeed2fc847a` |
| `yitian-character-portrayal/references/song-yuanqiao.md` | 路径／入口／迁移边界适配 | `5c7a23518b3d18c1d20f5b912bcae4f76eb1a23cdc7348f8e16633a60a500de6` | `e5cdc5d9cb98320f0d3553d66fc5c0de5c0ec1cf683da6404b323fa32210cf73` |
| `yitian-character-portrayal/references/yu-daiyan.md` | 路径／入口／迁移边界适配 | `2f375c1b1d96b5d991ddd1c7b92bc75dd833bc7e885882eb5c177f4b34a1df84` | `821333289e0e36552ad3ded725d2305ee4dc0bbd0a350fade91be6946d989771` |
| `yitian-character-portrayal/references/zhang-cuishan.md` | 路径／入口／迁移边界适配 | `d9dbcc8f24025b23a8b8ff40062da0a9dfca5abb6a139500d0230d4ba211c626` | `1bd4f85f28c79ae90cd91ecd7915c66c4658c69e32a9386954678a14b5ca7f12` |
| `yitian-character-portrayal/references/zhang-sanfeng.md` | 路径／入口／迁移边界适配 | `2b6986359fb988af61157bfe337ada98e3c9fe3aa512e95c56ad6da717edec48` | `8ceba0f324c848520b954f8ba87a6ea80d0b792653835dda0ff3b76db2547e75` |
| `yitian-character-portrayal/references/zhang-songxi.md` | 路径／入口／迁移边界适配 | `c909911f68a5d0b6c7264d907121955623f3a73afd6c0e26b98a042471228df2` | `5330fa7830f2a32de40edb76e825533085be4c3fcaf97cd9ff1698309c0a0ab0` |
| `yitian-character-relationship/SKILL.md` | 路径／入口／迁移边界适配 | `9b813db16a1f387c55aa422099b1d911e9916e82e35f1c95d5f51bae07bd6dc4` | `6454b88a92e06b070b20bd60ec49c87ab7d34daa33ea427eaed098e83ac64ed2` |
| `yitian-character-relationship/agents/openai.yaml` | 逐字复制 | `5adef5b33cd8415f3baa5c162a72552815ad1adec0433d141ef1ad054840f37f` | `5adef5b33cd8415f3baa5c162a72552815ad1adec0433d141ef1ad054840f37f` |
| `yitian-combat-writing/SKILL.md` | 路径／入口／迁移边界适配 | `7ed66b56f15072ce38e65f1e3dad257cb215f79cd45fce9272a11b9e2a1b6542` | `cb19074bfee4da9d256efb6abb584bc2b9feb6c7abc913af535ffe7a24c25e75` |
| `yitian-combat-writing/agents/openai.yaml` | 逐字复制 | `d18e8717a2c83689bd0e110018bab60868d51c65dcf4a36496c1f2c586327d26` | `d18e8717a2c83689bd0e110018bab60868d51c65dcf4a36496c1f2c586327d26` |
| `yitian-crisis-expectation/SKILL.md` | 逐字复制 | `ba9ed10216076ebe1fdf113561fd103a39c0bfcfa62f3ead9e16b4e2669be901` | `ba9ed10216076ebe1fdf113561fd103a39c0bfcfa62f3ead9e16b4e2669be901` |
| `yitian-crisis-expectation/references/audit-and-handoff.md` | 逐字复制 | `511df8113d08216cc4cf03202ae76a3cbfa8101289d711e1f9e00356229ba78d` | `511df8113d08216cc4cf03202ae76a3cbfa8101289d711e1f9e00356229ba78d` |
| `yitian-crisis-expectation/references/canon-cases.md` | 逐字复制 | `3b68ee0a02dfea2e0964939f2f3185b7df831c4ab7bd7a9cff27356a419a3cf9` | `3b68ee0a02dfea2e0964939f2f3185b7df831c4ab7bd7a9cff27356a419a3cf9` |
| `yitian-crisis-expectation/references/project-profile.md` | 路径／入口／迁移边界适配 | `6d85b78d5ab33dbe9e35d728ea6b7b596442b425b4ad703029b8a51b80db99d3` | `4f6b2bced2da473d472b98533f9a350d56acaa4ba6b84cd42b7d9950e0248e74` |
| `yitian-dialogue-writing/SKILL.md` | 逐字复制 | `19ede4766df63a9ac5f63e275df4f84aeda591878c2d3dac9c54ce54d5db679c` | `19ede4766df63a9ac5f63e275df4f84aeda591878c2d3dac9c54ce54d5db679c` |
| `yitian-dialogue-writing/references/信息与多人对白.md` | 逐字复制 | `8ee6e6f5ba0060aecd3eba7ef280d5b7fa8907f6b6d6196106314b89a04fb123` | `8ee6e6f5ba0060aecd3eba7ef280d5b7fa8907f6b6d6196106314b89a04fb123` |
| `yitian-dialogue-writing/references/关系与高压对白.md` | 逐字复制 | `ad97883ae37a11876c70db47f471438be11cc22d9d3cbabee4e741597af2012a` | `ad97883ae37a11876c70db47f471438be11cc22d9d3cbabee4e741597af2012a` |
| `yitian-jinyong-style/SKILL.md` | 逐字复制 | `13a57fb930108dd5455abb06a704210e1a2fd006830a1b01ae934627ae779610` | `13a57fb930108dd5455abb06a704210e1a2fd006830a1b01ae934627ae779610` |
| `yitian-plot-planning/SKILL.md` | 路径／入口／迁移边界适配 | `36565b8bdf4609f24b00b812b3e53d1ed73e81eda4c2fe289b48009cc6d9227e` | `408ef773a9397c1c952134c1471a4fceef88d1ee7469fe0102d8be020d05b074` |
| `yitian-plot-planning/agents/openai.yaml` | 逐字复制 | `89b284e0a498f1256d20fd0cd45c3fb4378c202473cb4aae7dfacbf8ed3ca63b` | `89b284e0a498f1256d20fd0cd45c3fb4378c202473cb4aae7dfacbf8ed3ca63b` |
| `yitian-revision-executor/SKILL.md` | 逐字复制 | `2171eba293f49c6525f1a5dc1476f68b578e92504624b483fa6a95c68ee9ea7b` | `2171eba293f49c6525f1a5dc1476f68b578e92504624b483fa6a95c68ee9ea7b` |
| `yitian-revision-executor/agents/openai.yaml` | 逐字复制 | `504dce0d7a17a6091f6f0f4d3f6a398dde547bd82559d1025b39e922360e4fc1` | `504dce0d7a17a6091f6f0f4d3f6a398dde547bd82559d1025b39e922360e4fc1` |
| `yitian-revision-executor/references/自然化与保真.md` | 逐字复制 | `936ea3e8dcf1849c78c9d504b396ee53aaac9843a03300579c0b40ab084b6ef5` | `936ea3e8dcf1849c78c9d504b396ee53aaac9843a03300579c0b40ab084b6ef5` |
| `yitian-serial-pacing/SKILL.md` | 逐字复制 | `573e29955684ef045c6258a33372b66eb86ba23716b6cac641271ed8b4462fe4` | `573e29955684ef045c6258a33372b66eb86ba23716b6cac641271ed8b4462fe4` |
| `yitian-serial-pacing/references/ATTRIBUTION.md` | 逐字复制 | `74207f1b6dac637ca0d5c3225952f98c8de6625c2571eb9ec234af714201bd12` | `74207f1b6dac637ca0d5c3225952f98c8de6625c2571eb9ec234af714201bd12` |
| `写作约定.md` | 逐字复制 | `c01bd4fc4d194100e8f8c8d98f5f6cae79837f5e62ebb75f3f930960b8a875a1` | `c01bd4fc4d194100e8f8c8d98f5f6cae79837f5e62ebb75f3f930960b8a875a1` |

外部样例、源仓历史正文与原著来源的网页未在本次迁移中逐页重新读取；本次核验是本地文件、路径和迁移边界核验。完整源Skill目录：[固定版本](https://github.com/wessfewf/yitian-song-qingshu/blob/6ac5a6f569b4f2b9be6e1a99c304b081e1ab7585/.agents/skills/README.md)。
