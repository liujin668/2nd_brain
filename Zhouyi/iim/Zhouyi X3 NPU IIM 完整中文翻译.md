---
type: translation-index
tags: [zhouyi, npu, iim, integration, implementation, translation]
aliases: ["Zhouyi X3 NPU 集成与实现手册中文翻译", "周易X3 NPU IIM中文翻译"]
source_document: "7030002_0000_04_en"
source_revision: "r0p0 / Issue 04"
source_release_date: 2024-12-30
source_pages: "1-54"
confidentiality: Confidential
created: 2026-12-09
---

# Zhouyi X3 NPU IIM 完整中文翻译

原手册：**Arm China Zhouyi X3 NPU Integration and Implementation Manual**，中文为“安谋科技 Zhouyi X3 NPU 集成与实现手册”。文档编号 `7030002_0000_04_en`，产品修订 `r0p0`，版本 **Issue 04**，发布日期 **2024 年 12 月 30 日**。

本译文覆盖原 PDF 全部 **54 页**：封面、发布与声明信息，正文 **第 1–13 章**，以及 **附录 A**。原 PDF 第 5–7 页的目录整理为下方章节导航，不重复抄录页眉页脚。

原文：[[Zhouyi/iim/00_sources/Zhouyi_X3_NPU_IIM_7030002_0000_04_en.pdf|IIM 英文手册]]。返回 [[Zhouyi/00 Zhouyi 文档导航]]；参阅 [[Zhouyi/trm/Zhouyi X3 NPU TRM 前五章中文翻译|TRM 前五章中文翻译]]。

## 章节导航

