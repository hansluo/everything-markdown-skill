#!/usr/bin/env python3
"""
everything-markdown convert.py
批量将文件/文件夹转换为 Markdown，基于 Microsoft MarkItDown。

用法：
  python3 convert.py <file_or_dir> [file_or_dir ...] [--output DIR] [--stdout]
"""

import argparse
import sys
import time
from pathlib import Path

SUPPORTED_EXTENSIONS: set[str] = {
    # 文档
    "pdf", "docx", "doc", "rtf", "rst", "epub",
    # 表格
    "xlsx", "xls", "csv",
    # 演示
    "pptx", "ppt",
    # 网页/数据
    "html", "htm", "xml", "json",
    # 图片
    "jpg", "jpeg", "png", "gif", "bmp", "tiff", "tif", "webp",
    # 音频
    "mp3", "wav", "m4a", "ogg", "flac",
    # 压缩包
    "zip",
}


def scan_files(paths: list[Path]) -> list[Path]:
    """递归扫描，返回所有支持格式的文件路径（去重、排序）。"""
    seen: set[Path] = set()
    result: list[Path] = []

    def _add(p: Path):
        resolved = p.resolve()
        if resolved in seen:
            return
        if resolved.suffix.lstrip(".").lower() in SUPPORTED_EXTENSIONS:
            seen.add(resolved)
            result.append(resolved)

    def _scan_dir(d: Path):
        try:
            for entry in sorted(d.iterdir(), key=lambda x: x.name.lower()):
                if entry.name.startswith("."):
                    continue
                if entry.is_dir():
                    _scan_dir(entry)
                elif entry.is_file():
                    _add(entry)
        except PermissionError:
            pass

    for p in paths:
        p = Path(p).expanduser().resolve()
        if p.is_file():
            _add(p)
        elif p.is_dir():
            _scan_dir(p)
        else:
            print(f"[警告] 路径不存在或不可访问：{p}", file=sys.stderr)

    result.sort(key=lambda x: x.name.lower())
    return result


def convert_one(file_path: Path) -> str:
    """转换单个文件，返回 Markdown 文本；失败时抛出异常。"""
    from markitdown import MarkItDown
    md = MarkItDown()
    result = md.convert(str(file_path))
    if not result.text_content or not result.text_content.strip():
        raise ValueError("转换结果为空，文件可能无法解析")
    return result.text_content


def run(input_paths: list[str], output_dir: str | None, stdout_mode: bool):
    files = scan_files([Path(p) for p in input_paths])

    if not files:
        print("未找到支持的文件。", file=sys.stderr)
        sys.exit(1)

    # stdout 模式：只转第一个文件并打印（适合 agent 读取单文件）
    if stdout_mode:
        if len(files) > 1:
            print(f"[提示] stdout 模式只转换第一个文件（共 {len(files)} 个）", file=sys.stderr)
        try:
            text = convert_one(files[0])
            print(text)
        except Exception as e:
            print(f"[错误] {files[0].name}: {e}", file=sys.stderr)
            sys.exit(1)
        return

    # 批量模式
    out_dir = Path(output_dir).expanduser().resolve() if output_dir else None
    if out_dir:
        out_dir.mkdir(parents=True, exist_ok=True)

    success, failed = 0, 0
    start = time.time()

    for i, fp in enumerate(files, 1):
        dest = (out_dir / fp.with_suffix(".md").name) if out_dir else fp.with_suffix(".md")
        print(f"[{i}/{len(files)}] {fp.name} → {dest.name} ...", end=" ", flush=True)
        try:
            text = convert_one(fp)
            dest.write_text(text, encoding="utf-8")
            print("✓")
            success += 1
        except Exception as e:
            print(f"✗  ({e})")
            failed += 1

    elapsed = time.time() - start
    print(f"\n完成：{success} 成功 / {failed} 失败  耗时 {elapsed:.1f}s")
    if failed:
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(
        description="批量将文件/文件夹转换为 Markdown（基于 Microsoft MarkItDown）"
    )
    parser.add_argument(
        "inputs", nargs="+", metavar="FILE_OR_DIR",
        help="文件或文件夹路径，支持多个"
    )
    parser.add_argument(
        "--output", "-o", metavar="DIR", default=None,
        help="输出目录（默认：与源文件同目录）"
    )
    parser.add_argument(
        "--stdout", action="store_true",
        help="将第一个文件的 Markdown 内容打印到 stdout，不写文件"
    )
    args = parser.parse_args()
    run(args.inputs, args.output, args.stdout)


if __name__ == "__main__":
    main()
