# AI Research Radar｜开发规格说明 v0.1

**项目定位：** 全球 AI 前沿研究情报雷达  
**版本：** 0.1  
**日期：** 2026-12-23  
**目标使用者：** 个人研究与写作工作流  
**交付方式：** GitHub Pages 静态网站 + GitHub Actions + Python + JSON/Markdown + Grok Bot + DeepSeek API

---

## 0. 给 Codex 的首要说明

本文件是项目的产品与技术规格。请先检查当前工作区和 Git 状态，再按本文实现。不要擅自引入 Supabase、PostgreSQL、n8n、Redis、常驻服务器、Docker 或复杂前端框架。

**核心决策：**

1. 网站是静态站点，首选 GitHub Pages。
2. GitHub 仓库同时承担源码、公开资料元数据和历史归档存储。
3. Python 脚本运行于 GitHub Actions，不运行常驻后端。
4. RSS/Atom 由 Python 采集；X 内容由用户已有的 Grok Bot 采集并按约定格式写入仓库。
5. DeepSeek API 只在 GitHub Actions 中调用，浏览器端绝不直接调用 DeepSeek，API Key 不得进入前端代码或公开 JSON。
6. 初版使用原生 HTML/CSS/JavaScript，不引入 React/Vue/Vite 等非必要构建链。
7. 第一版以可靠采集、来源可追溯、清楚展示为优先，不以自动化功能数量为目标。

如果某项功能会明显增加维护复杂度，请先采用最简单的可用实现，并在 README 记录未来升级路径，不要自行扩展架构。

## 1. 产品目标

建立一个长期运行的个人 AI 研究情报网站，集中追踪一小组高质量研究者与机构，完成：

- 第一时间发现其公开发布的新文章、论文、报告和 X 帖子/线程。
- 将新内容统一归档，保留原始链接、作者、发布时间、采集时间和来源类型。
- 借助 DeepSeek 对重要内容提炼核心发现、方法、证据、局限和待研究问题。
- 按人物、机构、研究主题和时间检索历史内容。
- 逐渐积累个人判断、专题研究和能力趋势记录。

### 1.1 产品原则

- **证据优先：** 原文链接和来源信息必须始终可见；摘要不能替代原文。
- **事实与解释分离：** 作者原话/结论、外部可核验事实、AI 推断必须区分。
- **局限必须保留：** 不只提炼结论，还要提取实验条件、适用边界和作者披露的局限。
- **可追溯：** 任何摘要和分析都能回到原始内容。
- **低维护：** 无常驻服务器、无数据库服务、无复杂运维。
- **成本可控：** 默认使用 DeepSeek Flash；深度模型只用于少量高价值内容。
- **人类保留判断权：** AI 提供资料和问题，不自动替用户形成最终结论。

### 1.2 初版不做什么

- 不做公开注册、登录、多用户权限和团队协作。
- 不做数据库服务或独立后端。
- 不做浏览器端 API 调用。
- 不做全网搜索引擎或任意 URL 爬虫。
- 不承诺秒级实时；目标是及时发现，允许上游平台和 GitHub 调度延迟。
- 不自动搬运、公开展示付费墙全文或大段受版权保护内容。
- 不把不同基准的分数合成一个“AI 总分”。

## 2. 技术架构

```text
公开研究信源
  ├─ 博客 / 官网 / Substack / 论文 RSS
  │      ↓
  │   Python RSS/Atom Collector
  │
  └─ X 公开账号 / 线程
         ↓
      用户已有 Grok Bot
         ↓ 写入标准 JSONL
         └──────────────┐
                        ↓
                GitHub 仓库 inbox
                        ↓
                 GitHub Actions
             ┌──────────┴──────────┐
             ↓                     ↓
        校验/去重/归档         DeepSeek API
             └──────────┬──────────┘
                        ↓
              JSON / Markdown 数据
                        ↓
                静态网站构建/部署
                        ↓
                  GitHub Pages
```

### 2.1 技术选型

