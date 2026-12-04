# Studio：商业视频号自动出片系统

一句话：除了"发布"由人确认，其余步骤全部由 AI Agent 按 SOP 自动完成。

- 流程与关卡：`SOP.md`
- 频道风格（第一期校准后锁定）：`style/style_profile.yaml`
- 各 Agent 的职责说明：`agents/`
- 每期文件之间的数据格式：`schemas.md`
- 素材库规范（出镜镜头库、Suno 曲库）：`assets/README.md`
- 外部工具接入状态：`tools/README.md`
- 每一期的全部产出：`episodes/EPxxx/`

运行模式：
1. 校准模式（第 1 期）：每一步停下来给人看，人调整的参数写回风格档案。
2. 复刻模式（第 2 期起）：全自动运行，只在最后推送给人确认发布。
