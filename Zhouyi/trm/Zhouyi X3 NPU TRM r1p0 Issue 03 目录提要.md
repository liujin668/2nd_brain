---
type: outline
tags: [zhouyi, npu, architecture, reference]
source_revision: "r1p0 / Issue 03"
---

# Arm China Zhouyi X3 NPU Technical Reference Manual

**Arm China Zhouyi X3 NPU 技术参考手册 · 目录提要**  
**产品版本** r1p0　**文档版本** Issue 03

页码沿用原目录。附录 A 仅列出 A.1 至 A.10 的节名和起始页。

## 1 Introduction 引言 · p19

- 1.1 Product revision status 产品修订状态 · p19
- 1.2 Intended audience 目标读者 · p19
- 1.3 Conventions 约定 · p19
- 1.4 Additional reading 补充阅读资料 · p21
- 1.5 Feedback 反馈 · p22

## 2 The Zhouyi X3 NPU 周易 X3 NPU · p23

- 2.1 Overview 概述 · p23
- 2.2 Features 特性 · p23
- 2.3 Configuration 配置 · p28
- **2.4 Components 组件 · p29**
  - NPU hierarchy NPU 层次结构 · p29
  - Top-level components 顶层组件 · p30
  - Inside an NPU Cluster NPU 集群内部 · p31
  - Inside an NPU Core NPU 核内部 · p31
  - Power domains 电源域 · p32
- **2.5 Interfaces 接口 · p33**
  - AXI master AXI 主接口 · p34
  - AHB slave AHB 从接口 · p34
  - APB debug APB 调试接口 · p34
  - Interrupt 中断信号 · p34
  - DFT scan enable DFT 扫描使能信号 · p34
  - UDP · p34
  - Q-Channel · p34
- 2.6 Supported standards and specifications 支持的标准和规范 · p35
- 2.7 Design tasks 设计任务 · p35
- 2.8 Product revisions 产品修订记录 · p36

## 3 NPU core level functions NPU 核级功能 · p37

- 3.1 Core overview 核概述 · p37
- **3.2 TEC 任务执行单元 · p37**
  - VLIW instruction VLIW 指令 · p38
  - TEC pipeline stage TEC 流水线阶段 · p39
  - Scalar Processing Unit 标量处理单元 · p39
  - Vector Processing Engine 向量处理引擎 · p40
  - Floating-point Processing Unit 浮点处理单元 · p41
  - Load Store Unit 加载/存储单元 · p41
  - Local Memory 本地存储器 · p42
  - L1 data cache L1 数据缓存 · p42
  - L0 instruction cache L0 指令缓存 · p43
  - L1 instruction cache L1 指令缓存 · p43
- **3.3 AI Fixed Functions AI 固定功能 · p44**
  - AIFF instructions AIFF 指令 · p44
  - MTP · p47
  - ITP · p49
  - PTP · p51
  - Weight Compression Format 权重压缩格式 · p53
- 3.4 Segment Management Unit 段管理单元 · p53
- 3.5 Synchronization function 同步功能 · p55
- 3.6 Direct Memory Access 直接存储器访问 · p57

## 4 NPU top-level functions NPU 顶层功能 · p61

- 4.1 Task scheduler 任务调度器 · p61
- 4.2 TrustZone · p63
- **4.3 Debug function 调试功能 · p63**
  - DAP interface DAP 接口
  - TrustZone compliance TrustZone 兼容性

## 5 Memory map 内存映射 · p64

- 5.1 Memory space 存储空间 · p64
- 5.2 Cluster region 集群区域 · p64
- 5.3 Core region 核区域 · p64
- 5.4 Address space extension 地址空间扩展 · p65

## Appendix A NPU registers 附录 A　NPU 寄存器 · p67

| 节号 | 英文名称 | 中文名称 | 起始页 |
| --- | --- | --- | ---: |
| A.1 | NPU system registers | NPU 系统寄存器 | p67 |
| A.2 | NPU general-purpose registers summary | NPU 通用寄存器汇总 | p67 |
| A.3 | Host-TSM registers summary | Host-TSM 寄存器汇总 | p68 |
| A.4 | TEC registers summary | TEC 寄存器汇总 | p100 |
| A.5 | GDMA registers summary | GDMA 寄存器汇总 | p139 |
| A.6 | AIFF registers summary | AIFF 寄存器汇总 | p147 |
| A.7 | Cluster MMR registers summary | 集群 MMR 寄存器汇总 | p266 |
| A.8 | Cluster NoC MMR registers summary | 集群 NoC MMR 寄存器汇总 | p268 |
| A.9 | Core MMR registers summary | 核 MMR 寄存器汇总 | p270 |
| A.10 | DBG CSR registers summary | DBG CSR 寄存器汇总 | p275 |

## Appendix B Document revisions 附录 B　文档修订记录 · p309