| 层 | 采用方案 | 说明 |
|---|---|---|
| 网站托管 | GitHub Pages | 静态网页，无常驻服务器 |
| 自动任务 | GitHub Actions | 定时采集、处理 X 收件箱、分析、部署 |
| RSS/Atom | Python + `feedparser` | 只采集启用的官方 Feed |
| X 采集 | 用户现有 Grok Bot | 不另购 X API、不开发 X 爬虫 |
| 数据存储 | Git 仓库中的 JSON/Markdown | 不使用数据库 |
| AI 分析 | DeepSeek API | 通过 Python 在 Actions 内调用 |
| 前端 | 原生 HTML/CSS/JavaScript | 不引入重型框架 |
| 图表 | 原生 SVG/Canvas | 初期不依赖大型图表库 |

### 2.2 仓库公开与隐私边界

如果使用 GitHub Free + GitHub Pages 的公开仓库方案，网站页面和仓库中提交的内容均可能公开。默认只保存公开研究信息、文章元数据、短摘要和 AI 分析。

以下内容不得提交到仓库：

- `DEEPSEEK_API_KEY`、GitHub Token、Grok Bot 凭证。
- 私人笔记、未公开研究判断、个人敏感资料。
- 未经许可的付费文章全文或大段转载内容。

个人私有思考初版保存在浏览器本地（LocalStorage/IndexedDB），并提供 JSON 导出/导入。必须在界面说明：清除浏览器数据可能导致本地笔记丢失，用户需要定期导出备份。

## 3. 信源范围与分类

### 3.1 初始核心信源

先建立以下 10 个核心节点。网站资料页要允许未来新增和停用信源，不要把名字写死在页面代码中。

**个人研究者（5）**

| ID | 名称 | 主要观察方向 | 已知入口/账号线索 |
|---|---|---|---|
| `simon-willison` | Simon Willison | 模型实测、工程能力、AI 编程 | `https://simonwillison.net/`；X `simonw` |
| `nathan-lambert` | Nathan Lambert | 后训练、RL、开源模型 | `https://www.interconnects.ai/`；X `natolambert` |
| `sebastian-raschka` | Sebastian Raschka | 架构、论文、训练与推理技术 | `https://sebastianraschka.com/`；Feed 待核实 |
| `arvind-narayanan` | Arvind Narayanan | AI 评估科学、社会影响 | X `random_walker` |
| `zvi-mowshowitz` | Zvi Mowshowitz | 系统卡、安全评估、风险分析 | `https://thezvi.substack.com/`；X 入口待核实 |

**研究机构（5）**

| ID | 名称 | 主要观察方向 | 已知入口/账号线索 |
|---|---|---|---|
| `epoch-ai` | Epoch AI | 综合能力、算力、经济影响、基准审查 | `https://epoch.ai/`；X `EpochAIResearch` |
| `metr` | METR | 长程任务、自主能力、评测方法 | `https://metr.org/`；X `METR_Evals` |
| `artificial-analysis` | Artificial Analysis | 模型横评、速度、成本、质量 | `https://artificialanalysis.ai/`；X `ArtificialAnlys` |
| `arc-prize` | ARC Prize | 抽象推理、泛化、交互式任务 | `https://arcprize.org/`；X `arcprize` |
| `uk-aisi` | UK AI Security Institute | 安全评估、网络安全、风险能力 | `https://www.aisi.gov.uk/`；X `AISecurityInst` |

补充关注但不阻塞 V0.1：Sayash Kapoor、François Chollet、Dwarkesh Patel、Arena。它们可以先通过 Grok Bot 采集 X 内容，后续再建立独立档案。

**重要：** Codex 不要猜测 RSS 地址。对每个网站先检查是否存在官方 RSS/Atom。无法确认时将 `feed_url` 留空并标记 `feed_status: "needs_verification"`，不要编造订阅地址。

### 3.2 信源配置结构

建议使用 `data/sources.json`。每个信源包含：

```json
{
  "id": "simon-willison",
  "name": "Simon Willison",
  "kind": "person",
  "status": "active",
  "research_domains": ["engineering", "coding", "model-evaluation"],
  "website_url": "https://simonwillison.net/",
  "feed_url": "由 Codex 核验后填写；未核验则为 null",
  "x_handle": "simonw",
  "collection_methods": ["rss", "grok_x"],
  "evidence_style": ["hands-on-test", "code", "reproduction"],
  "known_limitations": ["个人实践样本不等同于标准化基准"],
  "relationships": [],
  "priority": "core"
}
```

## 4. Grok Bot → GitHub 的 X 采集协议

