# 维护工具

读者请从[总目录](../README.md)开始阅读。

- `tools/check_release.py`：检查仓库中所有 Markdown 文件的本地链接、路径大小写、标题锚点、目录内依赖以及图片引用完整性。
- `tools/build_epub.py` & `tools/epub.css`：基于 Pandoc 将全书 58 篇 Markdown 与 161 张无损图表打包为 EPUB 3 电子书（自动去除网页导航条、隔离各章脚注并生成三级目录，默认输出至 `work/ostep-zh.epub`）。

在仓库根目录运行（校验脚本仅依赖 Python 3.9+ 标准库；生成 EPUB 需额外安装 `pandoc`）：

```sh
python3 维护工具/tools/check_release.py .
python3 维护工具/tools/build_epub.py
```

## 目录与内容约定

- 根目录 `README.md` 提供全书阅读目录、进度状态与阅读说明。
- 每章使用独立目录（如 `前言/`、`第01章-关于本书的对话/`、`第04章-抽象-进程/`），正文统一存放在 `chapter.md`，该章图表存放在同级 `assets/` 目录中。
- `pdf/` 目录下保存官方公开的中文原版 PDF（共 59 份，含前言、目录、第 1–50 章及附录 A–G），便于与 Markdown 版本对照查阅。
- 仓库不保存临时页图、OCR 中间产物或一次性转换脚本。
