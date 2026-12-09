---
type: reference-index
tags: [zhouyi, npu, reference]
created: 2026-12-09
---

# Zhouyi 文档导航

Zhouyi X3 NPU 的两类手册分别存放在 `trm` 和 `iim` 中。各目录独立保存译文、英文源文件和原页配图。

| 手册 | 阅读入口 | 当前译文范围 | 主要内容 |
|---|---|---|---|
| TRM：Technical Reference Manual，技术参考手册 | [[Zhouyi/trm/Zhouyi X3 NPU TRM 前五章中文翻译\|TRM 前五章中文翻译]] | Issue 01，第 1–5 章，原 PDF 第 19–65 页；不包含寄存器附录 | NPU 架构、TEC、AIFF/MTP、同步、DMA、内存映射 |
| IIM：Integration and Implementation Manual，集成与实现手册 | [[Zhouyi/iim/Zhouyi X3 NPU IIM 完整中文翻译\|IIM 完整中文翻译]] | Issue 04，原 PDF 全部 54 页；正文 13 章、文档信息及附录 A | 配置、SoC 接口集成、DFT、物理实现、签核、执行测试平台、低功耗、存储器集成 |

## 常用入口

- 理解 TEC、MTP、DMA 和同步机制：[[Zhouyi/trm/03 NPU核级功能 中文翻译]]。
- 查看 AXI、AHB、APB、Q-channel、复位、隔离、中断等接口：[[Zhouyi/iim/05 功能集成指南 中文翻译]]。
- 查看交付测试平台及运行方法：[[Zhouyi/iim/11 执行测试平台 中文翻译]]。
- 查看 PMU、上下电和 Q-channel 集成：[[Zhouyi/iim/12 低功耗集成 中文翻译]]。
- 查看存储层次、逻辑存储阵列与 SRAM 用户定义端口：[[Zhouyi/iim/13 存储器集成 中文翻译]]。

## 目录结构

```text
Zhouyi/
├── 00 Zhouyi 文档导航.md
├── trm/
│   ├── Zhouyi X3 NPU TRM 前五章中文翻译.md
│   ├── 01–05 各章译文
│   ├── 00_sources/  英文 TRM
│   └── assets/      TRM 原页配图
└── iim/
    ├── Zhouyi X3 NPU IIM 完整中文翻译.md
    ├── 00 文档信息与声明 中文翻译.md
    ├── 01–13 各章译文
    ├── 附录A 文档修订 中文翻译.md
    ├── 00_sources/  英文 IIM
    └── assets/      IIM 原页配图
```

译文中的“译注”用于标明源文疑点或翻译说明，不属于英文手册正文。涉及实现约束、信号极性和时序要求时，可沿原文页码链接回查。