Grok Bot 是系统的 X 采集器。它负责发现和抓取 X 上目标账号的公开内容；本项目不再开发 X 登录、爬虫或 API 客户端。

### 4.1 数据交付方式

**首选：** Grok Bot 将采集结果按 JSONL 写入项目仓库：

`data/inbox/x/YYYY-MM-DD.jsonl`

每行一个 JSON 对象。可以批量追加。每次写入后提交到默认分支，触发 GitHub Actions 处理任务。

如果 Grok Bot 当前不能直接写 GitHub 仓库，先让它导出同样格式的 `.jsonl` 文件，再由用户或 Codex 手动放进上述目录提交。这个降级方式不得阻塞其余开发。

### 4.2 单条 X 记录标准结构

```json
{
  "schema_version": "1.0",
  "platform": "x",
  "post_id": "必须从帖子 ID/URL 获取；无法获取则留空并标记待检查",
  "author_handle": "simonw",
  "author_name": "Simon Willison",
  "published_at": "2026-12-23T08:30:00Z",
  "captured_at": "2026-12-23T08:45:00Z",
  "url": "https://x.com/simonw/status/1234567890",
  "text": "帖子原文，不要改写",
  "post_type": "original",
  "conversation_id": null,
  "thread_id": null,
  "thread_position": null,
  "quoted_post": null,
  "reply_to_post_id": null,
  "links": [],
  "media": [],
  "engagement": {
    "likes": null,
    "reposts": null,
    "replies": null,
    "views": null,
    "captured_at": null
  },
  "collector": "grok-bot",
  "watchlist_id": "core-ai-researchers"
}
```

### 4.3 Grok Bot 采集规则

- 只采集目标账号公开发布、且与 AI 研究、模型能力、评估方法、实验结果、技术路线、安全风险相关的内容。
- 尽量保留帖子原文，不要先做摘要再交付；摘要由 DeepSeek 分析阶段产生。
- 对长线程，保留每一条帖子及顺序；同时填写共同 `thread_id`，不要只留下最后一条或自行合并成一段。
- 对引用帖，保留引用关系、原帖 URL 和可获取的原帖内容；无法获取的字段留空。
- 严格区分 `published_at`（原始发布时间）和 `captured_at`（采集时间），统一使用 ISO 8601 UTC 时间。
- `post_id` 应从 URL 或平台元数据中提取；不可凭空生成。确实无法取得时，由入库程序用 URL 哈希作为临时去重键，并标注 `id_quality: "derived"`。
- 互动数据是采集时快照，必须记录 `engagement.captured_at`，不得当成永久数据。
- 不编造作者、时间、引用、实验数字或上下文。取不到就写 `null` 或空数组。
- 不采集私信、受限账号内容、非公开数据或绕过平台访问限制的数据。

### 4.4 自动触发机制注意事项

GitHub Actions 应监听 `data/inbox/x/**` 路径的 `push` 事件。

若 Grok Bot 通过 GitHub API/CLI 提交文件，使用只对本项目仓库授权的 Fine-grained PAT 或 GitHub App 凭证，并将凭证保存在 Grok 自己的安全密钥区。不要写入 JSONL、仓库、提示词或日志。

不要误用另一个 Actions 工作流的默认 `GITHUB_TOKEN` 来提交 X 收件箱并期待触发下一条工作流：GitHub 出于防递归机制，`GITHUB_TOKEN` 产生的大多数事件不会再触发新的 workflow。若现有 Grok 集成只能使用此类 token，则采用手动导入，或后续再增加 `repository_dispatch` 接入。

## 5. RSS/Atom 采集

### 5.1 采集频率

- 默认每 30 分钟运行一次。
- 提供 `workflow_dispatch` 手动执行入口。
- X 收件箱文件新增时，触发一次增量处理。
- 不承诺秒级实时。GitHub 定时任务和上游 Feed 均可能延迟。

### 5.2 RSS 采集逻辑

- 只读取 `data/sources.json` 中 `status: "active"` 且 `feed_url` 不为空的信源。
- 使用 `feedparser` 读取 RSS/Atom。
- 对每条内容提取：标题、原文 URL、作者、发布时间、Feed 来源、摘要/描述、采集时间。
- 以规范化 URL 为主要去重键；优先使用 Feed GUID/Atom ID，辅以 URL 哈希。
- 保留原始发布时间和采集时间，不要将采集时间冒充发布时间。
- Feed 暂时不可用时记录错误并继续处理其他信源；单一信源失败不能令整个任务失败。
- 记录最近采集状态，避免每次重新处理全部历史条目。

