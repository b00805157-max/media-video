# 数据格式（Agent 之间传递的文件）

## topic.json
- title_options: 3 个标题
- one_line: 一句话结论
- knowledge_points: 3 个知识点，由浅到深
- tone: 犀利 / 好奇 / 轻松
- logic: 现象 → 原因 → 原理 → 对你的意义
- scores: {heat, info_gap, fit, visuals, timeliness, risk}，各 1–5

## script.json
- lines: 列表，每一项包含
  - id、segment（hook / phenomenon / layer1 / layer2 / layer3 / drop / takeaway / outro）
  - text：旁白原文
  - est_seconds：预计时长
  - visual_hint：建议画面
  - fact_ids：引用了哪些事实
- total_seconds

## facts.json
- 每一项：id、claim（说法）、value（数字或日期）、source_url、source_type（财报 / 公告 / 官方新闻稿 / 权威媒体）、checked_at、status（confirmed / rewritten / removed）

## shotlist.json
- 每一项：line_id、start、end、type（chart / card / ai_image / ai_video / stock / face_clip / screen）、spec（图表数据、卡片文字、生成提示词或素材编号）、source、license

## review.json
- scores：{hook, clarity, pacing, insight, accuracy, compliance}，各 1–10
- dropoff_risk：可能让人划走的时间点
- must_fix：必须改的问题
- nice_to_fix：建议改的问题

## publish.json
- platform、title、description、hashtags、cover_path、suggested_time、ai_label（true/false）、disclaimer
