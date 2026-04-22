# everything-markdown

一个 AI Agent 技能，把任意文件转成 Markdown，基于 [Microsoft MarkItDown](https://github.com/microsoft/markitdown)。

支持：PDF、DOCX、PPTX、XLSX、CSV、HTML、JSON、XML、图片、音频、ZIP 等。

## 安装

```bash
npx skills add hansluo/everything-markdown-skill -g -y
```

或手动克隆到 `~/.claude/skills/everything-markdown/`。

## 依赖

```bash
pip3 install "markitdown[pdf,docx,xlsx,pptx]>=0.1.5"
```

## 使用

安装后，对 Claude / CodeBuddy 说：

- "帮我读这个 PDF"
- "把这个文件夹里的文件全部转成 Markdown"
- "解析这个 PPTX 的内容"

Agent 会自动加载技能并调用 `convert.py`。

也可以直接命令行使用：

```bash
# 单文件打印到终端
python3 ~/.claude/skills/everything-markdown/convert.py file.pdf --stdout

# 批量转换整个文件夹
python3 ~/.claude/skills/everything-markdown/convert.py ~/Documents/reports/ --output ~/Documents/md/
```