### 5.3 文章统一数据结构

RSS 和 X 内容最终统一为文章对象，字段至少包括：

```json
{
  "id": "稳定且唯一的内部 ID",
  "source_id": "epoch-ai",
  "source_name": "Epoch AI",
  "source_kind": "institution",
  "platform": "website",
  "content_type": "report",
  "title": "标题",
  "url": "原始 URL",
  "author": "作者或机构",
  "published_at": "ISO 8601 UTC",
  "captured_at": "ISO 8601 UTC",
  "text_excerpt": "短摘要或原始公开描述",
  "raw_text_ref": null,
  "research_domains": [],
  "importance": null,
  "evidence_type": null,
  "ai_analysis": null,
  "tags": [],
  "thread_id": null,
  "dedupe_key": "稳定去重键"
}
```

不要把大段全文塞进总索引 JSON。优先保存元数据、必要短摘录、分析结果和原文链接。若确实需要缓存文本用于分析，控制长度并遵守来源网站的使用条款。

## 6. DeepSeek API 接入

### 6.1 角色分工

- Codex：开发本项目代码。
- Grok Bot：采集 X 内容并输出标准 JSONL。
- DeepSeek API：在项目运行时分析采集到的研究内容。

不要为了接入 DeepSeek API 而修改 Codex 自身的模型配置。这里的 API 是网站数据处理流程调用的模型接口。

### 6.2 接口配置

采用 OpenAI 兼容 Chat Completions 接口：

- `base_url`: `https://api.deepseek.com`
- endpoint: `/chat/completions`
- 默认模型：`deepseek-flash`
- 可选深度模型：`deepseek-v4-pro`
- 使用 `response_format: {"type":"json_object"}` 要求结构化 JSON。

模型名称和价格可能变化，必须配置化，不要散落硬编码在多个文件中。运行时从环境变量读取：

```text
DEEPSEEK_API_KEY       必填密钥，存放在 GitHub Actions Secret
DEEPSEEK_BASE_URL      默认 https://api.deepseek.com
DEEPSEEK_MODEL         默认 deepseek-flash
DEEPSEEK_DEEP_MODEL    默认 deepseek-v4-pro
AI_ANALYSIS_ENABLED    默认 false；密钥配置后可设为 true
AI_MAX_ITEMS_PER_RUN   默认 5
AI_MAX_INPUT_CHARS     默认 12000
```

如果 `DEEPSEEK_API_KEY` 不存在或 `AI_ANALYSIS_ENABLED=false`，采集、归档、网站部署仍必须正常运行，只跳过 AI 分析并在运行日志中说明。

### 6.3 API 安全

- API Key 只保存在 GitHub 仓库 `Settings → Secrets and variables → Actions` 的 `DEEPSEEK_API_KEY`。
- 不得在前端 JavaScript、HTML、JSON、Markdown、Git 提交、错误日志中输出密钥。
- 浏览器不能直接请求 DeepSeek API。
- 不要在代码中写入真实 Key；提供 `.env.example`，其中只能放占位符。
- 为 API 调用设置超时、有限重试、退避和每次运行条数上限。
- 对 API 返回内容先 JSON 解析和字段校验，再写入数据文件；解析失败不能破坏原始文章。

### 6.4 默认分析策略

初版采用两级分析：

- 普通内容：只提取简短摘要、类型和研究主题；不追求长篇分析。
- 高价值内容：提取关键发现、验证方法、证据、局限、反例线索和后续问题。

每次运行最多分析 `AI_MAX_ITEMS_PER_RUN` 条新内容，按重要程度排序，避免 X 高频信息造成 API 成本失控。未分析的内容继续留在待分析队列，不得丢弃。

默认 `deepseek-flash`。`deepseek-v4-pro` 仅用于人工指定的深度分析任务，初版不自动批量调用。

### 6.5 AI 分析输出结构

每篇内容的 `ai_analysis` 至少具有以下结构：

