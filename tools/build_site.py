#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成《未寄出的信》在线阅读站点。

用法:
    python tools/build_site.py

输入:
    ../正文/第NN章_*.md    （小说正文章节）
    ../简介.md             （书籍简介）

输出:
    index.html                          （封面 + 简介 + 目录）
    chapters/第NN章_标题.html           （每章一个页面）
"""
import re
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent   # site/
SRC = BASE.parent / "正文"                       # 小说源正文目录
INTRO = BASE.parent / "简介.md"
OUT_DIR = BASE / "chapters"

SITE_TITLE = "未寄出的信"
SITE_SUBTITLE = "有些信，她这一生都没能寄出。"


def parse_md(text: str):
    """把 markdown 拆成标题 + 段落列表。"""
    lines = text.splitlines()
    title = ""
    if lines and lines[0].startswith("# "):
        title = lines[0][2:].strip()
        lines = lines[1:]
    paras = [p.strip() for p in re.split(r"\n\s*\n", "\n".join(lines)) if p.strip()]
    return title, paras


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def chapter_num(path: Path) -> int:
    m = re.search(r"第(\d+)章", path.stem)
    return int(m.group(1)) if m else 0


def esc_attr(s: str) -> str:
    return esc(s).replace('"', "&quot;")


def paragraph_html(p: str) -> str:
    return f"    <p>{esc(p)}</p>"


def chapter_page_html(index: int, total: int, num: str, title: str, paras,
                      prev_path, next_path):
    prev_link = f'<a class="btn" href="{esc_attr(prev_path)}">← 上一章</a>' if prev_path else \
        '<span class="btn disabled">已是第一章</span>'
    next_link = f'<a class="btn" href="{esc_attr(next_path)}">下一章 →</a>' if next_path else \
        '<span class="btn disabled">已是最后一章</span>'
    body = "\n".join(paragraph_html(p) for p in paras)
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{esc(title)} - {SITE_TITLE}</title>
<meta name="description" content="{esc_attr(title)} · {SITE_TITLE}在线阅读">
<link rel="stylesheet" href="../assets/style.css">
</head>
<body>
<div class="progressbar" id="progressbar"></div>
<header class="topbar">
  <a class="brand" href="../index.html">{SITE_TITLE}</a>
  <span class="chapter-tag">{esc(num)}</span>
  <div class="fontctl">
    <button type="button" data-size="-1" title="减小字号">A−</button>
    <button type="button" data-size="0" title="默认字号">A</button>
    <button type="button" data-size="1" title="增大字号">A+</button>
  </div>
</header>
<main class="chapter">
  <h1>{esc(title)}</h1>
  <div class="chapter-body">
{body}
  </div>
</main>
<footer class="footnav">
  {prev_link}
  <a class="btn" href="../index.html">目录</a>
  {next_link}
</footer>
<script src="../assets/app.js"></script>
</body>
</html>
"""


def index_html(total: int, intro_paras, items, last_read_html):
    """items: list of (num, title, path)"""
    toc_lines = []
    for i, (num, title, path) in enumerate(items, 1):
        digits = re.sub(r"\D", "", num)
        toc_lines.append(
            f'    <li><a href="chapters/{esc_attr(path)}" data-num="{i}">'
            f'<span class="toc-num">{esc(digits)}</span>{esc(title)}</a></li>'
        )
    toc = "\n".join(toc_lines)
    intro_body = "\n".join(paragraph_html(p) for p in intro_paras)
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{SITE_TITLE} - 在线阅读</title>
<meta name="description" content="《{SITE_TITLE}》{SITE_SUBTITLE} 在线阅读，共{total}章。">
<link rel="stylesheet" href="assets/style.css">
</head>
<body>
<main class="cover">
  <header class="cover-head">
    <h1>《{SITE_TITLE}》</h1>
    <p class="subtitle">{esc(SITE_SUBTITLE)}</p>
  </header>

  <section class="intro">
    <h2>简介</h2>
    <div class="intro-body">
{intro_body}
    </div>
  </section>

  <div class="resume" id="resume" hidden></div>

  <section class="toc">
    <h2>目录</h2>
    <ol class="toc-list">
{toc}
    </ol>
  </section>

  <footer class="site-footer">《{SITE_TITLE}》· 共 {total} 章 · 手写生成 · 仅用于阅读</footer>
</main>
<script src="assets/app.js"></script>
</body>
</html>
"""


def main():
    files = sorted(SRC.glob("第*章_*.md"), key=chapter_num)
    if not files:
        sys.exit(f"未在 {SRC} 找到章节文件")
    total = len(files)

    items = []  # (num, title, html_filename)
    for f in files:
        title, _ = parse_md(f.read_text(encoding="utf-8"))
        num = f.stem.split("_")[0]  # 如 第01章
        items.append((num, title, f.stem + ".html"))

    OUT_DIR.mkdir(parents=True, exist_ok=True)

    # 章节页
    for i, (f, (num, title, hname)) in enumerate(zip(files, items)):
        _, paras = parse_md(f.read_text(encoding="utf-8"))
        prev_path = items[i - 1][2] if i > 0 else None
        next_path = items[i + 1][2] if i < total - 1 else None
        html = chapter_page_html(i + 1, total, num, title, paras, prev_path, next_path)
        (OUT_DIR / hname).write_text(html, encoding="utf-8")
        print(f"生成: chapters/{hname}")

    # 首页
    intro_title, intro_paras = parse_md(INTRO.read_text(encoding="utf-8"))
    html = index_html(total, intro_paras, items, "")
    (BASE / "index.html").write_text(html, encoding="utf-8")
    print(f"生成: index.html （共 {total} 章）")


if __name__ == "__main__":
    main()
