# AI Research Radar

面向个人研究工作流的静态 AI 情报雷达。Python 负责公开 RSS/Atom 采集、Grok JSONL 导入和归档，可选的 DeepSeek 分析单独保存。GitHub Actions 更新数据并部署 Pages。

## 本地预览

需要 Python 3.12。直接打开 index.html 即可浏览已生成的数据。重新采集和生成数据可以在项目目录运行

~~~powershell
python -m pip install -r requirements.txt
python scripts/collect_rss.py
python scripts/ingest_x.py
python scripts/build_index.py
python scripts/validate_data.py
python -m unittest discover -s tests -v
~~~

修改资料后运行 build_index.py，刷新页面即可。网站使用生成的 assets/js/data.js，支持 file:// 打开。若需要本地 HTTP 预览，也可运行 python -m http.server 8000。

## 数据与流程

- data/sources.json 管理信源、启停状态、研究方向与已核实 Feed。
- data/articles/YYYY-MM.json 保存归档元数据，data/analyses/ 保存独立分析，data/articles-index.json 为生成索引。
- data/inbox/x/YYYY-MM-DD.jsonl 接收 Grok Bot 的逐行 JSON。格式见 GROK_BOT_X_采集协议.md，测试样例见 tests/fixtures/x_sample.jsonl。样例为虚构内容，勿放入收件箱。
- data/people、institutions、topics 下的 Markdown 维护档案与专题。修改后重建索引。
- data/metrics/metrics.json 维护能力观察。每条记录可包含 metric、definition、source_url、model、value、unit、evaluated_at、published_at、benchmark_version、conditions、source_type、notes。页面按指标和条件分别绘图。
- 本地笔记保存在浏览器，清除浏览器数据可能导致丢失。首页提供 JSON 导入和导出。

## Feed 核验

2026-12-23 实际获取并解析成功的公开 Feed 包括 Simon Willison、Interconnects、Sebastian Raschka、Zvi Mowshowitz、Epoch AI 和 ARC Prize。入口来自站点声明或作者公布的订阅地址。其余四个信源暂标为 needs_verification。单个 Feed 失败时会记录状态并继续。

## GitHub Pages 发布

1. 为本项目创建独立 GitHub 仓库，将项目目录内的文件上传至仓库根目录，包括 .github/workflows/update-content.yml。不要上传私人笔记、凭证或 .env。
2. 在仓库 Settings → Pages 的 Build and deployment 中选择 GitHub Actions。
3. 在 Actions 中手动运行 Update radar and deploy Pages。工作流每 30 分钟运行，也会在默认分支收到 data/inbox/x/ 下的变更时运行。
4. 工作流会提交生成的数据并部署 Pages。仓库需允许该工作流写入内容。部署地址见运行结果的 github-pages 环境。

当前开发工作没有创建远程仓库或执行推送。工作流在用户发布并启用后会自动提交并推送生成数据。若不希望自动写入，可在启用前调整工作流。

## DeepSeek

在 Settings → Secrets and variables → Actions 的 Secrets 中添加 DEEPSEEK_API_KEY。随后在 Variables 中设置 AI_ANALYSIS_ENABLED=true。默认关闭，未配置密钥时采集和展示照常运行。可用变量包括 DEEPSEEK_BASE_URL、DEEPSEEK_MODEL、DEEPSEEK_DEEP_MODEL、AI_MAX_ITEMS_PER_RUN 和 AI_MAX_INPUT_CHARS。

默认使用 deepseek-flash，每次最多 5 条。分析仅依据归档的短摘录，不能视为完整原文核验。显式运行 python scripts/analyze_deepseek.py --deep-id ARTICLE_ID 可为指定文章选用深度模型，仍需启用分析并配置密钥。请勿将密钥粘贴到聊天、代码或公开文件。

## Grok Bot 接入

让 Bot 按协议写入默认分支的 data/inbox/x/YYYY-MM-DD.jsonl。直接写入需要对本仓库具有内容写入能力的凭证，凭证保存在 Bot 自身的安全配置中。若 Bot 无法直接写入，可先导出 JSONL，由用户手动上传到该目录。仓库公开时，收件箱和归档也可能公开，请仅导入允许公开的内容。

## 范围与限制

初版使用原生 HTML/CSS/JavaScript，无常驻服务或数据库。X 内容由用户已有的 Grok Bot 提供。GitHub 定时任务和上游 Feed 可能延迟。分析失败不会覆盖原始归档，未分析条目保留待下次处理。实际 Pages 发布和真实 API 调用需要用户完成外部配置后验证。

官方参考

- [DeepSeek 模型说明](https://api-docs.deepseek.com/quick_start/pricing/)
- [DeepSeek JSON Output](https://api-docs.deepseek.com/guides/json_mode/)
- [GitHub Pages](https://docs.github.com/en/pages)