```json
{
  "analysis_version": "1.0",
  "model": "deepseek-flash",
  "analyzed_at": "ISO 8601 UTC",
  "content_type": "experiment|paper|report|benchmark|commentary|interview|product-test|other",
  "research_domains": ["agent", "evaluation"],
  "importance": 1,
  "executive_summary": "不超过 120 字的中文摘要",
  "key_findings": [
    {
      "finding": "发现内容",
      "claim_type": "author_claim|reported_fact|ai_interpretation",
      "evidence_in_source": "原文中的证据描述；没有则明确写未提供",
      "source_anchor": "原文小节、图表或短引文线索；没有则 null"
    }
  ],
  "methodology": ["作者如何测试或论证"],
  "experimental_conditions": ["模型版本、样本、任务、环境等"],
  "limitations": ["作者明确承认的局限"],
  "unverified_or_unclear": ["文章没有证明或仍不清楚的部分"],
  "counter_evidence_to_seek": ["值得查找的反例或独立验证"],
  "historical_connections": ["相关历史研究或旧内容；没有可靠依据时留空"],
  "open_questions": ["下一步值得研究的问题"],
  "confidence": "low|medium|high",
  "human_review_required": true
}
```

分析提示词必须要求模型：

1. 不得补造文章中没有的数据、实验、引文、作者立场或历史联系。
2. 区分作者明确陈述和模型自己的解释。
3. 原文没有说明方法或局限时，写明“原文未说明”，不得自行脑补。
4. 不把模型厂商自报结果表述成独立验证结果。
5. 不把基准成绩直接推导成现实世界普遍能力。
6. 对争议性结论保留不确定性，并列出需要人工核验的事实。
7. 只输出符合指定 Schema 的 JSON，不附带 Markdown 代码围栏。

DeepSeek JSON Output 需要在 prompt 中明确要求 JSON，设置 `response_format`，并合理控制输出长度；代码必须处理空响应、截断、非法 JSON 和重试失败的情况。

## 7. 前端页面范围

初版以桌面端优先，同时适配手机浏览。整体风格参考研究情报仪表盘：克制、清晰、高信息密度，不做新闻门户式的大图和夸张视觉。

### 7.1 页面一：实时情报雷达（首页）

必须实现：

- 最新内容按发布时间倒序排列。
- 卡片展示：标题、信源、作者、发布时间、采集时间、类型、研究方向、重要性、简短分析。
- 区分 X 帖子/线程、博客文章、论文、机构报告、访谈。
- 筛选：人物/机构、研究方向、平台、内容类型、重要性、时间范围。
- 搜索标题、作者和摘要。
- 一键打开原文。
- 明确显示“原文发布时间”和“系统采集时间”。
- 显示最近一次成功采集时间及各信源状态。

### 7.2 页面二：人物档案

- 展示人物介绍、研究方向、主要平台、方法特征和已知局限。
- 历史内容按时间线展示。
- 支持主题筛选。
- 展示代表性内容（初版允许人工在 JSON 中标记）。
- 个人档案内容由 Markdown 文件维护，网站读取并呈现。

### 7.3 页面三：机构档案

- 展示机构定位、评测/研究方向、方法、公开合作关系和已知局限。
- 历史报告时间线。
- 允许后续添加 Benchmark 版本与指标变化记录。

### 7.4 页面四：专题研究

- 专题以 Markdown 文件维护。
- 每个专题可以关联多篇文章、人物和机构。
- 初始专题：模型能力评估、长程 Agent、后训练与 RL、抽象推理与泛化、AI 安全、模型成本与基础设施。
- 专题页面区分已知事实、不同观点、争议点、待验证问题和个人笔记。

### 7.5 页面五：能力观察

初版只展示数据记录和简单趋势图，不自动计算一个综合 AI 能力分。

指标至少允许记录：

- 指标名称与定义。
- 原始来源及 URL。
- 模型/版本。
- 数值、单位、评测日期、发布日期。
- Benchmark 版本和实验条件。
- 数据来源性质（独立评测、机构自研、厂商自报、人类偏好等）。
- 备注与局限。

不同体系的数值不得未经说明放在同一个坐标轴直接比较。例如 ECI、OECI、Arena Elo 和 METR Time Horizon 必须保持各自定义。

### 7.6 本地思考笔记

