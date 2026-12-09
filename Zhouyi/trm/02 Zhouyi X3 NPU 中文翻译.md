---
title: "第 2 章 Zhouyi X3 NPU"
source_document: "Zhouyi_X3_NPU_TRM_7030001_0000_01_en.pdf"
source_document_id: "7030001_0000_01_en"
source_issue: "01"
source_pages: "23-35"
source_chapter: "2 The Zhouyi X3 NPU"
language: "zh-CN"
translation_type: "完整中文翻译"
confidentiality: "Confidential（机密，沿用原文标识）"
---

# 2 Zhouyi X3 NPU

原文：[[Zhouyi/trm/00_sources/Zhouyi_X3_NPU_TRM_7030001_0000_01_en.pdf#page=23|PDF 第 23-35 页]]。返回 [[Zhouyi/trm/Zhouyi X3 NPU TRM 前五章中文翻译]]。

本章概述 Zhouyi X3 NPU 及其特性。

## 2.1 Zhouyi X3 NPU 概述

原文 PDF 第 23 页。

Zhouyi X3 NPU 是一款适用领域灵活、能效很高的处理器，专用于人工智能（Artificial Intelligence，AI）、深度学习以及各种机器学习处理。它为 AI PC、AI 移动设备、AI 汽车以及其他新兴应用等广泛的终端市场提供可扩展的性能。

Zhouyi X3 NPU 针对生成式 AI（Generative AI，GenAI）应用进行了优化，具有许多针对 GenAI 运算优化的特性。除新的 GenAI 应用外，Zhouyi X3 NPU 也针对传统的卷积神经网络（Convolutional Neural Network，CNN）模型进行了优化。

Zhouyi X3 NPU 采用统一的指令集架构，支持 AI 计算中各种标准粒度和特定粒度的运算。

下图展示了典型系统中的处理器。

**图 2-1：处理器系统示例**

![[Zhouyi/trm/assets/p023.png]]

图中文字对照：

| 原文 | 中文 |
| --- | --- |
| CPU | CPU |
| GPU | GPU |
| Zhouyi NPU | Zhouyi NPU |
| Interconnection | 互连 |
| DDR | DDR |
| Multi-Media Subsys | 多媒体子系统 |
| Video, ISP, Display | 视频、ISP、显示 |

## 2.2 特性

原文 PDF 第 23-28 页。

该 NPU 引入了可扩展的多集群、多核架构。每个核通过不同的处理单元，同时提供通用计算能力和 AI 专用处理能力。

- 任务执行单元（Task Execution Cell，TEC）：
  - 标量处理单元（Scalar Processing Unit，SPU）。
  - 向量/张量处理引擎（Vector/Tensor Processing Engine，VPE）。
  - 浮点处理单元（Floating-point Processing Unit，FPU）。
- AI 固定功能（AI Fixed Function，AIFF）加速器。

SPU 主要负责处理控制流指令和整数标量指令。VPE 主要负责处理向量和张量指令集。FPU 主要负责处理浮点标量和向量指令。AIFF 是一种用于神经网络固定功能的高度可配置加速器。此外，还有智能的全局直接存储器访问（Global Direct Memory Access，GDMA）单元，用于处理进出 NPU 的数据搬移。

这种功能灵活的处理器具有以下特性。

### 多集群（MC）和多核（MP）

- 一颗 NPU 芯片可以包含多个集群。
  - 对于 Zhouyi NPU X3-1304MP2，集群数量为 1。
- 每个集群由多个核组成。
  - 对于 Zhouyi NPU X3-1304MP2，核数量为 2。
- 每个核由多个任务执行单元（TEC）和 AI 固定功能加速器（AIFF）组成。
  - 对于 Zhouyi NPU X3-1304MP2，每个核的 TEC 数量为 4。
  - 对于 Zhouyi NPU X3-1304MP2，每个核的 AIFF 数量为 2。
- 提供公共主机接口，用于任务控制和调度。

### 存储层次结构

- 除每个 TEC 中的本地存储器（Local Memory，LM）外，采用统一的存储器寻址。
- 每个 TEC 具有独立的 L0 指令缓存，同一核内的多个 TEC 共享 L1 指令缓存。
- 每个 TEC 具有独立的数据缓冲区，同一核内的多个 TEC 共享 L1 数据缓存。
- 每个 TEC 具有独占访问的本地存储器（LM）。
- 同一核内的 TEC 和 AIFF 使用共享存储器（Shared Memory，SM）。
- 同一集群内的核使用作为暂存存储器的全局存储器（Global Memory，GM）。
- 同一集群内的 L2 缓存用于缓存权重数据。
- 所有功能单元都可以直接访问外部存储器。

### TEC 总体功能

- 采用基于精简指令集计算机（Reduced Instruction Set Computer，RISC）的超长指令字（Very Long Instruction Word，VLIW）架构，具有 4 个指令槽，同时包含标量和向量/张量处理指令。
- 指令包具有可变长度：4 槽 128 位 / 2 槽 64 位 / 1 槽 64 位。
- 顺序发射流水线。
- 两条 256 位 SIMD 数据通道。
- 每个 TEC 的向量处理能力：
  - INT8：64 次乘累加（Multiply-Accumulate，MAC）。
  - INT16：32 次 MAC。
  - FP16/BF16：64 次融合乘累加（Fused Multiply-Accumulate，FMA）。
  - FP32：16 次 FMA。
- 一个 TEC 通过 L0 指令缓存独立取指。
- 多个 TEC 通过统一的 L1 指令缓存独立取指。
- 统一的 DMA 和 AIFF 命令通道。
- 标量和向量使用统一的加载/存储单元（Load Store Unit，LSU），覆盖所有存储层次。
- 每个 TEC 的寄存器文件：
  - 32 个 32 位标量寄存器（`Rn`、`Rm`、`Rd`、`Rdn`）。
  - 32 个 256 位张量向量寄存器（`Tn`、`Tm`、`Td`、`Tdn`）。
  - 8 个 32 位谓词寄存器（`Pg`、`Pn`、`Pm`、`Pd`、`Pdn`）。
  - 32 个 32 位浮点寄存器（`Fn`、`Fm`、`Fd`、`Fdn`），集成在向量寄存器的低 32 位中。

### TEC 通用功能

- 标量处理单元（SPU）：
  - 支持 32 位标量运算。
  - 支持控制流指令。
- 向量处理引擎（VPE）：
  - 支持有符号/无符号 `int8` / `int16` / `int32` 向量运算。
  - 向量引擎默认支持合并模式的谓词执行。
  - 提供额外的复制指令，用于将 TEC 寄存器值移到标量寄存器。
  - 支持谓词化向量运算。
- 加载/存储单元（LSU）：
  - 加载/存储操作可以访问所有存储层次。
  - 支持非对齐加载/存储。
  - 支持非阻塞加载/存储。
  - 支持连续/跨步加载/存储。
  - 支持聚集加载（Gather-load）/分散存储（Scatter-store）。
- 浮点处理单元（FPU）：
  - 标量/向量浮点流水线集成在向量流水线中。
  - 支持 FP32 / FP16 / BF16 运算。
  - 支持混合精度运算：
    - MMA 相关运算：`qdot`（FP16/BF16）、`acc`（FP32）。
    - FMA 相关运算：`mul`（FP16/BF16）、`add`（FP32）。
  - 支持矩阵乘累加（Matrix Multiply Accumulation，MMA），并在 FP16/BF16 中支持 4:2 权重稀疏。
- 段管理单元：
  - 8 段重映射。
  - ASID 固定为 0。
  - 段读/写权限。

### AI 固定功能

- 矩阵到张量处理（Matrix-to-Tensor Processing，MTP）：
  - 提供两个 MTP，用于独立任务、批处理任务或分区任务。
  - 每个 MTP 中的 PE 阵列由 16 × 16 个 PE 组成。
  - 每个 PE 支持 INT8-DP8、INT16-DP2 和 FP16-DP4。
  - 支持 FP16 激活值和权重。
  - 对 `int8*int8` 或 `uint8*int8` 支持一维 Winograd F(2,3)。
  - 支持 `NC’HWC32`（8 位数据）/`NC’HWC16`（16 位数据）输入格式。
  - 支持 HWC/CHW RGB 输入格式。
  - 直接卷积。
  - 全连接（Fully Connected，FC）。
  - 采用固定膨胀因子的膨胀卷积。
  - 旁路功能。
  - 具有丰富配置选项的平均池化。
  - 反卷积。
  - 采用固定步长的逐深度卷积。
  - Conv3D。
  - MatMul。
- 张量内和张量间处理（Intra-Tensor and Inter-Tensor Processing，ITP）：
  - 两个独立的 ITP 核，每个具有 16 条数据通道。
  - 每条数据通道由 M0/M1/E/LUT/OCVT 功能流水线组成。
  - 每个 ITP 核同时支持整数和浮点处理。
  - 每个 ITP 核最多支持 2 次功能流水线处理（循环模式）。
  - 张量内运算：
    - 批归一化。
    - 偏置加法和减法。
    - 逐元素加法和减法。
    - ReLU/PReLU/Leaky ReLU。
    - 可编程 LUT 功能（非线性函数）。
    - 在平面（surface）/通道维度执行最大值/求和归约。
    - 归约后的 SFU 运算（DIV/RCP/SQRT/RSQRT）。
    - 最近邻/双线性插值。
  - 张量间运算：
    - 通过加法合并输入张量。
    - 输入张量拼接。
- 平面到张量处理（原文为 Planar-to-Tenor Processing，PTP）：
  - 最大值/最小值/平均池化。
  - ROI 池化。
  - 深度归约池化。
- 统一缓冲区（Unified Buffer，UnB）：
  - 支持使用方的预取、读和写。
  - 支持 ITP 的逐数据/逐平面自动预取。
  - 直接向外部存储器发出请求。
  - 专用 uDMA 支持上下文切换所需的预取或直接写出。
- 写缓冲区（Write Buffer，WrB）：
  - 两路写结果收集。
  - 专用 wDMA 用于输出激活值的输出。
  - 数据格式转换。
- 针对 AIFF 请求的段管理单元：
  - 8 段重映射。
  - ASID 重映射。
  - 段读/写权限。
- 解压缩：
  - 权重稀疏的传输中解压缩。

> [!note] 译注
> PDF 第 27 页原文写作 “Planar-to-Tenor Processing”，其中 “Tenor” 疑为 “Tensor” 的拼写错误。此处译为“平面到张量处理”，同时保留原文拼写与 PTP 缩写，供对照核查。

### DMA

- 二维/三维数据搬移。
- 立即搬移。
- 直接数据搬移。
- 各种神经网络数据格式转换：
  - `NCHW <-> NHWC`。
  - `NHWC <-> NC’HWC32`。
  - `NHWC <-> NC’HWC16`。
- 在以下数据格式下执行二维形状转置：
  - `NC’HWC32`。
  - `NC’HWC16`。
  - `NCHW`。
- 数据上采样。
- 针对 DMA 请求的段管理单元：
  - 8 段重映射。
  - ASID 重映射。
  - 段读/写权限。

### 同步

- 跨核/集群的任务同步。
- 同一核内的跨 TEC 同步。
- TEC 同步标志同步。
- TEC 内部流水线同步。

### TrustZone

- 支持 TrustZone 安全和非安全配置。

### 功耗感知

- Q-Channel 电源接口协议。
- NPU 顶层、集群级和核级电源域，不支持寄存器/存储器状态保持。

### 调试及其他特性

- 调试功能。
- 支持 NPU IP 软复位。

## 2.3 配置

原文 PDF 第 28-29 页。

NPU 具有不同的配置版本，可根据功能需求进行选择。本文档仅描述 X3-1304MP2 配置。

下表给出了详细的 NPU 配置。

**表 2-1：NPU 配置**

| 配置        | 项目               | X3-1304MP2 |
| --------- | ---------------- | ---------- |
| 多集群/多核    | 集群数量             | 1          |
| 多集群/多核    | 每个集群的核数量         | 2          |
| 多集群/多核    | 命令池数量            | 1          |
| TPC       | 每个核的 TEC 数量      | 4          |
| TPC       | 每个核的 AIFF 数量     | 2          |
| 存储器       | LSRAM 容量（每个 TEC） | 32KB       |
| 存储器       | L1 指令缓存容量（每个核）   | 64KB       |
| 存储器       | L1 数据缓存容量（每个核）   | 64KB       |
| 存储器       | 共享存储器容量（每个核）     | 128KB      |
| 存储器       | L2 缓存容量（每个集群）    | 512KB      |
| 存储器       | 全局存储器容量（每个集群）    | 8MB（4 个切片） |
| AIFF      | MAC 数量           | 4096       |
| AIFF      | 权重解压缩功能          | 支持         |
| AIFF      | UnB 容量           | 256KB      |
| AIFF      | MTP ACT RAM      | 64KB       |
| AIFF      | MTP 权重 RAM       | 50KB       |
| GDMA      | 通道数量             | 5          |
| AXI 主接口 1 | 总线数据宽度           | 512 位      |
| AXI 主接口 2 | 总线数据宽度           | 512 位      |
| AXI 主接口 3 | 总线数据宽度           | 512 位      |
| AXI 主接口 4 | 总线数据宽度           | 512 位      |
| 主机接口      | 协议               | AHB5       |

## 2.4 组成部分

原文 PDF 第 29-33 页。

### 2.4.1 Zhouyi X3 NPU 层次结构

原文 PDF 第 29-30 页。

Zhouyi X3 NPU 可以配置为单核、多核或多集群。默认情况下，它包含所有层次级别，并可能根据配置简化某些层级。

下图展示了 Zhouyi X3 NPU 的总体层次结构。

**图 2-2：NPU 层次结构**

![[Zhouyi/trm/assets/p030.png]]

图中文字对照（保留实例名和缩写）：

| 原文                            | 中文                            |
| ----------------------------- | ----------------------------- |
| NPU                           | NPU                           |
| NPU_Cluster_0                 | NPU 集群 0（实例名 `NPU_Cluster_0`） |
| NPU_core_0 / NPU_core_1       | NPU 核 0 / NPU 核 1（实例名原样保留）    |
| HOST                          | 主机                            |
| Task Scheduling Manager       | 任务调度管理器                       |
| Scalar + Vector               | 标量 + 向量                       |
| TEC_0 / TEC_1 / TEC_2 / TEC_3 | 任务执行单元 0 / 1 / 2 / 3（实例名原样保留） |
| L0 D-Cache                    | L0 数据缓存                       |
| L0 I-Cache                    | L0 指令缓存                       |
| Local Memory                  | 本地存储器                         |
| Heterogeneous Task Scheduler  | 异构任务调度器                       |
| GDMA                          | 全局直接存储器访问单元（GDMA）             |
| AIFF_0 / AIFF_1               | AI 固定功能单元 0 / 1（实例名原样保留）      |
| L1 Instruction Cache          | L1 指令缓存                       |
| L1 Data Cache                 | L1 数据缓存                       |
| Shared Memory                 | 共享存储器                         |
| ScratchPad GM                 | 暂存式全局存储器                      |
| L2 Data Cache                 | L2 数据缓存                       |
| Debug                         | 调试                            |
| PMU                           | 电源管理单元（PMU）                   |
| System MMU                    | 系统 MMU                        |
| SMMU                          | SMMU                          |
| 3rd Party IP                  | 第三方 IP                        |

### 2.4.2 顶层组成部分

原文 PDF 第 30 页。

#### 任务调度管理器

任务调度管理器（Task Scheduling Manager，TSM）充当面向 NPU 数据处理单元的主机任务接口。TSM 负责将任务初始化并调度到 NPU 核的数据处理单元。

#### NPU 集群

NPU 集群包含用于不同任务的所有数据处理单元。每个集群可以包含多个 NPU 核，以并行执行不同的主机任务。同一集群下的所有任务，在同一运行时段内需要共享同一个上下文。

#### 调试

调试接口用于实现调试功能，使外部调试通道能够连接到每个核。

### 2.4.3 NPU 集群内部

原文 PDF 第 31 页。

#### NPU 核

NPU 由用于执行已分配主机任务的处理单元组成。所有 NPU 核共享全局上下文，包括全局存储器和集群存储器映射寄存器（Memory Mapping Register，MMR）空间。每个核具有用于内部共享的专用共享存储器。

#### 全局存储器

全局存储器（Global Memory，GM）充当集群内所有 NPU 核的暂存存储器。GM 具有重映射功能，因此可以重映射到主机预设的地址区域。

GM 可以按多个页工作，这些页由 TSM 动态分配。

GM 具有同步功能，可将数据从外部存储器同步到 GM 缓冲区。

GDMA 用于将数据从 GM 缓冲区同步到外部存储器。

#### L2 缓存

L2 缓存是分布式只读缓存，用于缓存权重数据。它由 TSM 根据软件 TCB 进行维护。

### 2.4.4 NPU 核内部

原文 PDF 第 31-32 页。

#### 任务执行单元

任务执行单元（Task Execution Cell，TEC）由标量和向量处理单元组成。程序从每个 TEC 启动，不同 TEC 指向相同的起始 PC；每个 TEC 都具有用于程序执行的独立 PC。每个 TEC 都有可独占访问的本地存储器。

TEC 被视为处理不同数据对象的独立处理线程。每个 TEC 都可以向异步功能单元（例如 AIFF 和 DMA）发出独立的命令指令。此类命令指令的执行使用与该核相同的存储器设置。

#### 本地存储器

本地存储器（Local Memory，LM）供每个 TEC 访问其独占数据。与该本地存储器关联的 TEC 可以通过加载/存储指令和 DMA 指令访问它。

#### 全局直接存储器访问

每个 TEC 都可以独立地向全局直接存储器访问（Global Direct Memory Access，GDMA）单元发送请求。GDMA 单元负责跨不同存储器空间的数据搬移。GDMA 接收来自 TEC 的不同请求，并向相应的 TEC 返回执行结果和状态。

#### 共享存储器

共享存储器供一个核内的所有 TEC 使用。共享存储器具有固定的地址入口，供所有 TEC 和异步单元访问。

#### L1 数据缓存

L1 D-Cache 是一个核内所有 TEC 共享的数据缓存。它允许多个 TEC 同时取数，也服务于 AIFF/DMA 指令分派。

#### L0 指令缓存

L0 I-Cache 是每个 TEC 内独有的指令缓存单元。它处理取指请求，并在缓存命中时向取指单元返回指令。如果发生缓存未命中，请求会转发到 L1 I-Cache，以重新填充相应的缓存行。

#### L1 指令缓存

L1 I-Cache 是指令缓存单元，负责为取指单元获取指令。它允许多个 TEC 同时发出取指请求，并向取指单元返回指令。这些指令来自指令缓存存储器或外部存储器。

#### AI 固定功能单元

AI 固定功能单元（AI Fixed Function，AIFF）是用于加速固定运算的主要数据处理单元。AIFF 可以接收来自 TEC 的不同请求，并向相应的 TEC 返回执行结果和状态。

### 2.4.5 电源域

原文 PDF 第 32-33 页。

Zhouyi X3 NPU 支持 4 个电源域：

- 顶层电源域。
- 集群 0 电源域。
- 集群 0 中的核 0 电源域。
- 集群 0 中的核 1 电源域。

下表描述了 Zhouyi X3 NPU 支持的电源域。

**表 2-2：电源域说明**

| 电源域         | 说明                                                            |
| ----------- | ------------------------------------------------------------- |
| 顶层电源域       | 此域是 NPU 的顶层电源域。顶层电源域必须最先上电、最后下电。                              |
| 集群 0 电源域    | 此域是集群级电源域。                                                    |
| 核 `<n>` 电源域 | 在具有多个核的集群中，每个核都有一个核 `<n>` 电源域，其中 `n` 是核实例编号。每个核电源域都可以独立上电或下电。 |

电源管理单元（Power Management Unit，PMU）负责与 SoC 系统通信，以管理 NPU 电源域。

Zhouyi X3 NPU 支持 3 类时钟域：

- 系统时钟域：
  - 顶层时钟域。
  - 集群 0 时钟域。
  - 集群 0 中的核 0 时钟域。
  - 集群 0 中的核 1 时钟域。
- GM 时钟域。
- 调试时钟域。

Zhouyi X3 NPU 需要 3 路时钟输入：

- 一路用于顶层、集群 0、核 0 和核 1。
- 一路用于 GM，以考虑功耗要求。
- 一路用于调试模块。

Q-channel 用于控制每个电源域的时钟。PMU 处理 Q-channel 协议，并生成时钟和复位。

NPU 内部未实现电源控制和隔离控制。当电源域上电或下电时，为保证严格的时钟时序，需要进行复位。详细信息请参见《低功耗接口规范：ARM Q-Channel 和 P-Channel 接口》（*Low Power Interface Specification ARM Q-Channel and P-Channel Interfaces*）。

## 2.5 接口

原文 PDF 第 33-34 页。

NPU 处理器具有以下外部接口：

- 4 组 AXI 主接口。
- AHB 从接口。
- APB4 调试接口。
- 中断信号。
- 可测性设计（Design For Test，DFT）扫描使能信号。
- 用户定义端口（User Defined Port，UDP）接口。
- 核域接口的 Q-channel。
- 集群域接口的 Q-channel。
- 顶层域接口的 Q-channel。

### 2.5.1 AXI 主接口

原文 PDF 第 33 页。

共有 4 组 AXI4 接口。它们具有相同的属性，并连接到外部存储器系统。

AXI 主接口遵循《ARM AMBA AXI 和 ACE 协议规范》（*ARM AMBA AXI and ACE Protocol Specification*）中描述的 AXI4 标准。

### 2.5.2 AHB 从接口

原文 PDF 第 34 页。

处理器实现了一个 AMBA AHB5 从接口。这是一个 32 位宽的数据接口，可用于访问内部寄存器。

### 2.5.3 APB 调试接口

原文 PDF 第 34 页。

处理器实现了一个 AMBA APB4 从接口，作为 32 位宽的调试数据接口。只支持对齐访问。调试接口访问也支持 TrustZone。

调试接口在独立的调试时钟下运行。

### 2.5.4 中断信号

原文 PDF 第 34 页。

处理器提供一个中断输出信号。发生中断时，外部设备检查中断状态寄存器，以获取 NPU 状态。

### 2.5.5 DFT 扫描使能信号

原文 PDF 第 34 页。

DFT 扫描使能信号 `DFTSE` 是 DFT 的控制信号。`DFTSE` 有效时，设计处于测试模式。

### 2.5.6 UDP 接口

原文 PDF 第 34 页。

该接口为配置 NPU IP 的 SRAM 提供支持。

### 2.5.7 Q-channel 接口

原文 PDF 第 34 页。

处理器实现了 Q-channel 接口，以支持 4 个电源域。每个电源域可以具有独立的 Q-channel，但 PMU 仅覆盖一部分电源状态模式。

关于 Q-channel 接口的更多信息，请参见《低功耗接口规范：ARM Q-Channel 和 P-Channel 接口》（*Low Power Interface Specification ARM Q-Channel and P-Channel Interfaces*）。

## 2.6 支持的标准和规范

原文 PDF 第 34 页。

该处理器遵循或实现了相关的 Arm China 架构标准和协议，以及相关的外部标准。

## 2.7 设计任务

原文 PDF 第 34-35 页。

Zhouyi X3 NPU 以采用 Verilog HDL 编写的可综合寄存器传输级（Register Transfer Level，RTL）描述形式交付。在使用 Zhouyi X3 NPU 之前，必须对其进行实现、集成和编程。

以下每项任务可以由不同的参与方执行。每项任务都可能包含影响处理器行为和特性的实现及集成选择。

**实现**

实现方配置并综合 RTL，以生成硬宏单元。此任务包括将实际 RAM 和时钟门控单元集成到设计中。

**集成**

集成方将宏单元连接到 SoC 中。此任务包括将其连接到存储器系统和外设。

**编程**

在最后一项任务中，系统程序员开发用于配置和初始化处理器的软件，并测试应用软件。

最终器件的运行取决于以下因素。

**构建配置**

实现方选择影响 RTL 源文件预处理方式的选项。

这些选项通常决定是否包含某些逻辑，而这些逻辑会影响最终宏单元的面积、最高频率和特性中的一项或多项。

**配置输入**

集成方通过将输入绑定到特定值，来配置处理器的某些特性。这些配置设置会影响任何软件配置完成之前的启动行为。

它们也可能限制软件可用的选项。

**软件配置**

程序员通过将特定值写入寄存器来配置处理器。所选择的配置会影响处理器的行为。

## 2.8 产品修订版本

原文 PDF 第 35 页。

下表列出了不同产品修订版本之间的主要功能差异。

**表 2-3：产品修订版本**

| 修订版本 | 说明 |
| --- | --- |
| r0p0 | 首次发布 |

对文档有影响的功能变更也列在 **B.1 修订记录（Revisions）** 中。

上一章：[[Zhouyi/trm/01 引言 中文翻译]]。下一章：[[Zhouyi/trm/03 NPU核级功能 中文翻译]]。
