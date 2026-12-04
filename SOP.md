# SOP：一期视频从零到发布

## 总流程

| 步骤 | Agent | 输入 | 输出 | 自动关卡 | 失败处理 |
| --- | --- | --- | --- | --- | --- |
| 1 调研 | 01_research | 风格档案、上期复盘 | research.json | 每条结论有来源链接 | 补搜一轮；仍缺来源的结论删除 |
| 2 选题 | 02_topic | research.json、风格档案 | topic.json | 总分 ≥ 22/30，素材可得性 ≥ 3 | 换下一个候选题 |
| 3 写稿 | 03_editor | topic.json、风格档案 | script.json | 结构完整、时长达标、无禁用词 | 改写，最多 2 轮 |
| 4 事实核查 | 04_factcheck | script.json | facts.json、修订后的 script.json | 每个事实性说法都有原始来源 | 无来源的说法删除或改写 |
| 5 分镜 | 05_director | script.json、风格档案、素材库清单 | shotlist.json | 每 3–5 秒一次画面变化；每个镜头有合法来源 | 补镜头 |
| 6 制作 | 06_producer | shotlist.json、facts.json | 成片 mp4、封面、字幕 srt | 技术质检（见下） | 重做出问题的镜头 |
| 7 审片 | 07_critic（独立 Agent） | 成片抽帧、字幕稿 | review.json | 综合分 ≥ 8/10，没有一票否决项 | 退回 3 或 5，最多 2 轮；仍不过则标红交给人 |
| 8 发布 | 08_publisher | 成片、review.json、风格档案 | publish.json、推送给人 | **人工确认** | 人提的修改写回风格档案 |
| 9 复盘 | 08_publisher | 平台数据（人截图） | retro.md | 写出下期要改的一件事 | — |

## 技术质检（步骤 6）
- 分辨率 1080×1920，帧率 30，H.264 + AAC。
- 响度统一到 -14 LUFS（±1）。
- 用语音识别把成片配音重新转写一遍，和稿子逐句对比，不一致处标出。
- 每 2 秒抽一帧，检查：字幕是否越界、遮挡、错字；画面有无水印、黑帧、穿帮。
- 数字、人名、品牌名清单逐项勾选，必须和 facts.json 完全一致。

## 一票否决项（步骤 7）
- 任何事实与 facts.json 不一致。
- 出现投资建议、荐股、收益承诺。
- 使用了来源不明或无授权的画面、音乐。
- 前 3 秒没有钩子。

## 人工关卡
- 校准模式：每一步都停下等人确认。
- 复刻模式：只有步骤 8。推送内容包括：成片、封面、标题、简介、话题、建议发布时间，以及"重点核对"三项：本期所有数字、人名、核心结论。

## 风格档案的更新规则
- 人在任何关卡提出的修改，由总导演判断是"本期特例"还是"长期规则"。
- 长期规则写回 `style/style_profile.yaml`，并在文件末尾的修改记录里写明日期和原因。

## 目录约定
每期一个文件夹：`episodes/EP001/`，内含 research.json、topic.json、script.json、facts.json、shotlist.json、assets/、build/、final/、review.json、publish.json、retro.md。