- 每条文章可以新增个人笔记：我的判断、支持证据、反对证据、疑问、下一步验证。
- 初版仅保存在浏览器本地。
- 提供 JSON 导出与导入。
- 在界面显著提示本地笔记不会自动同步到其他设备，也不会进入公开仓库。

## 8. 数据目录与文件命名

建议采用以下结构；可以微调，但需要保持职责清楚：

```text
ai-research-radar/
├── index.html
├── people.html
├── institutions.html
├── topics.html
├── trends.html
├── README.md
├── DEVELOPMENT_SPEC.md
├── .gitignore
├── .env.example
├── assets/
│   ├── css/styles.css
│   ├── js/app.js
│   ├── js/data.js
│   └── images/
├── data/
│   ├── sources.json
│   ├── articles-index.json
│   ├── collection-status.json
│   ├── inbox/
│   │   └── x/YYYY-MM-DD.jsonl
│   ├── articles/YYYY-MM.json
│   ├── analyses/ARTICLE_ID.json
│   ├── metrics/metrics.json
│   ├── people/SLUG.md
│   ├── institutions/SLUG.md
│   └── topics/SLUG.md
├── scripts/
│   ├── collect_rss.py
│   ├── ingest_x.py
│   ├── normalize.py
│   ├── analyze_deepseek.py
│   ├── build_index.py
│   └── validate_data.py
├── tests/
│   ├── test_normalize.py
│   ├── test_dedupe.py
│   └── test_x_ingest.py
└── .github/workflows/
    ├── update-content.yml
    └── deploy-pages.yml
```

目录可以按 Codex 实际实现调整，但不要把所有数据、抓取逻辑和前端展示代码塞在同一个文件。

### 8.1 原始记录与分析结果分离

原始记录不可被 AI 摘要覆盖。原始文章对象和 AI 分析对象分开存储，通过稳定 `article_id` 关联。

AI 重新分析时只更新对应分析文件，并增加 `analysis_version`、`model` 和 `analyzed_at`，不改写原文元数据。

## 9. GitHub Actions 工作流

至少实现一个内容更新工作流，支持：

- 定时运行：默认每 30 分钟。
- 手动运行：`workflow_dispatch`。
- Grok Bot 新文件触发：对 `data/inbox/x/**` 的 `push` 触发。

任务顺序：

1. Checkout 仓库。
2. 设置 Python 环境并安装最少依赖。
3. 运行 RSS 采集。
4. 读取并验证 X JSONL 收件箱。
5. 规范化并去重。
6. 对符合条件且未分析的少量新内容调用 DeepSeek（如启用）。
7. 更新数据索引和采集状态。
8. 执行数据校验与测试。
9. 将更新后的 JSON/Markdown 提交回仓库（仅有变更时提交）。
10. 部署 GitHub Pages。

可将采集与部署拆成两个 workflow，但必须保证数据更新后同一次自动链路能够完成部署，不要依赖 GITHUB_TOKEN 提交后再等待一个不会触发的 push workflow。

如果选择在同一个 workflow 里提交数据并部署，使用当前 job 生成的工作区文件直接构建和上传 Pages artifact，然后部署。不要依赖由 `GITHUB_TOKEN` 推送的 commit 再次触发 workflow。

### 9.1 权限与安全

只申请必要权限。Pages 部署按 GitHub 官方 Actions 流程设置 `pages: write` 和 `id-token: write`；内容提交步骤才申请 `contents: write`。

对 `pull_request` 等不可信触发事件，不得执行带有 DeepSeek Secret 的工作流。

## 10. 成本与用量保护

### 固定基础设施成本目标

- 不租服务器。
- 不开数据库服务。
- 不购买 X API。
- GitHub Pages 与 Actions 尽量在免费额度内使用。
- Python 依赖保持少量。

### AI API 成本保护

- 默认关闭，配置 Secret 后再由用户明确启用。
- 默认 Flash 模型。
- 每次最多分析 5 条新内容，可配置。
- 单条输入默认上限 12,000 字符，保留原始记录，分析时截断并标记。
- 同一文章已有同版本分析时跳过，不重复收费。
- 失败重试次数最多 2 次。
- 深度模型只用于人工选择的内容。
- 在 `collection-status.json` 或简报中记录本次分析条数、使用模型和估算 token（如果 API 返回）。

