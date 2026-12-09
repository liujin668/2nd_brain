---
type: translation
tags: [zhouyi, npu, iim, translation]
source_document: 7030002_0000_04_en
source_revision: r0p0 / Issue 04
source_pages: "13–18"
confidentiality: Confidential
created: 2026-12-09
---

# 2 Zhouyi X3 NPU

返回：[[Zhouyi/iim/Zhouyi X3 NPU IIM 完整中文翻译]]

原文：[[Zhouyi/iim/00_sources/Zhouyi_X3_NPU_IIM_7030002_0000_04_en.pdf#page=13|PDF 第13页]]。

本章概述 Zhouyi X3 NPU 的集成与实现过程。

## 2.1 Zhouyi X3 NPU 概述

Zhouyi X3 NPU 是一款适用领域灵活、具有高能效的处理器，专用于人工智能（Artificial Intelligence，AI）、深度学习及各种机器学习处理。它提供可扩展的性能，面向广泛的终端市场，包括 AI PC、AI 移动设备、AI 汽车以及其他新兴应用。

Zhouyi X3 NPU 针对生成式 AI（Generative AI，GenAI）应用进行了优化，并具有许多针对 GenAI 运算优化的特性。除新的 GenAI 应用外，Zhouyi X3 NPU 也针对传统的卷积神经网络（Convolutional Neural Network，CNN）模型进行了优化。

Zhouyi X3 NPU 采用统一指令集架构，支持 AI 计算中各种标准粒度和特定粒度的运算。

下图展示了典型系统中的处理器。

**图2-1：处理器系统示例**

![[Zhouyi/iim/assets/p013.png]]

图中文字译文：

| 原文 | 中文 |
| --- | --- |
| CPU | 中央处理器（CPU） |
| GPU | 图形处理器（GPU） |
| Zhouyi NPU | Zhouyi 神经网络处理单元 |
| Interconnection | 互连 |
| DDR | DDR 存储器 |
| Multi-Media Subsys | 多媒体子系统 |
| Video, ISP, Display | 视频、图像信号处理器（ISP）、显示 |

## 2.2 关于集成与实现

将处理器集成到 SoC 中所采用的流程，取决于您倾向使用的方式。您可以先单独实现处理器，再将其集成到系统中；也可以先集成处理器，再同时实现处理器和系统。

下图展示了建议采用的集成与实现流程。此流程假设您先集成 Zhouyi X3 NPU，再在系统中实现已经集成的处理器。

原文续页：[[Zhouyi/iim/00_sources/Zhouyi_X3_NPU_IIM_7030002_0000_04_en.pdf#page=14|PDF 第14页]]。

**图2-2：集成与实现流程**

![[Zhouyi/iim/assets/p014.png]]

图中流程译文如下。验证配置后，主流程继续进行 SoC 集成，同时有一条可选的“生成 DSM”分支。

```mermaid
flowchart TD
    A([开始]) --> B[配置交付件]
    B --> C[验证配置]
    C --> D[集成到 SoC]
    C --> X[生成 DSM：可选]
    D --> E[验证 SoC 集成]
    E --> F[从 RTL 实现为网表]
    F --> G[签核]
    G --> H([结束])
```

> **译注：** 原图使用缩写 DSM，但本节没有展开其含义；此处保留原缩写。

### 2.2.1 集成

集成是将处理器纳入 SoC 设计的过程。

集成包括：

- 根据需要选择配置文件。
- 将所需的时钟和复位连接到处理器。
- 将处理器连接到所有必要的外设和总线。
- 将处理器连接到 SoC 设计中的 DFT 逻辑。
- 在 SoC 设计中验证处理器。

虽然您的设计中可能还有其他元素，但主要连接包括：

- 时钟信号。
- 复位信号。
- 4 个 AXI4 主接口。
- AHB5 从接口。
- APB4 调试接口。
- 核域的 Q-channel 接口。
- 集群域的 Q-channel 接口。
- 系统域的 Q-channel 接口。

原文列表续页：[[Zhouyi/iim/00_sources/Zhouyi_X3_NPU_IIM_7030002_0000_04_en.pdf#page=15|PDF 第15页]]。

- UDP 接口。
- 隔离控制接口。
- 中断信号。

### 2.2.2 实现

下图展示了实现过程在顶层所涉及的输入、资源、输出，以及控制条件和约束。

**图2-3：实现过程**

![[Zhouyi/iim/assets/p015.png]]

图中所有文字译文：

| 图中位置 | 原文 | 中文 |
| --- | --- | --- |
| 中心 | Implementation | 实现 |
| 左侧输入 | Inputs | 输入 |
| 左侧输入 | RTL | RTL |
| 左侧输入 | Hand-instantiated clock gating and clock domain crossing cell models | 手动实例化的时钟门控和跨时钟域单元模型 |
| 顶部约束 | Controls and constraints | 控制条件和约束 |
| 顶部约束 | Contractual requirements | 合同要求 |
| 顶部约束 | RTL configuration | RTL 配置 |
| 顶部约束 | Performance requirements | 性能要求 |
| 底部资源 | Resources | 资源 |
| 底部资源 | EDA tools | EDA 工具 |
| 底部资源 | Testbenches | 验证环境 |
| 底部资源 | Scripts | 脚本 |
| 底部资源 | Documentation | 文档 |
| 右侧输出 | Outputs | 输出 |
| 右侧输出 | Models | 模型 |
| 右侧输出 | Post-layout netlist | 布局后网表 |
| 右侧输出 | Reports and logs | 报告和日志 |

**实现资源**

本手册假设您具备适合实现工作的 EDA 工具和计算资源。

有关交付件列表以及实现所需的特定工具版本，请参阅《Arm China Zhouyi X3 NPU 硬件发布说明》（Arm China Zhouyi X3 NPU Hardware Release Note）。

**实现的控制条件和约束**

本节给出适用于实现过程的一般控制条件和约束，以及按照合同实现器件的要求。

图2-3“实现过程”展示了适用于实现的一般控制条件和约束。您必须按照合同实现器件，参见[[Zhouyi/iim/01 引言 中文翻译#1.1 实现义务|1.1 实现义务]]。

**实现输入**

《Arm China Zhouyi X3 NPU 硬件发布说明》介绍了作为实现流程输入的交付件。

这些交付件包括：

- 寄存器传输级（Register Transfer Level，RTL）代码。

原文列表续页：[[Zhouyi/iim/00_sources/Zhouyi_X3_NPU_IIM_7030002_0000_04_en.pdf#page=16|PDF 第16页]]。

- 实现脚本。
- 文档。

**实现输出**

实现流程的输出包括：

- 日志和报告：
  - 综合日志和报告。
  - 布局后静态时序分析（Static Timing Analysis，STA）日志和报告。
  - 表明布局后网表与所实现 RTL 逻辑等价的日志和报告。
- 组件：
  - 布局后网表。
  - 标准延迟格式（Standard Delay Format，SDF）文件。
- 测试：
  - 自动测试向量生成（Automatic Test Pattern Generation，ATPG）向量。

**相关信息**

- [[Zhouyi/iim/02 Zhouyi X3 NPU 中文翻译#2.4 参考数据|2.4 参考数据]]。
- [[Zhouyi/iim/01 引言 中文翻译#1.1 实现义务|实现义务]]。

### 2.2.3 实现流程

下图展示了实现流程。

原图位于[[Zhouyi/iim/00_sources/Zhouyi_X3_NPU_IIM_7030002_0000_04_en.pdf#page=17|PDF 第17页]]。

**图2-4：实现流程**

![[Zhouyi/iim/assets/p017.png]]

图中完整流程的中文重绘如下；原图将前4项归入“构建 RTL”，将综合至签核归入“参考流程”。

```mermaid
flowchart TD
    S([开始]) --> A
    subgraph BUILD[构建 RTL]
        A[配置 RTL] --> B[集成存储器]
        B --> C[运行存储器验证环境]
        C --> D[测试已配置的 RTL]
    end
    D --> E
    subgraph REF[参考流程]
        E[综合] --> F[创建设计布局规划]
        F --> G[布局布线]
        G --> H[等价性检查]
        H --> I[ATPG]
        I --> J[时序验证]
        J --> K[功耗验证]
        K --> L[签核]
    end
    L --> T([完成])
```

**相关信息**

第10章“签核”，见[[Zhouyi/iim/00_sources/Zhouyi_X3_NPU_IIM_7030002_0000_04_en.pdf#page=36|PDF 第36页]]及[[Zhouyi/iim/Zhouyi X3 NPU IIM 完整中文翻译|中文总索引]]。

## 2.3 关于签核

除您通常执行的签核检查外，在对设计签核之前，还必须满足特定的验证标准。

**相关信息**

第10章“签核”，见[[Zhouyi/iim/00_sources/Zhouyi_X3_NPU_IIM_7030002_0000_04_en.pdf#page=36|PDF 第36页]]及[[Zhouyi/iim/Zhouyi X3 NPU IIM 完整中文翻译|中文总索引]]。

## 2.4 参考数据

原文：[[Zhouyi/iim/00_sources/Zhouyi_X3_NPU_IIM_7030002_0000_04_en.pdf#page=18|PDF 第18页]]。

开始之前，必须确保解包后的交付件位于正确的目录结构中。

下图展示了解包交付件后形成的目录结构。

**图2-5：发布目录结构**

```text
`-- AI703-BUD-r0p0-00bet0
       |
       |-- AI703-DOC-0001-r0p0-00bet0
       |   |--Zhouyi_X3_NPU_TRM_7030001_0000_01_en.pdf
       |
       |-- AI703-DOC-0002-r0p0-00bet0
       |   |--Zhouyi_X3_NPU_IIM_7030002_0000_04_en.pdf
       |
       |-- AI703-DOC-0003-r0p0-00bet0
       |   |--Zhouyi_X3_NPU_Product_Errata_Notice_v1.0_en.pdf
       |
       |-- AI703-DOC-0004-r0p0-00bet0
       |   |--Zhouyi_X3_NPU_hardware_r0p0-00bet0_ReleaseNote.pdf
       |
       |-- AI703-RTL-0001-r0p0-00bet0
       |   |--logical
       |
       |-- AI703-RTL-0002-r0p0-00bet0
       |   |--X3-1304MP2
       |
       |-- AI703-IMF-0001-r0p0-00bet0
```

> **译注：** 图2-5由目录名和文件名构成，均按原文保留。四份文档依次为技术参考手册、集成与实现手册、产品勘误通知及硬件发布说明。

上一章：[[Zhouyi/iim/01 引言 中文翻译]]。下一章：[[Zhouyi/iim/03 配置指南 中文翻译]]。
