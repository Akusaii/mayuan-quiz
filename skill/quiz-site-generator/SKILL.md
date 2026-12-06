---
name: quiz-site-generator
description: 把上课课件、知识点笔记转成可答题的选择题刷题网站（单文件 HTML）。当用户提供 PDF/PPT/Word/文本课件、知识点总结或口述考点，并要求"生成刷题网站""做个自测网页""做成可答题的选择题页面""按章节出题做网页"等时使用。工作流：提取课件内容 → 按章节编写选择题题库（Markdown）→ 运行 scripts/build_quiz.py 生成单文件答题网站（含章节选择、乱序答题、即时判分解析、错题集、成绩统计），可部署到 GitHub Pages 分享。
---

# 课件 → 选择题刷题网站生成器

把任意课程的知识点转成可答题的单文件网站。网站无网络依赖，双击即用，也可部署到 GitHub Pages。

## 流程

1. 获取课件内容
2. 按章节整理知识点并编写题库（Markdown）
3. 运行 `scripts/build_quiz.py` 生成网站
4. 校验并交付

## 1. 获取课件内容

- **PDF / PPT / Word**：用 office 转换或文本提取读取正文。若 PDF 提取出乱码或为扫描件，告知用户提取受限，请其提供可复制的文本版（或直接口述知识点）。
- **Markdown / 纯文本**：直接使用。
- **口述**：把要点整理为结构化知识点再出题。

## 2. 编写题库

- 按课件原有章节分章；课件无明确章节时按主题分 2～6 章。
- 每章至少 10 题。题目必须基于课件事实，不得编造；拿不准的考点跳过并在交付时说明。
- 每个章节一个 `.md` 文件，放同一目录（建议工作区下新建 `data/`）；章节顺序按文件名排序，建议用 `01-`、`02-` 前缀。
- 题库格式**必须**严格遵循 references/quiz-format.md——生成器用正则精确解析，改格式会导致题目丢失或解析失败。

## 3. 生成网站

```bash
python scripts/build_quiz.py \
  --data <题库目录> \
  --out <输出.html> \
  --title "课程名" \
  --sub "一句话简介（缺省自动生成）"
```

- 运行环境 Python 3；中文输出需设置 `PYTHONIOENCODING=utf-8`（Windows 控制台）。
- 文件首行 `# 标题` 会覆盖文件名为章节名；`> 副标题` 引用行作为章节卡片描述。
- 输出单文件 HTML：首页章节卡片 + 全章混合 + 错题集 + 答题即时判分解析 + 成绩环形图。
- 错题集按 `--title` 隔离存储（不同课程互不串数据）。

## 4. 校验并交付

- 生成日志打印每章题数与总数，核对与题库文件一致。
- 校验内嵌 JS 语法（node 可用时）：

```bash
python -c "import re; html=open(r'<输出.html>',encoding='utf-8').read(); open('_check.js','w',encoding='utf-8').write(re.search(r'<script>(.*?)</script>',html,re.S).group(1))"
node --check _check.js
```

- 删除临时 `_check.js`，向用户 present 生成的 HTML 文件。
- 若用户想分享：提示可推送到 GitHub 并启用 GitHub Pages，或直接打开本地文件使用。

## 边界

- 只生成四选一单选题。
- 解析与答案基于课件原文，避免过度发挥；课件缺失的考点不要硬编。