## 11. 质量与验收标准

### V0.1 必须通过

1. 本地可直接打开首页，不需要启动服务。
2. 页面能读取仓库 JSON 数据并正确展示。
3. 至少有 10 个信源档案配置。
4. 至少有 3 个经过核验的 RSS/Atom Feed 完成采集测试；其余未确认的 Feed 明确标记，不编造。
5. 可以导入 Grok Bot 提供的 X JSONL 文件。
6. X 线程顺序、发布时间、采集时间和原始链接均能保留。
7. 同一条 RSS/X 内容重复导入不会生成重复记录。
8. DeepSeek Key 未配置时，采集与网站仍可正常工作。
9. 配置 Key 后，可以调用 Flash 生成符合 Schema 的 JSON 分析。
10. API 错误或 JSON 解析失败不会损坏原始数据。
11. 页面可以按信源、研究方向、类型和时间筛选，并支持关键词搜索。
12. GitHub Actions 可以手动运行；定时 workflow 已配置。
13. GitHub Pages 部署文档清楚，站点能成功发布。
14. 仓库中搜索不到真实 API Key 或 Token。
15. 关键逻辑有基础自动化测试。

### V0.2 再做

- 人物/机构历史时间线增强。
- 代表作与专题关联。
- 周报自动生成。
- 能力指标趋势图。
- 本地笔记导出/导入优化。
- 人工指定文章进行 Pro 深度分析。

### V0.3 再做

- 跨信源观点冲突识别。
- 研究者长期观点变化追踪。
- 研究专题知识图谱。
- 月度认知演进报告。

## 12. 开发执行顺序

Codex 按以下顺序实施，不要一次性堆叠全部高级能力：

**Step 1：项目检查与脚手架**

检查当前目录、Git 状态、Python 版本和已有项目内容。若是空目录，初始化本项目；若已有项目，先说明如何整合，禁止覆盖无关文件。

**Step 2：静态网站和样例数据**

先完成首页、人物档案、机构档案、专题和能力观察页面的基础结构，使用少量明确标记为 `sample: true` 的样例数据。样例不得伪装成真实最新情报。

**Step 3：数据结构与导入**

实现 X JSONL 读取、规范化、去重、RSS 采集和索引更新。

**Step 4：DeepSeek 接入**

实现可关闭的 API 客户端、结构化输出校验、失败降级、调用上限和成本记录。

**Step 5：Actions 与 Pages 部署**

完成定时、手动、X 收件箱 push 三种触发；配置 Pages 自动部署。

**Step 6：测试与交付说明**

运行测试，提供本地启动/预览、GitHub 配置、Secrets 设置、Grok Bot 接入方法和发布步骤。

## 13. 用户需要配置的外部事项

Codex 不得要求用户把密钥粘贴到聊天或代码文件。开发完成后，只提示用户在相应控制台配置：

1. 创建 GitHub 仓库并启用 GitHub Pages（推荐 GitHub Actions 部署）。
2. 在 GitHub 仓库 Actions Secrets 中添加 `DEEPSEEK_API_KEY`。
3. 设置 `AI_ANALYSIS_ENABLED=true`（初期可先保持 false，完成采集验证后再开启）。
4. 在 Grok Bot 安全配置中保存仅用于该仓库的 GitHub 写入凭证（若支持直接写仓库）。
5. 告知 Grok Bot 输出 `data/inbox/x/YYYY-MM-DD.jsonl`，并遵守本规格第 4 节协议。

## 14. 官方技术文档

- GitHub Pages：<https://docs.github.com/en/pages>
- GitHub Pages 通过 Actions 部署：<https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages>
- GitHub Actions 事件触发：<https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows>
- GitHub Token 与防止递归触发：<https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/trigger-a-workflow>
- DeepSeek 首次 API 调用：<https://api-docs.deepseek.com/quick_start/your_first_api_call/>
- DeepSeek 模型与价格：<https://api-docs.deepseek.com/quick_start/pricing/>
- DeepSeek JSON Output：<https://api-docs.deepseek.com/guides/json_mode/>

**说明：** 模型别名、价格、GitHub 免费额度与平台规则可能调整。实现时应以官方文档当前信息为准，并通过环境变量保持模型配置可替换。
