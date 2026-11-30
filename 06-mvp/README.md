# GapMinner · MVP v0.4

本地可运行的「文献 → 证据 → 缺口 → 选题 → 研究设计 → 报告」MVP。依据 `04-PRD.md` v0.3 的 **P0 T1–T15** 实现；P1 功能只保留「P1 规划中」占位，不做假功能。

- 架构：Python 3 标准库 `http.server` + 单页前端（`index.html`），本地默认仅监听 `127.0.0.1:8000`；业务逻辑零第三方依赖，PDF 解析用的 `pypdf` 已内置于 `pypdf/` 随仓库分发；支持通过环境变量部署到云端（见「一、2 启动」）。
- LLM：DeepSeek（OpenAI 兼容 `https://api.deepseek.com/chat/completions`，`urllib` 直连，不引 SDK）。
- PDF 解析：优先系统命令 `pdftotext`（poppler，按页抽取）；**未安装 poppler 时自动回退纯 Python 的 `pypdf`**，按页抽取并以 `\f` 分隔，输出格式与 `pdftotext` 对齐。因此 Windows / Linux / Codespaces 均无需安装系统工具即可解析。扫描版/无文本层按 PRD E4 标注跳过；公式、表格与图片内容不保证解析。
- Key 存储（PRD §6.6）：Windows 凭据管理器（stdlib ctypes）；不可用时 AES-256-CTR+HMAC 加密本地文件（密钥由机器标识 PBKDF2 派生）；`key.txt` 仅作旧格式一次性导入通道。
- 可答性过滤（PRD §12.4）：候选缺口 → 3–5 个检索问句 → 批内 top-k 段落检索 → 被直接回答的候选过滤（留审计记录）→ 保留缺口附「未答证据」。
- 存储：`uploads/` 存 PDF 副本；`data/` 存解析缓存、上传索引与设置；每个项目的结果独立保存于 `data/projects/<id>.json`，`data/projects.json` 为项目索引与活动项目指针。
- 导出：Markdown 由后端生成真实文件；Word 为前端 HTML `.doc`；PDF 走浏览器打印（A4、2.5cm 页边距）。

## 一、运行方法

### 1. 环境

- Windows 11（亦可在其他桌面系统运行，但本项目只在 Windows 11 验证目标内）。
- Python 3.10+（本机为 3.15.2），业务逻辑只用标准库。
- **PDF 解析无需安装任何依赖**：`pypdf`（BSD-3-Clause，许可证见 `pypdf/LICENSE`）已内置在项目根目录，Windows / Codespaces / 直接 clone 后开箱即用。可选增强：`pip install -r requirements.txt`（仅当内置目录缺失或想装系统级 poppler 时才需要）。

- PDF 解析二选一，**程序自动选择，无需手动配置**：
  1. 优先 `pdftotext`（poppler）。可用 `pdftotext -v` 检查；Windows 下也会自动探测
     `C:\Program Files\poppler\Library\bin\pdftotext.exe` 等常见位置。
  2. 找不到时自动回退内置的 `pypdf/`（纯 Python），适合 Codespaces、无管理员权限的机器。
  另外 `find_pdftotext()` 不再缓存「查不到」的结果，运行中装上 poppler 后无需重启即可生效。
- 排障提示：若仍报 E8，错误信息会打印**当前运行解释器的完整路径**，请确认依赖装在这个解释器上（本机曾出现 WorkBuddy 内置 Python 3.13 与 `C:\Python315` 3.15 并存、包装错环境的情况）。

- 浏览器：Chrome / Edge 最新稳定版，桌面分辨率 1280×900 以上。

### 2. 启动

在 `06-mvp/` 目录执行：

```bash
python server.py
```

看到 `Local only: http://127.0.0.1:8000` 后，用浏览器打开：

```text
http://127.0.0.1:8000
```

本地模式下服务只接受 `Host` 为 `127.0.0.1` / `localhost` 的请求。停止服务按 `Ctrl+C`。

**云端部署（可选）**：`server.py` 会读取环境变量。平台注入 `PORT` 时自动绑定
`0.0.0.0:$PORT` 并放开 Host 白名单；也可用 `HOST` 显式指定绑定地址、用
`GAP_PUBLIC=1` 强制放开白名单。不设置任何环境变量时，行为与本地版完全一致。
不配 Key 时可走演示模式（读取仓库内 `demo_result.json`，无需 Key 与网络）。
公开环境一旦配 Key，任何能打开链接的人都能触发分析消耗额度，请按下面第 3 节
用 Secret 注入并把预算调低，评审结束立即停止服务。

### 3. 配置 DeepSeek Key

Key 一律不进 Git：`.gitignore` 已排除 `key.txt`、`secret_key.bin`、`.env*`、`data/`、
`uploads/`，仓库从不跟踪任何密钥文件。四种方式按场景选用：

