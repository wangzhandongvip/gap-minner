# GapMinner · AI 研究缺口挖掘助手

面向研究生的本地网页工具：上传 10–100 篇 PDF → 解析并抽取原文证据 → 识别 6 类研究缺口 → 生成带证据的候选选题 → 研究设计 → 报告工作台。

- 学号：2026210438
- 姓名：王占东
- 构建：build `20261130-2235` / 版本：server `v0.5.0` + 前端 `v0.7`
- GitHub 仓库：https://github.com/wangzhandongvip/gap-minner
- 原型公网演示（GitHub Pages）：https://wangzhandongvip.github.io/gap-minner/
- 验收状态：**通过（MVP 三权分立验收，用户 2026-11-30 终裁放行）**（`tests/report.md` 23 条用例 + Accept 独立验收结论）

## 目录

```text
├── 01-需求确认清单.md
├── 02-产品形态说明书.md
├── 03-竞品分析报告.md
├── 03-定位图.html            # 产品定位图
├── 04-PRD.md                 # PRD 最新版 v0.3
├── 04-PRD（含所有版本）.md    # v0.1–v0.3 合并版（评审对照版本演进）
├── 05-原型/                  # 交互原型（index.html）、试用脚本、试用记录、运行截图（screenshots/）
├── 06-开发计划.md
├── 06-mvp/                   # 可运行代码（Python 后端 + 单文件前端）
│   ├── server.py / index.html / demo_result.json
│   ├── 测试报告.md / 验收报告.md   # MVP 测试与验收结论
│   ├── pypdf/                # 内置 PDF 解析库，无需 pip install
│   └── README.md             # 代码级说明
├── docs/                     # GitHub Pages 静态页（index.html=真实界面静态演示版、prototype.html、positioning.html）
├── tests/                    # 测试报告与自检（report.md、self-check.md）
├── versions/                 # 版本快照（回滚用）
├── CHANGELOG.md              # 版本对照表与变更记录
├── dialog.md                 # 决策台账（过程记录）
├── 提交说明.md
└── CLAUDE.md                 # 项目工作纪律
```

## 运行 MVP（本地）

```bash
cd 06-mvp
python server.py
```

浏览器打开 `http://127.0.0.1:8000`。

- **无 Key 演示**：点侧栏「演示数据」，用内置 5 篇示例走完 6 步全流程（结果标注「演示数据」）。
- **真实分析**：设置页填写 DeepSeek API Key（存储于 Windows 凭据管理器，不写入仓库文件）；首次分析前会显示隐私与成本提示（预算默认 ¥10）。
- 部署注入方式：环境变量 `DEEPSEEK_API_KEY`（如 Codespaces Secrets）。

## 测试与验收

```bash
# 测试证据
tests/report.md      # 23 条用例：Test 独立设计 + 主会话代跑逐条原始输出
tests/self-check.md  # P1–P14 项目层自测
CHANGELOG.md         # 版本对照与变更记录
versions/            # 回滚快照（server_v0.4_1130.py、index_v0.6_1130.html 等）
```

## 数据与安全

- `data/`、`uploads/`、`key.txt`、`*.env` 均被 .gitignore 排除，**仓库不含任何密钥与用户数据**（git 全历史已核验无 Key 提交记录）。
- API Key 分层读取：环境变量 → Windows 凭据管理器 → AES 加密文件；不打印、不写日志、不进导出。
- 清除本地数据（设置页）可移除 PDF 副本、解析缓存、项目记录与 Key。

## 回滚方法

从 `versions/` 复制目标快照回原位置并去掉版本与日期后缀，例如：

```bash
cp versions/server_v0.4_1130.py 06-mvp/server.py
cp versions/index_v0.6_1130.html 06-mvp/index.html
```

## 说明

- 版本管理以 `versions/` 快照 + `CHANGELOG.md` 为准；git 仅作托管与发布。
- GitHub Pages 发布的是**静态演示版**（`docs/`）：真实 v0.7 界面 + 内置 5 篇示例数据离线可用（演示模式 6 步全流程可点）；另有**在线简化版分析**（自带 Key、浏览器直连 DeepSeek，≤20 篇 PDF，缺口→选题→研究设计迷你管线，接入 6 步向导）。完整 6 步管线（含证据抽取与报告）需本地运行（与 PRD 的本地单机定位一致）。
- 未提交：`node_modules/` 无（Python 项目）、`data/`、`uploads/`、`__pycache__/`、备份目录。
