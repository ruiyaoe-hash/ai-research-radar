# 交给 Codex 的启动指令

请在当前工作区启动 **AI Research Radar｜全球 AI 前沿研究雷达** 项目。

先完整阅读项目规格文件 `AI_Research_Radar_开发规格说明_v0.1.md`，它是本项目的主要需求依据。另有 `GROK_BOT_X_采集协议.md`，用于定义 Grok Bot 向项目交付 X 内容的数据格式。

## 执行要求

1. **先检查，不要直接覆盖。** 检查当前目录、Git 状态、已有文件、Python 版本和是否已有 GitHub 仓库。如果当前目录已有项目内容，先判断如何安全整合；不要删除或重写无关文件。
2. 先给我一份简短的执行计划和你发现的环境情况，然后直接开始第一阶段实现，不要停在空泛方案上。
3. 严格按规格使用 GitHub Pages + GitHub Actions + Python + JSON/Markdown + 原生 HTML/CSS/JavaScript。不要引入 Supabase、PostgreSQL、n8n、常驻服务器、Docker、复杂前端框架或 X API。
4. X 由我现有的 Grok Bot 采集。你只负责实现 JSONL 收件箱、校验、去重、归档和 workflow 触发，不要开发 X 爬虫。
5. AI 分析接 DeepSeek API。默认模型 `deepseek-flash`，深度模型 `deepseek-v4-pro`。密钥从环境变量 `DEEPSEEK_API_KEY` 读取。绝不把密钥写进前端、仓库或日志，也不要要求我把密钥发到聊天里。
6. 如果没有 API Key，必须保证采集、数据整理和网站展示能完整运行；AI 分析功能可关闭并给出清楚提示。
7. RSS 地址必须实际核验，不能猜。核实不了的 Feed 留空并标记待核实。
8. 数据必须保留原文 URL、原始发布时间、采集时间和信源 ID。AI 生成内容必须与原始记录分开。
9. 先实现可工作的 V0.1，不要提前开发复杂知识图谱、用户账户、通知服务或月报系统。
10. 每完成一个阶段运行测试。遇到单个 RSS 源不可用、DeepSeek API 未配置或某条 X 记录不完整时，应优雅降级，不应令整个系统崩溃。

## 第一轮必须完成的任务

- 建立项目目录与 README。
- 建立 10 个核心人物/机构的 `sources.json` 配置。
- 建立文章统一数据结构、X JSONL 示例数据和校验程序。
- 实现 RSS/Atom 采集、规范化和去重。
- 实现 DeepSeek API 客户端及 JSON 输出校验，默认关闭。
- 实现首页情报雷达以及人物、机构、专题、能力观察基础页面。
- 实现 GitHub Actions 定时、手动、X 收件箱 push 三类触发。
- 实现 GitHub Pages Actions 部署工作流。
- 编写基础测试和完整的本地/线上部署说明。

## 交付时告诉我

1. 已创建和修改了哪些文件。
2. 本地如何预览网站。
3. 如何创建 GitHub 仓库并发布 Pages。
4. 如何在 GitHub Secrets 中配置 `DEEPSEEK_API_KEY`。
5. Grok Bot 应把文件写到哪里，是否需要 GitHub 凭证，以及最低权限是什么。
6. 当前哪些 Feed 已实际核验，哪些还待核验。
7. 测试结果和仍未完成的事项。

**重要：先完成一个最小但真正可运行的版本。不要只生成设计稿或静态页面样板。**