| 场景 | 做法 | 是否落盘 | 是否进仓库 |
|---|---|---|---|
| 本地（最省事） | 把 Key 明文写入 `06-mvp/key.txt` 一行 | 是（明文） | 否，已忽略 |
| 本地（推荐） | 首页 → 设置 → 输入 Key → 保存 | 加密（凭据管理器 / `data/secret_key.bin`） | 否 |
| Codespace（推荐） | 仓库 Settings → Secrets and variables → **Codespaces** → New repository secret，名称 `DEEPSEEK_API_KEY`，值填 Key；重启 Codespace | **否** | **否** |
| Codespace（临时） | 终端 `printf 'sk-xxx' > key.txt` | 是（明文，删容器即消失） | 否 |

`server.py` 读取顺序：**环境变量 `DEEPSEEK_API_KEY`（或 `GAP_DEEPSEEK_KEY`）→
Windows 凭据管理器 → AES 加密文件 → `key.txt` 一次性导入**。环境变量由 GitHub 加密
托管、只存在于容器内存，不会写进容器磁盘、不会回显到网页设置页，因此是公开
Codespace 唯一推荐的方式。存在环境变量时，设置页的「保存 / 清除 Key」会返回提示
「由环境变量注入，网页不能修改或清除」，需到 Codespace Secrets 中删除。

**界面设置页**：首页 → 设置 → 输入 Key → 保存设置 → 可点「校验」（调用 `/models`，不回显明文）。保存后按以下顺序加密存储：

1. **Windows 凭据管理器**（目标名 `GapAI.DeepSeekKey`，本机账户可见；stdlib ctypes 实现，零新依赖）；
2. 凭据管理器不可用时，**AES-256-CTR+HMAC 加密文件** `data/secret_key.bin`（密钥由机器标识 `MachineGuid` 经 PBKDF2 派生，纯标准库实现）。

**旧格式导入**：若存在 `06-mvp/key.txt`（旧版明文文件），程序首次读取时会把其中的 Key 一次性迁移到凭据管理器/AES 存储；迁移后 `key.txt` 不再被读写，但文件保留（可在「清除本地数据」中随 Key 一并删除）。**本地与 Codespace 是两个独立环境，本地的 `key.txt` 不会同步到 Codespace**，需分别配置。

**`no_key` / E10「未配置 DeepSeek API Key」排查**：`/api/status` 返回 `has_key=false`、
设置页 `key_status=none`，都表示当前进程确实没读到 Key（不是界面显示问题）。按顺序自查：

1. 文件是否放在 **`06-mvp/key.txt`，与 `server.py` 同目录**（不是仓库上级目录、不是桌面）；
2. 内容是否为**单行纯 Key**，不含引号、空格、注释；用记事本另存时选「UTF-8」而非
   「带 BOM 的 UTF-8」（读取层已用 `utf-8-sig` 兼容 BOM，旧进程需重启才生效）；
3. 环境变量只在**进程启动时**注入：Codespace Secret 改动后必须停止并重启 Codespace；
4. 本地与 Codespace 是两套独立环境，需分别配置。

配置成功后设置页 `key_status` 会变为 `credential` / `aes` / `legacy` / `env` 之一。

安全约定：

- Key **不打印、不写日志、不导出、不进版本快照、不进 Git**；错误信息与测试输出不含 Key。
- 设置页只显示掩码（如 `sk-****abcd`），不回显完整 Key。
- 清除：设置页「清除已保存 Key」会同时删除凭据管理器条目、`data/secret_key.bin` 与旧 `key.txt`；环境变量注入的 Key 不受影响，须在 Codespace Secrets 中删除。
- 网络请求只在 Authorization 头携带 Key，仅发往 `api.deepseek.com`。
- **公开端口风险**：评审期间把设置页「预算」调低（如 ¥1），交完立刻停止 / 删除 Codespace。

## 二、两种入口

### 1. 真实分析（需 Key 与网络）

1. 首页「新建项目」→ 输入项目名称（可留空）→ 选择 10–100 篇 PDF（单篇 ≤50MB、单批 ≤500MB、≤200 页）。
2. 逐篇上传与校验：非 PDF、超大、重复哈希、加密、扫描版、超页会逐条标注并跳过。
   - E5「重复」按**文件 SHA-256 哈希**判定，不看文件名或标题；且要求索引里那条旧记录
     的 PDF **仍在磁盘上**。若 `uploads/` 被清空（清除本地数据 / 容器重启）而
     `data/uploads.json` 还留着记录，这些「幽灵记录」不再判重，重新上传会自动覆盖
     并修复索引，避免整批被误判为重复、随后又报 E8「文件不存在」。
