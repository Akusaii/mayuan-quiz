# 📚 马原选择题自测 · Marxism Quiz

> 《马克思主义基本原理》前四章选择题刷题工具 —— **单文件网页，零依赖，双击即用，完全离线**

一个专为马原期末考试准备的**选择题自测网页**：按章节刷题、逐题解析、自动错题集，帮助你高效检验《马克思主义基本原理》前四章（含绪论）的学习成果。

<p align="center">
  <a href="https://Akusaii.github.io/mayuan-quiz/"><strong>🚀 在线体验 →</strong></a> · GitHub Pages 部署，手机/电脑即开即用
</p>

| | |
|---|---|
| 🎯 题库范围 | 绪论 + 第一~四章（哲学基本问题、唯物辩证法、认识论、唯物史观、资本主义） |
| 📝 题量 | 80 道选择题，每题附**详细解析** |
| 🔁 错题集 | 答错自动收录，重练答对自动移出，支持单题管理 |
| 🚀 使用方式 | 下载 `index.html` 双击打开，或部署到 GitHub Pages 在线使用 |
| 🔒 隐私 | 纯前端运行，成绩与错题只保存在浏览器本地，不上传任何数据 |

---

## ✨ 功能特性

- **按章节测试**：绪论（9 题）、第一章 世界的物质性（19 题）、第二章 实践与认识的规律（16 题）、第三章 人类社会及其发展规律（17 题）、第四章 资本主义的本质及其发展规律（19 题），一键进入任意章节
- **全章混合模式**：全部 80 题随机抽取，检验整体掌握水平
- **乱序出题**：每次测试题目顺序随机打乱，避免死记位置
- **即时判分 + 逐题解析**：提交后立即显示正误、正确答案与知识点解析
- **📕 错题集**：
  - 答错的题自动收录（记录答错次数与最近时间）
  - 重练答对后**自动移出**错题集
  - 按章节分组浏览，可单题「重练本题」「移出」，一键「全部重练」或「清空」
- **成绩统计**：正确率环形图 + 个性化复习建议（<60% 建议重读笔记 / 60–80% 错题重练 / >80% 挑战全章混合）
- **离线可用**：无任何外部依赖（不引用 CDN、字体、API），单文件即完整应用

## 🚀 快速开始

### 方式一：本地使用（最简单）

1. 下载 [`index.html`](index.html)
2. 双击用浏览器打开，即可开始刷题

### 方式二：GitHub Pages 在线使用

1. Fork 本仓库
2. 仓库 `Settings → Pages → Build and deployment → Deploy from a branch`
3. 选择 `main` 分支 + `/ (root)` 目录，保存
4. 数秒后即可通过 `https://<你的用户名>.github.io/<仓库名>/` 访问

> 如果这个工具对你的期末复习有帮助，请点个 **⭐️ Star** 支持一下，让更多同学看到它 🙏

---

## 🛠 项目结构

```
mayuan-quiz/
├── index.html        # 单文件应用（构建产物，直接使用）
├── data/             # 题库源数据（Markdown，便于维护/贡献）
│   ├── ch0-xulun.md
│   ├── ch1-world-materiality.md
│   ├── ch2-practice-knowledge.md
│   ├── ch3-human-society.md
│   └── ch4-capitalism.md
├── tools/
│   ├── build.py        # 题库 → index.html 生成脚本（Python 标准库，零依赖）
│   ├── build_quiz.py   # ✨ 通用生成器：任意课程的题库 → 刷题网站（见下节）
│   └── sample-bank/    # ✨ 通用生成器的示例题库（2 章）
└── skill/
    └── quiz-site-generator/   # ✨ AI Agent skill：丢课件给 AI，自动出题建站
        ├── SKILL.md
        ├── scripts/build_quiz.py
        └── references/（题库格式文档 + 示例题库）
```

修改题库后重新生成：

```bash
python tools/build.py                 # 生成 ../index.html
python tools/build.py --out foo.html  # 或输出到指定路径
```

## 🛠 通用生成器：用你自己的课件生成刷题网站

本仓库内置了一个**通用题库生成器** `tools/build_quiz.py`：把任何课程的题库（Markdown，格式见下方约定）喂给它，就能生成一个独立可用的刷题网站（章节选择 / 乱序答题 / 即时判分解析 / 错题集 / 成绩统计），与本项目一样**零依赖、单文件、离线可用**。

```bash
# 用法：指定题库目录、输出路径、网站标题
python tools/build_quiz.py --data 题库目录 --out site.html --title "课程名" --sub "一句话简介"
```

**题库格式**（每个文件 = 一个章节，建议 `01-`、`02-`… 前缀命名保证顺序；每题）：

```markdown
**1.** 题干（　）
- A. 选项一
- B. 选项二
- C. 选项三
- D. 选项四

<details><summary>答案</summary>【答案：A】　【解析：这里写知识点讲解……】</details>
```

- 文件首行 `# 章节名` 会显示在网页的章节卡片上（没有则用文件名）
- 答案与解析也兼容 `**答案：X**` `**解析：…**` 写法
- 完整格式说明见 [`skill/quiz-site-generator/references/quiz-format.md`](skill/quiz-site-generator/references/quiz-format.md)，示例题库见 [`tools/sample-bank/`](tools/sample-bank/)

**配套 AI Agent skill**（[`skill/quiz-site-generator/`](skill/quiz-site-generator/)）：把它装进你的 AI 助手（放到 `~/.agents/skills/` 即可），之后只需丢给它一份课件 PDF/PPT，它就会自动提取知识点、按章节出题并生成刷题网站，全程不用写代码——本项目就是这么产生的。

📦 想直接安装？下载 [`quiz-site-generator.skill`](quiz-site-generator.skill) 放入 `~/.agents/skills/` 即可。

## 📖 题库来源

题目依据《笔记3-知识点总结-23级》（马克思主义基本原理复习笔记）前四章知识点整理，仅用于学习复习。若内容有误，欢迎提交 Issue 或 PR 指正。

## 🤝 贡献指南

- **补充题目**：按 `data/` 中现有格式（或 [`quiz-format.md`](skill/quiz-site-generator/references/quiz-format.md) 约定）在对应章节文件末尾追加，并运行 `tools/build.py` 重新生成
- **新课程刷题站**：用 [`tools/build_quiz.py`](tools/build_quiz.py) 通用生成器 + 示例格式，欢迎提交新题库目录
- **报告错误**：请指明章节、题号与错误内容
- **功能建议**：欢迎提交 Issue 讨论（如增加简答题模式、学习曲线统计、导出成绩等）

## 📄 License

[MIT](LICENSE)
