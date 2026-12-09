---
type: translation-index
tags: [zhouyi, npu, architecture, reference, translation]
aliases: ["Zhouyi X3 NPU技术参考手册前五章", "周易X3 NPU TRM中文翻译"]
source_document: "7030001_0000_01_en"
source_revision: "r0p0 / Issue 01"
source_release_date: 2024-12-30
source_pages: "19-65"
source_sections: ["1", "2", "3", "4", "5"]
confidentiality: Confidential
created: 2026-12-07
---

# Zhouyi X3 NPU TRM 前五章中文翻译

本译文按原手册顺序完整翻译第1至第5章，覆盖 **PDF 第19-65页，共47页**。内容包括引言、Zhouyi X3 NPU 概述、NPU 核级功能、顶层功能和内存映射；不包含附录 A 的寄存器详解及后续附录。

原文：[[Zhouyi/trm/00_sources/Zhouyi_X3_NPU_TRM_7030001_0000_01_en.pdf|Zhouyi X3 NPU 技术参考手册]]。文档编号为 `7030001_0000_01_en`，Issue 01，对应 r0p0 的首次 Beta 发布。英文源文件副本保存在本目录的 `00_sources` 中，便于 Obsidian 内按页回查。

## 章节导航

| 章节 | 中文译文 | 英文原文页码 |
|---|---|---|
| 1 Introduction | [[Zhouyi/trm/01 引言 中文翻译]] | [[Zhouyi/trm/00_sources/Zhouyi_X3_NPU_TRM_7030001_0000_01_en.pdf#page=19\|19-22]] |
| 2 The Zhouyi X3 NPU | [[Zhouyi/trm/02 Zhouyi X3 NPU 中文翻译]] | [[Zhouyi/trm/00_sources/Zhouyi_X3_NPU_TRM_7030001_0000_01_en.pdf#page=23\|23-35]] |
| 3 NPU core level functions | [[Zhouyi/trm/03 NPU核级功能 中文翻译]] | [[Zhouyi/trm/00_sources/Zhouyi_X3_NPU_TRM_7030001_0000_01_en.pdf#page=36\|36-59]] |
| 4 NPU top-level functions | [[Zhouyi/trm/04 NPU顶层功能 中文翻译]] | [[Zhouyi/trm/00_sources/Zhouyi_X3_NPU_TRM_7030001_0000_01_en.pdf#page=60\|60-62]] |
| 5 Memory map | [[Zhouyi/trm/05 内存映射 中文翻译]] | [[Zhouyi/trm/00_sources/Zhouyi_X3_NPU_TRM_7030001_0000_01_en.pdf#page=63\|63-65]] |

## 译文约定

- 章节编号、图号、表号和原文页码保留；本 PDF 的印刷页码与 PDF 页序一致。
- 正文、列表、表格、限制条件和图内文字均提供中文翻译。原图以所在页截图嵌入，并附中文标签、字段或地址对照，便于核对图形关系。
- 指令、寄存器、信号、字段、实例名和数据格式标识保留英文；位宽、数值和单位按原文保留。
- 原文中疑似拼写错误、量纲问题或前后表述差异，单独放在“译注”中；译注不属于原文。
- 原文中的规范名称、网址和反馈地址按资料内容保留。

## 常用术语对照

| 英文或缩写 | 本译文用语 |
|---|---|
| NPU core | NPU 核 |
| Cluster | 集群 |
| Task Execution Cell，TEC | 任务执行单元 |
| AI Fixed Function，AIFF | AI 固定功能单元/加速器 |
| Global Direct Memory Access，GDMA | 全局直接存储器访问 |
| Local Memory，LM | 本地存储器 |
| Shared Memory，SM | 共享存储器 |
| Global Memory，GM | 全局存储器 |
| Cache | 缓存 |
| Task Scheduling Manager，TSM | 任务调度管理器 |
| Top Task Scheduler，TTS | 顶层任务调度器 |
| TEC Task Manager，TTM | TEC 任务管理器 |
| Task Configuration Block，TCB | 任务配置块 |
| Segment Management Unit | 段管理单元 |
| Dispatch | 分派 |
| Issue（指令语境） | 发射 |
| Predication | 谓词执行 |

## 连续阅读

以下嵌入五个章节笔记，可直接在 Obsidian 阅读视图中连续阅读；也可使用上方链接单独打开各章。

![[Zhouyi/trm/01 引言 中文翻译]]

![[Zhouyi/trm/02 Zhouyi X3 NPU 中文翻译]]

![[Zhouyi/trm/03 NPU核级功能 中文翻译]]

![[Zhouyi/trm/04 NPU顶层功能 中文翻译]]

![[Zhouyi/trm/05 内存映射 中文翻译]]