3. 解析确认（门 A）：查看可解析/部分解析/失败数量，剔除无关文献，可填领域/主题提示，查看成本估算。
4. 首次分析前阅读隐私与成本提示并确认。
5. 后端按阶段执行：摘要级抽取 → 主题聚类 → 重点文献 Top N（15 或 20% 取小）→ 全文证据抽取 → 6 类缺口 → 可答性过滤（PRD §12.4）→ 证据绑定。进度弹窗显示真实阶段、成本、预计剩余时间，可取消；关闭弹窗后分析继续。
6. 缺口（门 B）→ 选题（门 C）→ 研究设计（门 D）→ 报告工作台（门 E）。
7. 工作台可保留/排除/恢复、标记已核验、查看原文页；导出 Markdown / Word / PDF。

### 2. 演示模式（无 Key / 断网可走）

首页「示例体验（5 篇）」加载 `demo_result.json`：

- 5 篇内置示例文献、预生成的 8 条缺口、8 条选题、8 份研究设计、36 条证据。
- 全程标注「演示数据」；不代表对用户文献的真实分析。
- 不缓存用户真实结果；与真实数据隔离。
- 演示模式下「快速路径」「工作台」「三格式导出」均可体验；不会调用 DeepSeek。

## 三、成本与预算

- 默认预算：¥10 / 60 篇；PRD 参考上限 ¥18 / 100 篇；单次重生成目标 ≤¥0.5（P1 的重生成尚未实现）。
- 估算：输入 token ≈ 中文字符/1.5 + 英文字符/4；输出按各阶段模板上限估；按 DeepSeek 单价（默认输入 ¥2/百万 tokens、输出 ¥8/百万 tokens）计算，并乘 1.25 安全系数；误差约 ±30%。
- 运行中累计实际 token 与成本；达到预算 80% 警告，超过 100% 暂停并保留进度。
- 界面显示估算/累计；最终以 DeepSeek 账单为准。
- 演示模式成本为 0。

## 四、数据、隐私与清除

- 本机保存：`uploads/`（PDF 副本）、`data/parsed_docs.json`（按页解析缓存）、`data/uploads.json`、`data/projects.json`（项目索引与活动项目）、`data/projects/<id>.json`（各项目结构化结果与工作台状态）、`data/settings.json`（预算/隐私同意等）、`data/secret_key.bin`（仅当凭据管理器不可用时的 AES 加密 Key）。
- 迁移：启动时自动把旧版 `data/last_run.json` 与 `data/last_run_m0_1129.json` 导入为独立项目（幂等；旧文件保留不删除）。
- 网络载荷：只发送分析所需文本（标题、摘要、正文片段、可选领域提示）；不发送本地路径、用户名、系统信息。
- 云端处理：文献内容会交由 DeepSeek 云端处理；请勿上传未公开、敏感或涉密材料。
- 云端留存：**清除本地数据不等同于删除 DeepSeek 云端副本**；云端留存/训练政策以 DeepSeek 官方为准。
- 清除本地数据：设置 → 清除本地数据 → 二次确认。默认同时删除 Key（凭据管理器条目 + `data/secret_key.bin` + 旧 `key.txt`）；也可取消勾选保留 Key。清除后不可恢复。
- 单 active run：同一时间只允许一个分析；第二个分析会提示等待或取消；不同 run 用 run_id 隔离。
- 历史项目：首页项目列表展示名称/创建/更新/阶段状态/文献数/缺口数/成本，可打开继续或删除；删除项目不移除已上传文献与解析缓存（供其他项目复用）。PDF 副本缺失时，查看原文会提示重新上传/关联。

## 五、三格式导出

- **Markdown**：后端生成 `.md`，含 YAML front matter、三层结构、证据附录、缺口分布表、AI 声明、相对缺口声明、低置信标记、文献清单。
- **Word**：前端生成 HTML `.doc`（Word 可直接打开），含标题、摘要、目录、6 类缺口、选题、研究设计、证据附录、分布图、声明；中文使用宋体/系统字体。
- **PDF**：前端把报告写入打印视图，调用浏览器打印；在打印对话框选择「另存为 PDF」。页边距 2.5cm，含同一套内容。
- 导出范围：全部（不含已排除）/ 仅保留 / 仅已核验 / 单条（当前选中，含其子项）。
- 文件名：`缺口报告_<YYYYMMDD>_<HHMM>_<run短ID>.<md|doc|pdf>`。

## 六、错误与恢复（20 类）

界面「说明 → 错误与恢复（20 类）」列出 E1–E20 的用户文案与恢复路径；后端 `GET /api/errors` 提供同一份目录，便于测试逐类注入。

关键行为：

