# OSTEP 中文 Markdown 学习资料

**[在线阅读](https://masttf.github.io/ostep-zh-markdown/) · [下载 EPUB 电子书](https://github.com/Masttf/ostep-zh-markdown/releases/latest/download/ostep-zh.epub)**

> **AI 辅助说明：** 本仓库的 Markdown 整理、排版校对、图表提取以及在线阅读网站搭建均在 AI 模型（Google Gemini / Antigravity）辅助下完成。尽管经过了多轮交叉核对与自动化脚本校验，仍难免存在个别疏漏，欢迎通过 Issue 或 PR 指正，也可结合仓库内的官方原版 PDF 对照阅读。

## 开始阅读

面向正在学习《操作系统导论》（*Operating Systems: Three Easy Pieces*，简称 OSTEP）的读者，将官方公开的中文 PDF 全书整理为结构清晰、便于检索与做笔记的 Markdown 资料库，提供在线阅读网站，同时在仓库中收录全部官方中文原版 PDF 便于对照查阅。

**[在线阅读](https://masttf.github.io/ostep-zh-markdown/) · [下载 EPUB](https://github.com/Masttf/ostep-zh-markdown/releases/latest/download/ostep-zh.epub) · [开始阅读：前言](前言/chapter.md) · [第 1 章](第01章-关于本书的对话/chapter.md) · [虚拟化](第03章-关于虚拟化的对话/chapter.md) · [并发](第25章-关于并发的对话/chapter.md) · [持久性](第35章-关于持久性的对话/chapter.md) · [附录](附录A-关于虚拟机监视器的对话/chapter.md)**

当前版本：**v1.1（全书完整版 + 在线阅读网站 + EPUB 电子书：前言 + 第 1—50 章 + 附录 A—G，共 58 篇 Markdown、161 张无损图表、59 份官方中文 PDF）**。在线阅读网站支持章节导航、全文搜索、深色模式与点击查看大图；EPUB 3 电子书内置三级目录、MathML 公式与全部插图，适合在 Apple Books、Kindle、微信读书等设备离线阅读。

## 目录结构约定

本仓库参考 `csapp-zh-markdown` 的整理规范，并针对 OSTEP 单章篇幅精炼（通常 2～18 页）的特点做了轻量组织：

- **每章独立目录：** 每章存放在独立目录中（如 `第04章-抽象-进程/`），正文统一位于 `chapter.md`，该章图表以无损 PNG 存放在同级 `assets/` 目录下。
- **官方原版 PDF：** `pdf/` 目录收录全部 59 份官方公开的中文版 PDF（含 `preface.pdf`、`toc.pdf`、`01.pdf`–`50.pdf`、`fla.pdf`–`flg.pdf`），可从下方总目录一键对照打开。
- **语义化排版：** 原书的“关键问题”“提示”“补充”文本框统一转为引用块，代码清单与终端输出采用带语法高亮的代码块，数据表与执行时间线转为标准 Markdown 表格，数学公式转为 LaTeX，页脚注释转为标准 Markdown 脚注。
- **双重校对：** 针对官方中文 PDF 部分章节存在的字体编码（ToUnicode/CMap）映射错乱问题，整理过程结合视觉 OCR、PDF 文本层与逐页渲染图交叉比对，消除乱码、错字与漏字。

## 全书阅读目录

### 简介

| 章节 | Markdown 正文 | 原版 PDF |
| --- | --- | :---: |
| 前言 | [前言](前言/chapter.md) | [preface.pdf](pdf/preface.pdf) |
| 目录 | — | [toc.pdf](pdf/toc.pdf) |
| 第 1 章 | [关于本书的对话](第01章-关于本书的对话/chapter.md) | [01.pdf](pdf/01.pdf) |
| 第 2 章 | [操作系统介绍](第02章-操作系统介绍/chapter.md) | [02.pdf](pdf/02.pdf) |

### 第 1 部分：虚拟化（CPU 虚拟化）

| 章节 | Markdown 正文 | 原版 PDF |
| --- | --- | :---: |
| 第 3 章 | [关于虚拟化的对话](第03章-关于虚拟化的对话/chapter.md) | [03.pdf](pdf/03.pdf) |
| 第 4 章 | [抽象：进程](第04章-抽象-进程/chapter.md) | [04.pdf](pdf/04.pdf) |
| 第 5 章 | [插叙：进程 API](第05章-插叙-进程API/chapter.md) | [05.pdf](pdf/05.pdf) |
| 第 6 章 | [机制：受限直接执行](第06章-机制-受限直接执行/chapter.md) | [06.pdf](pdf/06.pdf) |
| 第 7 章 | [进程调度：介绍](第07章-进程调度-介绍/chapter.md) | [07.pdf](pdf/07.pdf) |
| 第 8 章 | [调度：多级反馈队列](第08章-调度-多级反馈队列/chapter.md) | [08.pdf](pdf/08.pdf) |
| 第 9 章 | [调度：比例份额](第09章-调度-比例份额/chapter.md) | [09.pdf](pdf/09.pdf) |
| 第 10 章 | [多处理器调度（高级）](第10章-多处理器调度/chapter.md) | [10.pdf](pdf/10.pdf) |
| 第 11 章 | [关于 CPU 虚拟化的总结对话](第11章-关于CPU虚拟化的总结对话/chapter.md) | [11.pdf](pdf/11.pdf) |

### 第 1 部分：虚拟化（内存虚拟化）

| 章节 | Markdown 正文 | 原版 PDF |
| --- | --- | :---: |
| 第 12 章 | [关于内存虚拟化的对话](第12章-关于内存虚拟化的对话/chapter.md) | [12.pdf](pdf/12.pdf) |
| 第 13 章 | [抽象：地址空间](第13章-抽象-地址空间/chapter.md) | [13.pdf](pdf/13.pdf) |
| 第 14 章 | [插叙：内存操作 API](第14章-插叙-内存操作API/chapter.md) | [14.pdf](pdf/14.pdf) |
| 第 15 章 | [机制：地址转换](第15章-机制-地址转换/chapter.md) | [15.pdf](pdf/15.pdf) |
| 第 16 章 | [分段](第16章-分段/chapter.md) | [16.pdf](pdf/16.pdf) |
| 第 17 章 | [空闲空间管理](第17章-空闲空间管理/chapter.md) | [17.pdf](pdf/17.pdf) |
| 第 18 章 | [分页：介绍](第18章-分页-介绍/chapter.md) | [18.pdf](pdf/18.pdf) |
| 第 19 章 | [分页：快速地址转换（TLB）](第19章-分页-快速地址转换TLB/chapter.md) | [19.pdf](pdf/19.pdf) |
| 第 20 章 | [分页：较小的表](第20章-分页-较小的表/chapter.md) | [20.pdf](pdf/20.pdf) |
| 第 21 章 | [超越物理内存：机制](第21章-超越物理内存-机制/chapter.md) | [21.pdf](pdf/21.pdf) |
| 第 22 章 | [超越物理内存：策略](第22章-超越物理内存-策略/chapter.md) | [22.pdf](pdf/22.pdf) |
| 第 23 章 | [VAX/VMS 虚拟内存系统](第23章-VAX-VMS虚拟内存系统/chapter.md) | [23.pdf](pdf/23.pdf) |
| 第 24 章 | [内存虚拟化总结对话](第24章-内存虚拟化总结对话/chapter.md) | [24.pdf](pdf/24.pdf) |

### 第 2 部分：并发

| 章节 | Markdown 正文 | 原版 PDF |
| --- | --- | :---: |
| 第 25 章 | [关于并发的对话](第25章-关于并发的对话/chapter.md) | [25.pdf](pdf/25.pdf) |
| 第 26 章 | [并发：介绍](第26章-并发-介绍/chapter.md) | [26.pdf](pdf/26.pdf) |
| 第 27 章 | [插叙：线程 API](第27章-插叙-线程API/chapter.md) | [27.pdf](pdf/27.pdf) |
| 第 28 章 | [锁](第28章-锁/chapter.md) | [28.pdf](pdf/28.pdf) |
| 第 29 章 | [基于锁的并发数据结构](第29章-基于锁的并发数据结构/chapter.md) | [29.pdf](pdf/29.pdf) |
| 第 30 章 | [条件变量](第30章-条件变量/chapter.md) | [30.pdf](pdf/30.pdf) |
| 第 31 章 | [信号量](第31章-信号量/chapter.md) | [31.pdf](pdf/31.pdf) |
| 第 32 章 | [常见并发问题](第32章-常见并发问题/chapter.md) | [32.pdf](pdf/32.pdf) |
| 第 33 章 | [基于事件的并发（进阶）](第33章-基于事件的并发/chapter.md) | [33.pdf](pdf/33.pdf) |
| 第 34 章 | [并发的总结对话](第34章-并发的总结对话/chapter.md) | [34.pdf](pdf/34.pdf) |

### 第 3 部分：持久性（本地存储与文件系统）

| 章节 | Markdown 正文 | 原版 PDF |
| --- | --- | :---: |
| 第 35 章 | [关于持久性的对话](第35章-关于持久性的对话/chapter.md) | [35.pdf](pdf/35.pdf) |
| 第 36 章 | [I/O 设备](第36章-IO设备/chapter.md) | [36.pdf](pdf/36.pdf) |
| 第 37 章 | [磁盘驱动器](第37章-磁盘驱动器/chapter.md) | [37.pdf](pdf/37.pdf) |
| 第 38 章 | [廉价冗余磁盘阵列（RAID）](第38章-廉价冗余磁盘阵列RAID/chapter.md) | [38.pdf](pdf/38.pdf) |
| 第 39 章 | [插叙：文件和目录](第39章-插叙-文件和目录/chapter.md) | [39.pdf](pdf/39.pdf) |
| 第 40 章 | [文件系统实现](第40章-文件系统实现/chapter.md) | [40.pdf](pdf/40.pdf) |
| 第 41 章 | [局部性和快速文件系统](第41章-局部性和快速文件系统/chapter.md) | [41.pdf](pdf/41.pdf) |
| 第 42 章 | [崩溃一致性：FSCK 和日志](第42章-崩溃一致性-FSCK和日志/chapter.md) | [42.pdf](pdf/42.pdf) |
| 第 43 章 | [日志结构文件系统](第43章-日志结构文件系统/chapter.md) | [43.pdf](pdf/43.pdf) |
| 第 44 章 | [数据完整性和保护](第44章-数据完整性和保护/chapter.md) | [44.pdf](pdf/44.pdf) |
| 第 45 章 | [关于持久的总结对话](第45章-关于持久的总结对话/chapter.md) | [45.pdf](pdf/45.pdf) |

### 第 3 部分：持久性（分布式系统）

| 章节 | Markdown 正文 | 原版 PDF |
| --- | --- | :---: |
| 第 46 章 | [关于分布式的对话](第46章-关于分布式的对话/chapter.md) | [46.pdf](pdf/46.pdf) |
| 第 47 章 | [分布式系统](第47章-分布式系统/chapter.md) | [47.pdf](pdf/47.pdf) |
| 第 48 章 | [Sun 的网络文件系统（NFS）](第48章-Sun的网络文件系统NFS/chapter.md) | [48.pdf](pdf/48.pdf) |
| 第 49 章 | [Andrew 文件系统（AFS）](第49章-Andrew文件系统AFS/chapter.md) | [49.pdf](pdf/49.pdf) |
| 第 50 章 | [关于分布式的总结对话](第50章-关于分布式的总结对话/chapter.md) | [50.pdf](pdf/50.pdf) |

### 附录

| 附录 | Markdown 正文 | 原版 PDF |
| --- | --- | :---: |
| 附录 A | [关于虚拟机监视器的对话](附录A-关于虚拟机监视器的对话/chapter.md) | [fla.pdf](pdf/fla.pdf) |
| 附录 B | [虚拟机监视器](附录B-虚拟机监视器/chapter.md) | [flb.pdf](pdf/flb.pdf) |
| 附录 C | [关于监视器的对话](附录C-关于监视器的对话/chapter.md) | [flc.pdf](pdf/flc.pdf) |
| 附录 D | [关于实验室的对话](附录D-关于实验室的对话/chapter.md) | [fld.pdf](pdf/fld.pdf) |
| 附录 E | [实验室：指南](附录E-实验室指南/chapter.md) | [fle.pdf](pdf/fle.pdf) |
| 附录 F | [实验室：系统项目](附录F-实验室系统项目/chapter.md) | [flf.pdf](pdf/flf.pdf) |
| 附录 G | [实验室：xv6 项目](附录G-实验室xv6项目/chapter.md) | [flg.pdf](pdf/flg.pdf) |

## 配套官方资源

- 官方网站：[Operating Systems: Three Easy Pieces](https://pages.cs.wisc.edu/~remzi/OSTEP/)
- 官方中文 PDF 目录：[OSTEP Chinese PDFs](https://pages.cs.wisc.edu/~remzi/OSTEP/Chinese/)
- 在线导航索引：[itanken.github.io/ostep-chinese](https://itanken.github.io/ostep-chinese/)
- 课程代码示例：[remzi-arpacidusseau/ostep-code](https://github.com/remzi-arpacidusseau/ostep-code)
- 课后模拟作业：[remzi-arpacidusseau/ostep-homework](https://github.com/remzi-arpacidusseau/ostep-homework)
- 课程实验项目：[remzi-arpacidusseau/ostep-projects](https://github.com/remzi-arpacidusseau/ostep-projects)

## 本地阅读与使用

使用支持 Markdown 预览的编辑器或阅读器（如 Obsidian、Typora、VS Code）打开根目录 `README.md`，即可按目录顺序阅读或全文检索。每章顶部和底部均提供「返回总目录 / 上一章 / 下一章」导航链接。

复制或移动资料时请保留目录结构、各章 `assets/` 图片目录以及 `pdf/` 原版 PDF 目录，以确保图片、PDF 对照链接与跨章导航正常显示。

## 校验与维护

仓库提供基于 Python 标准库的发布校验脚本，用于检查所有本地相对路径、文件名大小写、标题锚点与图片资源引用是否完整。详见[维护工具](维护工具/README.md)。

```sh
python3 维护工具/tools/check_release.py .
```

## 致谢与版权说明

- 原书作者：**Remzi H. Arpaci-Dusseau** 与 **Andrea C. Arpaci-Dusseau**（威斯康星大学麦迪逊分校）。
- 中文译本由人民邮电出版社出版并授权发布于作者官方网站。本仓库仅用于个人学习与笔记整理，请遵守原书版权声明。
- 仓库结构与校验工具设计参考了 [SunnyMaria/csapp-zh-markdown](https://github.com/SunnyMaria/csapp-zh-markdown)。