| 章节 | 中文译文 | 英文原文页码 |
|---|---|---|
| 封面、发布信息与声明 | [[Zhouyi/iim/00 文档信息与声明 中文翻译\|00 文档信息与声明 中文翻译]] | [[Zhouyi/iim/00_sources/Zhouyi_X3_NPU_IIM_7030002_0000_04_en.pdf#page=1\|1–7]] |
| 1 Introduction | [[Zhouyi/iim/01 引言 中文翻译\|01 引言 中文翻译]] | [[Zhouyi/iim/00_sources/Zhouyi_X3_NPU_IIM_7030002_0000_04_en.pdf#page=8\|8–12]] |
| 2 The Zhouyi X3 NPU | [[Zhouyi/iim/02 Zhouyi X3 NPU 中文翻译\|02 Zhouyi X3 NPU 中文翻译]] | [[Zhouyi/iim/00_sources/Zhouyi_X3_NPU_IIM_7030002_0000_04_en.pdf#page=13\|13–18]] |
| 3 Configuration guidelines | [[Zhouyi/iim/03 配置指南 中文翻译\|03 配置指南 中文翻译]] | [[Zhouyi/iim/00_sources/Zhouyi_X3_NPU_IIM_7030002_0000_04_en.pdf#page=19\|19–20]] |
| 4 Key integration points | [[Zhouyi/iim/04 集成要点 中文翻译\|04 集成要点 中文翻译]] | [[Zhouyi/iim/00_sources/Zhouyi_X3_NPU_IIM_7030002_0000_04_en.pdf#page=21\|21]] |
| 5 Functional integration guidelines | [[Zhouyi/iim/05 功能集成指南 中文翻译\|05 功能集成指南 中文翻译]] | [[Zhouyi/iim/00_sources/Zhouyi_X3_NPU_IIM_7030002_0000_04_en.pdf#page=22\|22–28]] |
| 6 DFT integration guidelines | [[Zhouyi/iim/06 DFT集成指南 中文翻译\|06 DFT集成指南 中文翻译]] | [[Zhouyi/iim/00_sources/Zhouyi_X3_NPU_IIM_7030002_0000_04_en.pdf#page=29\|29–30]] |
| 7 Key implementation points | [[Zhouyi/iim/07 实现要点 中文翻译\|07 实现要点 中文翻译]] | [[Zhouyi/iim/00_sources/Zhouyi_X3_NPU_IIM_7030002_0000_04_en.pdf#page=31\|31–32]] |
| 8 Floorplan guidelines | [[Zhouyi/iim/08 布局规划指南 中文翻译\|08 布局规划指南 中文翻译]] | [[Zhouyi/iim/00_sources/Zhouyi_X3_NPU_IIM_7030002_0000_04_en.pdf#page=33\|33–34]] |
| 9 Netlist dynamic verification | [[Zhouyi/iim/09 网表动态验证 中文翻译\|09 网表动态验证 中文翻译]] | [[Zhouyi/iim/00_sources/Zhouyi_X3_NPU_IIM_7030002_0000_04_en.pdf#page=35\|35]] |
| 10 Sign-off | [[Zhouyi/iim/10 签核 中文翻译\|10 签核 中文翻译]] | [[Zhouyi/iim/00_sources/Zhouyi_X3_NPU_IIM_7030002_0000_04_en.pdf#page=36\|36–38]] |
| 11 Execution testbench | [[Zhouyi/iim/11 执行测试平台 中文翻译\|11 执行测试平台 中文翻译]] | [[Zhouyi/iim/00_sources/Zhouyi_X3_NPU_IIM_7030002_0000_04_en.pdf#page=39\|39–45]] |
| 12 Low-power integration | [[Zhouyi/iim/12 低功耗集成 中文翻译\|12 低功耗集成 中文翻译]] | [[Zhouyi/iim/00_sources/Zhouyi_X3_NPU_IIM_7030002_0000_04_en.pdf#page=46\|46–50]] |
| 13 Memory integration | [[Zhouyi/iim/13 存储器集成 中文翻译\|13 存储器集成 中文翻译]] | [[Zhouyi/iim/00_sources/Zhouyi_X3_NPU_IIM_7030002_0000_04_en.pdf#page=51\|51–53]] |
| Appendix A Document revisions | [[Zhouyi/iim/附录A 文档修订 中文翻译\|附录A 文档修订 中文翻译]] | [[Zhouyi/iim/00_sources/Zhouyi_X3_NPU_IIM_7030002_0000_04_en.pdf#page=54\|54]] |

## 译文约定

- 保留章节编号、图号、表号、原文页码以及所有接口名、信号名、参数名、模块名和命令。
- 正文、列表、表格及图内文字译为中文；原图通过原页截图嵌入，并提供中文标签或内容说明。
- 信号的高低有效、位宽、范围、数值、时序顺序与限制条件按原文保留。
- 原文中疑似笔误、交叉引用错误或前后不一致之处，用“译注”与译文正文分开，不替原文作技术修正。
- 目录链接与配图链接均使用完整的 Obsidian 库内路径，避免与 `trm` 中的同名章节混淆。
- 英文源文件副本位于 `00_sources`；原 PDF 的页序与印刷页码一致。`assets` 保存全部 54 页截图，正文按需要嵌入含图页面。

## 常用术语

| 英文 | 本译文用语 |
|---|---|
| Integration | 集成 |
| Implementation | 实现 |
| Sign-off | 签核 |
| Floorplan / Floorplanning | 布局规划 |
| Place-and-route | 布局布线 |
| Static timing analysis，STA | 静态时序分析 |
| Logical equivalence checking，LEC | 逻辑等价性检查 |
| Design for test，DFT | 可测试性设计 |
| Execution testbench | 执行测试平台 |
| Power domain / Power island | 电源域 / 电源岛 |
| Isolation | 隔离 |
| Retention | 保持 |
| Assert / Deassert | 置为有效 / 解除有效；结合信号极性理解 |
| Outstanding transaction | 在途事务 |
| User-defined port，UDP | 用户定义端口 |

## 连续阅读

以下嵌入全部章节，适合在 Obsidian 阅读视图中连续阅读。也可通过上方导航单独打开各章。

![[Zhouyi/iim/00 文档信息与声明 中文翻译]]

![[Zhouyi/iim/01 引言 中文翻译]]

![[Zhouyi/iim/02 Zhouyi X3 NPU 中文翻译]]

![[Zhouyi/iim/03 配置指南 中文翻译]]

![[Zhouyi/iim/04 集成要点 中文翻译]]

![[Zhouyi/iim/05 功能集成指南 中文翻译]]

![[Zhouyi/iim/06 DFT集成指南 中文翻译]]

![[Zhouyi/iim/07 实现要点 中文翻译]]

![[Zhouyi/iim/08 布局规划指南 中文翻译]]

![[Zhouyi/iim/09 网表动态验证 中文翻译]]

![[Zhouyi/iim/10 签核 中文翻译]]

![[Zhouyi/iim/11 执行测试平台 中文翻译]]

![[Zhouyi/iim/12 低功耗集成 中文翻译]]

![[Zhouyi/iim/13 存储器集成 中文翻译]]

![[Zhouyi/iim/附录A 文档修订 中文翻译]]