- 重试上限：API 类最多 3 次（指数退避 2s/4s/8s）；非 JSON 最多 1 次；导出最多 2 次。
- 已完成结果不丢：分析中断/取消/超预算时保存已有阶段结果。
- 0 缺口是合法结果（E17）：显示「当前文献集中未发现达到证据门槛的缺口」，可查看低置信候选或补充文献；不诱导硬造缺口。
- 低置信标「证据不足」（E16）；未匹配引文标「待核验」（E15）。

## 七、目录结构

```text
06-mvp/
  server.py            # 后端：HTTP API、流水线、导出、设置、Key 加密存储、§12.4 过滤
  index.html           # 前端：6 步向导 + 轻量工作台
  demo_result.json     # 演示模式：5 篇示例的预生成结果
  key.txt              # 旧格式 Key 导入通道（不提交、不分享、不进快照；迁移后不再读写）
  uploads/             # 上传的 PDF 副本（运行时生成）
  data/                # 解析缓存、上传索引、设置（运行时生成）
    projects.json      # 项目索引：活动项目指针、迁移映射、项目元数据（运行时生成）
    projects/          # 每个项目一个 <id>.json 结果文件（运行时生成）
  README.md
```

## 八、API 一览（本地）

| 方法 | 路径 | 用途 |
| --- | --- | --- |
| GET | `/api/status` | 应用状态、Key 状态与掩码（key_status/key_mask）、预算、活动项目与项目数、当前项目摘要、分析进度 |
| GET | `/api/progress` | 当前分析进度/阶段/成本/预计剩余（含 project_id） |
| GET | `/api/projects` | 项目列表（元数据 + 活动项目） |
| POST | `/api/projects` | 新建项目（名称可选；新建即设为活动项目） |
| POST | `/api/projects/open` | 打开项目并设为活动项目 |
| DELETE | `/api/projects/<id>` | 删除项目（保留文献与解析缓存） |
| GET | `/api/result` | 当前活动项目的结构化结果 |
| GET | `/api/demo_result` | 演示结果（强制标记 demo） |
| GET | `/api/errors` | 20 类错误目录 |
| GET | `/api/settings` | 设置（Key 只返回状态与掩码，不回显） |
| GET | `/api/doc_page?doc_id=&page=` | 原文页文本（定位证据） |
| GET | `/api/pdf?doc_id=` | 本地 PDF 副本 |
| POST | `/api/upload?name=` | 原始 PDF 二进制上传（非 multipart） |
| DELETE | `/api/upload?id=` | 移除上传文件 |
| POST | `/api/parse` | 解析上传文件、去重、返回清单与估算 |
| POST | `/api/analyze` | 启动分析（需 privacy_accepted；单 active run） |
| POST | `/api/topics` | 为选中缺口生成选题 |
| POST | `/api/designs` | 为选中选题生成研究设计 |
| POST | `/api/run_update` | 工作台保留/排除/已核验与选择同步 |
| POST | `/api/run_invalidate` | 下游失效（gaps/topics） |
| POST | `/api/export_markdown` | 生成 Markdown 文件 |
| POST | `/api/settings` | 保存预算/隐私/Key（写入凭据管理器/AES）；`clear_key` 删除全部 Key 存储 |
| POST | `/api/check_key` | 用 `/models` 校验 Key（不保存） |
| POST | `/api/clear` | 清除本地数据（可含 Key） |
| POST | `/api/cancel` | 请求取消当前分析 |

## 九、已知限制（P0 范围）

- 不做 OCR：扫描版/无文本层按 E4 跳过；公式、表格、图片内容不保证解析。
- 可答性过滤（PRD §12.4）已实现：检索问句 + 批内 BM25 式关键词段落检索（非向量检索）+ LLM 可答性判定；被直接回答的候选缺口过滤并留审计记录。
- 重点文献按可解析字符数排序（Top 15 或 20% 取小），不是语义相关性排序。
- 主题聚类优先 LLM，失败时关键词兜底。
- 只在 Windows 11 + Chrome/Edge 桌面端验证；不支持移动端/Safari。
- P1 未实现：题录/DOI/检索式导入、缺口排序、选题评分、综述草稿、研究脉络图、排序/重生成/版本历史、研究设计评分。
- PowerPoint/其他格式导出不在范围。

## 十、免责声明

本工具输出为 AI 初稿，须人工核验。缺口是**批内相对缺口**，不代表全球研究空白；证据匹配状态为「未匹配」的条目须回溯原文核验。请勿把本工具输出直接作为学术结论；引用格式、数据可得性与研究伦理须由使用者复核。

## 十一、版本

- 当前：README v0.4（2026-11-30）；MVP 代码 `server.py` v0.4、`index.html` v0.3、`demo_result.json` v0.2、`M0-spike-记录.md` v0.2。
- 版本快照与回滚方法见根目录 `CHANGELOG.md` 与 `versions/`。
