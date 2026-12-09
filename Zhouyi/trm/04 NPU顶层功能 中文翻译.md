---
type: translation
tags: [zhouyi, npu, trm, translation]
source_document: "7030001_0000_01_en"
source_revision: "r0p0 / Issue 01"
source_pages: "60-62"
confidentiality: Confidential
created: 2026-12-07
---

# 4 NPU 顶层功能

原文：[[Zhouyi/trm/00_sources/Zhouyi_X3_NPU_TRM_7030001_0000_01_en.pdf#page=60|PDF 第60-62页]]。返回 [[Zhouyi/trm/Zhouyi X3 NPU TRM 前五章中文翻译]]。

本章介绍 Zhouyi X3 NPU 的顶层功能。

## 4.1 任务调度器

原文：第60-61页。

任务调度器由一组硬件组件构成，负责接收主机命令，并将任务分派给 NPU 执行单元。它采用三级调度结构，包括任务调度管理器（Task Scheduling Manager，TSM）、顶层任务调度器（Top Task Scheduler，TTS）和 TEC 任务管理器（TEC Task Manager，TTM）。三者协同调度集群、NPU 核和任务执行单元（TEC）来执行任务。

**图4-1：任务调度器结构**

![[Zhouyi/trm/assets/p060.png]]

| 图中标注                      | 中文                   |
| ------------------------- | -------------------- |
| Ext NOC                   | 外部片上网络               |
| DDR                       | DDR 存储器              |
| Integration example       | 集成示例                 |
| host                      | 主机                   |
| Sys CSR / TSM             | 系统控制与状态寄存器 / 任务调度管理器 |
| Cluster 0                 | 集群0                  |
| Cluster CSR / TTS         | 集群控制与状态寄存器 / 顶层任务调度器 |
| xbar                      | 交叉开关                 |
| CSR / TTM                 | 控制与状态寄存器 / TEC 任务管理器 |
| AIPU Core 0 / AIPU Core 1 | AIPU 核0 / AIPU 核1    |

主机以任务配置块（Task Configuration Block，TCB）链的形式组织任务。主机 CPU 将 TCB 放入 DDR 中的命令池后，会配置 NPU 顶层的 TSM 寄存器以启动 NPU，并等待中断来检查返回状态。

每条命令赋有不同的 QoS 属性，以影响该命令在同一命令池内的调度。对高 QoS 命令的这种调度不会中断正在运行的命令，而是等待可用资源，再在命令池内进行调度。

### TSM

TSM 位于 NPU 顶层。它接收主机 CPU 的命令，并维护命令池状态。TSM 从 DDR 获取 TCB，配置集群寄存器，并向各 NPU 集群中的 TTS 以及各 NPU 核中的 TTM 发送命令。

**图4-2：TSM 结构**

![[Zhouyi/trm/assets/p061.png]]

| 图中英文 | 中文 |
|---|---|
| Host | 主机 |
| AIPU TSM | AIPU 任务调度管理器 |
| Status / Interrupt Ctrl | 状态 / 中断控制 |
| Cmd Pool with Thread & QoS | 带线程及 QoS 信息的命令池 |
| Cmd BUF | 命令缓冲区 |
| Scheduler | 调度器 |
| Command to Cluster Connection | 通往集群的命令连接 |
| AIPU Cluster CMD IF | AIPU 集群命令接口 |
| SoC Unified Memory Space | SoC 统一存储空间 |
| Command Info Ring Buffer | 命令信息环形缓冲区 |

通过配置 TSM 寄存器启动命令池后，该命令池会向调度器发出请求。如果多个命令池同时请求，则采用轮询仲裁策略。调度器获得仲裁选中的命令池请求后，使用该命令池的基地址（48位）开始从 DDR 装载 TCB。

第一个 TCB 必须为 `init-TCB`；否则，命令池状态寄存器会记录错误，并终止该命令。

TSM 装载 `init-TCB`，并发起寄存器写操作，以配置集群寄存器和核寄存器。

`init-TCB` 包含全局存储器（GM）配置、地址空间扩展配置及段管理单元配置。

TSM 根据 GM 配置的大小，向不同的核动态分配 GM 页。

随后，TSM 装载任务 TCB，并将其分派给一个 TEC。命令池中的 TCB 按组组织，同一组任务具有相同的组 ID。具有相同组 ID 的所有任务都必须分派到同一个核中。

TSM 从 DDR 预先装载多个 TCB，处理它们之间的依赖关系，并在硬件资源可用时将可调度任务分派给 NPU 核。

关于 TCB 的依赖检查，参见 [[Zhouyi/trm/03 NPU核级功能 中文翻译#3.5 同步功能|3.5 同步功能]]中的“跨核/跨集群任务同步”部分。

## 4.2 TrustZone

原文：第62页。

NPU 支持 Arm TrustZone 协议。系统 CSR 中包含非安全（Non-secure，NS）位，该位只能由通过从接口发出的安全请求修改。

NPU 支持的 TrustZone 规则如下：

- NS 位表示 NPU 的安全状态。无论 NPU 当前处于何种安全状态，都只有安全请求可以修改该位。
- 主接口依据 NS 位指示当前 NPU 的安全状态。
- 在非安全状态下，安全请求和非安全请求均可访问系统 CSR。
- 在安全状态下，仅安全请求可以访问系统 CSR。
- 在安全状态下，非安全请求会产生 Arm 定义的静默失败。此时，非安全写入会被作废；非安全读取会返回不可预测的读数据值。不会产生错误响应。
- NPU 仅在非安全状态下支持调试功能。

## 4.3 调试功能

原文：第62页。

NPU 为调试功能提供符合 CoreSight 的方法。Zhouyi X3 NPU 提供调试访问端口（Debug Access Port，DAP），供 CoreSight 连接 NPU。调试域按照 CoreSight 的规定进行控制。

NPU 不提供 DAP 组件，其调试功能只能与 CoreSight IP 配合使用。

> [!note] 译注
> 原文同时使用“提供 DAP 端口”和“不提供 DAP 组件”两种表述；此处分别保留接口与组件的区别，没有将其改写为 NPU 内置完整 CoreSight DAP。

### 4.3.1 DAP 接口

DAP 符合 APB4 协议。仅使用 DAP 地址的低12位。整个地址空间为 4K，其中包括为未来扩展预留的部分空间。

访问预留空间时，会产生 APB 响应错误。

### 4.3.2 TrustZone 兼容性

DAP 符合 TrustZone。因此，Zhouyi X3 NPU 的 DAP 遵循以下 TrustZone 实现规则：

- 无论 DAP 请求的安全状态如何，DAP 都只在 NPU 处于非安全状态时工作。
- 对违反安全状态要求的请求，操作会静默失败。

上一章：[[Zhouyi/trm/03 NPU核级功能 中文翻译]]。下一章：[[Zhouyi/trm/05 内存映射 中文翻译]]。
