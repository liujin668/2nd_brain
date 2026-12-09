---
type: verification-plan
tags: [zhouyi, npu, verification, soc]
created: 2026-12-09
source_chat: 整理各种疑问
---

# Zhouyi X3 NPU 子系统与 SoC 集成验证方案及冒烟流程

> 来源：聊天“整理各种疑问”，2026-12-09 最终回答。
>
> 原问题：如果是你要做这个NPU的子系统验证(非IP验证，是子系统和SoC集成验证)，会是什么样的方案，另外具体说一下，冒烟的详细流程，比如用一个AXI SLAVE作为DDR的模型，在里面放什么样的描述符，通过什么样的方式启动整个系统等等

如果我来负责，我会搭建一套**以真实主机启动、真实总线访问和 DDR 数据比对为主线的子系统验证环境**，然后把相同的程序、输入数据和检查规则移植到 SoC 环境。

先给出最关键的结论：

> **AXI Slave 可以作为 DDR 的功能模型，但里面不能只放输入矩阵和 MTP 描述符。通常还需要放 TCB 任务链、TEC 可执行程序、程序使用的描述符和参数，以及输出、栈和临时缓冲区。主机通过 AHB 配置 TSM，NPU 才开始自主读取任务和执行程序。**

下面按“验证环境 → DDR 内容 → 启动流程 → 冒烟执行 → 比对和扩展用例”展开。

---

**1．验证目标和 DUT 边界怎么定**

子系统验证的核心问题是：

> NPU 集成进系统以后，软件提交的任务，能否通过正确的接口访问正确的地址，在正确的电源、时钟和权限条件下完成，并把正确结果和完成状态交回主机？

我会把以下内容作为主要验证对象：

| 验证对象 | 要证明什么 |
|---|---|
| 寄存器访问路径 | 地址译码、总线桥、数据位宽、安全属性正确 |
| NPU 到 DDR 的路径 | 四路 AXI、地址映射、字节通道、背压和返回数据正确 |
| 任务启动与完成 | TCB 能被正确读取、程序能执行、完成状态能回到主机 |
| 中断 | 路由、类型、来源、屏蔽和清除正确 |
| 存储集成 | SRAM wrapper、LM/SM/GM 配置、地址扩展和共享访问正确 |
| 时钟与复位 | 时钟关系、复位范围、复位后重新运行正确 |
| 低功耗 | PMU、Q-channel、隔离、上下电与任务执行配合正确 |
| SoC 软件协作 | CPU 缓存维护、驱动提交、结果读取和 buffer 生命周期正确 |

算子本身仍然需要做结果比对，但我不会在子系统层重新覆盖 MTP、VPE、FPU 的全部内部微架构场景。这里用算子作为**系统端到端验证的载荷**。

DUT 也不能永远只是裸 NPU：

```mermaid
flowchart TB
    HOST["子系统：主机 BFM / UVM sequence<br/>SoC：CPU 执行驱动或测试程序"]
    CTRL["真实控制总线 / 寄存器桥"]
    PMU["PMU 激励或真实 PMU"]
    DDR["AXI Slave DDR 功能模型<br/>统一共享的物理地址存储"]
    IRQ["子系统：IRQ monitor<br/>SoC：中断控制器与 CPU"]
    CHECK["协议检查 + 地址检查<br/>任务状态检查 + 输出比对"]

    subgraph DUT["按实际集成划定 NPU 子系统 DUT"]
        NPU["NPU RTL<br/>TSM / TEC / AIFF / GDMA"]
        PATH["实际集成的 AXI 适配、CDC、互联<br/>若配置则包含 SMMU / 防火墙"]
        CRG["时钟、复位、隔离及电源控制连接"]
        NPU <-->|"四路 AXI"| PATH
        CRG --> NPU
    end

    HOST --> CTRL --> NPU
    PMU <--> CRG
    PATH <--> DDR
    NPU -->|"IRQO"| IRQ
    CTRL -.监测.-> CHECK
    PATH -.监测.-> CHECK
    DDR -.结果读取.-> CHECK
    IRQ -.状态核对.-> CHECK
```

**如果实际 SoC 使用 AXI→AHB 桥配置 NPU，就要有用例经过这座桥。**直接驱动 NPU 的 AHB 接口可以帮助定位问题，但不能据此证明前面的桥和地址译码已经验证通过。

---

**2．AXI Slave DDR 模型应该怎么搭**

你的思路是对的，IIM 的参考环境本身就使用了：

```text
AHB master model：配置 NPU
APB master model：调试
AXI SRAM model：存放程序和数据
PMU + stim：提供电源控制、时钟和复位
```

其中，**AHB 是常规配置和启动路径，APB 是调试路径**。[[Zhouyi/iim/11 执行测试平台 中文翻译|IIM 第 11 章]]

我会采用：

```text
NPU AXI0 → slave responder 0 ─┐
NPU AXI1 → slave responder 1 ─┤
NPU AXI2 → slave responder 2 ─┼→ 同一个 memory backend
NPU AXI3 → slave responder 3 ─┘
```

**四个接口响应器可以独立，背后的数据必须形成统一的物理地址空间。**

例如：

```text
AXI0 写入地址 A
AXI2 随后读取地址 A
```

在满足相应的顺序要求后，必须看到同一份数据。如果四个 AXI Slave 各自维护一份互不相干的数组，就可能出现“一个端口写了，另一个端口读不到”。

如果实际互联做了地址交织、拆分或重映射，则先按真实规则还原各端口对应的系统地址。

DDR 模型至少应具备：

| 能力 | 用途 |
|---|---|
| 按字节寻址的共享存储 | 正确处理地址、字节通道和 `WSTRB` |
| 通过后门装载文件 | 快速预装程序、TCB、描述符和输入 |
| 前门 AXI 读写 | NPU 的实际访问必须走协议接口 |
| 可配置延迟和背压 | 从确定性冒烟扩展到压力测试 |
| 合法的多 ID、在途事务处理 | 验证实际互联行为 |
| 访问日志与区域权限检查 | 找出错误地址、越界写和异常访问 |
| 输出区导出 | 与 golden 数据比较 |

本版 IIM 给出的接口是四组 **512 位 AXI4 主口、48 位地址**。模型参数和 checker 应按实际交付配置设置。

首个冒烟用例，我会使用固定、较小的响应延迟，所有合法访问返回 `OKAY`。调通后再增加随机背压、合法乱序和错误响应。

---

**3．DDR 中到底要放什么**

这里要分清三个层次：

```text
TCB：告诉任务调度器运行什么任务

TEC 程序：真正执行指令，发起 DMA / AIFF 操作并等待

DMA / AIFF 描述符：告诉具体执行单元如何搬运或计算
```

它们不是同一种描述符。

以一个“输入搬入 → 卷积 → 输出写回”的任务为例：

| DDR 中的对象 | 谁读取 | 用途 |
|---|---|---|
| `init-TCB` | TSM | 初始化 GM、地址空间扩展、段管理等配置 |
| 后续 task-TCB | TSM，再经调度体系启动 TEC | 描述、组织和调度任务 |
| TEC 可执行程序 | TEC 取指路径 | 执行初始化、DMA、AIFF、等待及任务退出等代码 |
| 程序参数及 ABI 所需数据 | TEC | 提供程序所需的地址和参数 |
| GDMA 描述符 | DMA 指令相关路径 | 描述搬运的大小、步长、维度等 |
| AIFF activation descriptor | AIFF 描述符读取路径 | 激活值相关地址配置 |
| AIFF parameter descriptor | AIFF 描述符读取路径 | 权重、参数等地址配置 |
| AIFF control descriptor | AIFF 描述符读取路径 | 算子、尺寸、格式、步长及相关控制 |
| 输入和权重 | GDMA / AIFF | 实际参与运算的数据 |
| 输出、临时区、栈等 | 相应执行单元 | 接收结果、临时数据或程序运行数据 |

**纯 DMA 冒烟不需要人为增加 AIFF 描述符。**放什么，取决于所运行的 TEC 程序实际引用什么。

对于 AIFF 指令，TRM 已明确：

```text
Rd → activation descriptor
Rn → parameter descriptor
Rm → control descriptor
```

但对 TCB，当前 TRM 给出了调度机制，**没有提供足够完整的二进制打包定义，让我们仅凭手册可靠地手写一份可运行 TCB**。

因此，我会直接复用与 RTL 版本匹配的：

- 官方 testcase 的 TCB 和程序镜像；
- SDK/runtime 生成的任务数据；
- 对应的装载地址、重定位信息和启动脚本。

不会先随便定义一个 `struct tcb`，再期待硬件能识别。

**一个示意性的 DDR 布局如下**

下面只是自定义用例的布局示例，不是交付包规定的地址：

```text
系统物理地址                    内容

0x0000_8000_0000                TCB 命令链，首项为 init-TCB
0x0000_8010_0000                TEC 程序
0x0000_8020_0000                DMA / AIFF 描述符及参数
0x0000_8030_0000                程序运行数据、栈
0x0000_8040_0000                临时缓冲区
0x0000_9001_0000                权重
0x0000_A001_0000                输入
0x0000_B001_0000                输出
```

这里还要区分 **DDR 物理地址**和**NPU 程序或描述符使用的地址**。

例如选择：

```text
ASID0 base = 0x0000_8000_0000
程序中的某个工作区地址 VA = 0x0020_0000

对应外部 PA = base + VA
            = 0x0000_8020_0000
```

首轮可以使用简单映射，后续必须增加高于 4GB 的地址，检查高位是否被截断。

**预编译 bin 不能任意换装载地址。**改地址时，需要同步处理程序、TCB、描述符和参数中的相关指针或重定位信息；不能只修改 `load_bin()` 的基址。

---

**4．第一层冒烟，我会先跑官方 `TEST_DMA_4P`**

IIM 明确把 `TEST_DMA_4P` 列为最简单、应优先调试的用例。

我会分两步：

1. 在官方参考环境中跑通，确认交付包、仿真配置和镜像本身正常。
2. 把同一份镜像及启动流程移植到真正的子系统环境中。

手册中的 VCS 运行形式是：

```sh
cd <交付目录>/X3-1304MP2/testbench/sim/run/
./run_case.sh runvcs TEST_DMA_4P
```

移植时，我会重点找这些内容：

```text
testcase/               程序 bin、源数据、预期结果
top/stim.v              装载、复位和测试控制流程
models/peripheral/      AHB、APB、AXI memory 模型
run/run_case.sh         用例选择及仿真参数
```

要提取的不是只有某个输入数据文件，而是整个“可运行用例包”：

```text
镜像文件 + 装载地址 + TCB 数量
+ 寄存器初始化序列
+ 完成判据 + 输出地址/长度 + golden
```

对于自己编写的最小 DMA 程序，可以安排：

```text
DDR_SRC → GDMA → SM 临时区
                    ↓
                GDMA
                    ↓
                 DDR_DST
```

TEC 程序的逻辑是：

```text
发起第一笔 DMA：DDR_SRC → SM
WFE mode 1：等待第一笔 DMA 完成

发起第二笔 DMA：SM → DDR_DST
WFE mode 1：等待第二笔 DMA 完成

按运行时规定退出任务
```

测试数据不要全零。例如：

```text
输入长度：1024 字节
输入第 i 字节：(37*i + 11) & 0xFF
输出区初值：0xA5
```

完成后要求：

```text
DDR_DST[0:1023] == DDR_SRC[0:1023]
```

还要检查输出区确实被写入、前后保护区未损坏，以及没有协议错误。这样能较容易发现字节通道颠倒、地址偏移和 `WSTRB` 错误。

---

**5．主机具体怎么启动 NPU**

本版 X3 的启动入口是 **TSM Command Schedule Control Handle**，不是某个泛称的 `START` 寄存器。

以下都是 **NPU 寄存器窗口内偏移**。SoC 中的完整地址还需要加实际分配的 `NPU_CSR_BASE`：

| 偏移 | 寄存器 | 冒烟中关注的内容 |
|---|---|---|
| `0x0000` | TSM Command Schedule Control Handle | `cmd_type=1` 创建池；`4` 普通分派；`5` 指定核直接分派 |
| `0x0008` | TSM Command Schedule Address High | TCB 链基址 `[47:32]` |
| `0x000C` | TSM Command Schedule Address Low | TCB 链基址低位，低 12 位保留 |
| `0x0018` | TSM Status | bit31：上一条调度命令失败 |
| `0x001C` | TSM Command Schedule TCB Number | 任务链的 TCB 数量 |
| `0x0804` | Command Pool 0 Status | bit6 idle、bit5 timeout、bit4 error、bit0 done |
| `0x0808` | Command Pool 0 Interrupt Control | 中断域和类型使能 |
| `0x081C` | Command Pool 0 Secure Configuration | 命令池安全属性 |
| `0x0C00` | Cluster 0 Configuration | 读取实际核、TEC、AIFF 配置 |
| `0x0C04` | Cluster 0 Control | 集群使能、核掩码和启用核数量 |

这些定义来自 [[Zhouyi/trm/00_sources/Zhouyi_X3_NPU_TRM_7030001_0000_01_en.pdf|TRM 第 67–92 页、附录 A.3]]。完整初始化和等待顺序应以匹配版本的交付驱动或参考用例为基线。

我会把启动 sequence 写成下面几步。

**① 建立时钟、电源和复位前提**

第一轮保持相关电源域运行，不把动态下电混入最初的冒烟。

- 使用参考 `stim` 中经过验证的时钟关系。
- 按要求施加各级复位；IIM 给出的复位有效时间至少为 16 个 `SYSCLK` 周期。
- 按实际 RTL/UPF 的定义解除隔离。
- PMU 保持合法的运行请求，等待相应状态。
- 不通过 force 内部状态来“绕过”启动问题。

IIM 的上电顺序文字有歧义，因此我不会单凭那几句话自行编造一个确定的复位波形。

**② 预装 DDR 镜像**

由 UVM loader 通过**DDR 模型的后门接口**完成：

```text
TCB、程序、描述符、参数、输入 → 指定的 DDR 地址
输出区 → 初始化成 sentinel
合法的预取/对齐填充区 → 按镜像要求准备
```

这里后门操作的是测试平台的 memory model，不是强行写 NPU 内部寄存器或 SRAM。

**③ 通过前门读取并配置 NPU**

由 AHB master 发起真实总线事务：

- 读取版本、配置和状态，确认访问路径正确。
- 按用例要求使能集群和核。
- 核对安全属性。
- 配置中断，处理残留状态。

`Cluster 0 Control` 中：

```text
cluster_en = 1
core_en_num = 合法的 1 或 2
core_en = 对应物理核掩码
```

本版 `tec_en_num` 是只读字段，所以不能通过该寄存器随意把硬件 TEC 数量改成 1。最小用例可以只提交一个任务。

**④ 创建命令池**

向 `0x0000` 提交 `cmd_type=1`，随后按参考驱动的方式确认创建状态，并检查 `TSM Status.cmd_fail`。

**⑤ 配置 TCB 链地址和数量**

TCB 链基址要求 **4KB 对齐**。

```c
/* 概念代码，mmio_write32 是测试平台/驱动提供的访问函数 */
mmio_write32(NPU_CSR_BASE + 0x0008,
             (tcb_pa >> 32) & 0xFFFF);

mmio_write32(NPU_CSR_BASE + 0x000C,
             tcb_pa & 0xFFFFF000);

mmio_write32(NPU_CSR_BASE + 0x001C,
             case_image.tcb_count);
```

注意：**整个低地址寄存器写的是地址低 32 位中已对齐的值，不是先把地址右移 12 位再直接写进去。**

TCB 数量取自用例镜像及对应软件约定，不自行假设“init 加 task，所以一定填 2”。

**⑥ 提交执行命令**

向 `0x0000` 提交：

```text
cmd_type = 4：执行核由硬件选择
```

或使用参考用例要求的直接分派：

```text
cmd_type = 5：同时配置直接分派的 cluster/core 字段
```

写入后检查命令是否失败。不能把 `abort_done` 误认为每条命令的通用完成状态。

---

**6．启动以后，谁做什么、数据从哪里到哪里**

这部分可以直接作为冒烟 monitor 的阶段划分。

| 阶段 | 操作方 | 起点 → 终点 | 应观察到的现象 |
|---|---|---|---|
| 预装 | TB loader | 用例文件 → DDR 模型 | 文件内容、地址和长度正确 |
| 提交 | AHB master/CPU | 主机寄存器写 → NPU TSM | 地址、数据、安全属性和响应正确 |
| 初始化任务 | TSM | DDR 的首个 `init-TCB` → 调度及配置路径 | 出现 TCB 区域的读取，没有解析错误 |
| 任务调度 | TSM/TTS/TTM | 后续 task-TCB → TEC 任务启动 | 调度推进 |
| 执行程序 | TEC 取指路径 | DDR 程序区 → TEC 指令执行 | 出现合法取指流量 |
| DMA | GDMA | 指定源区域 → 指定目标区域 | 搬运地址、长度、数据正确 |
| AIFF，若用例需要 | AIFF 描述符读取和计算路径 | 描述符、输入、权重 → MTP/后处理 | 合法的参数和数据访问 |
| 输出写回 | GDMA 或 AIFF 的输出路径 | 运算/搬运结果 → DDR 输出区 | 有正确的写地址、数据和 byte enable |
| 完成 | 任务执行及 TSM 状态机制 | 任务退出 → 状态/IRQ | 对应的完成记录或错误记录 |
| 比对 | TB scoreboard/主机软件 | DDR 输出区 → golden 比较 | 输出、状态及保护区均符合预期 |

这里有一个硬性要求：

> **第一个 TCB 必须是 `init-TCB`。TRM 明确说明，否则命令池会记录错误并终止命令。**

`init-TCB` 会参与 GM、地址空间扩展和段管理配置。后面的 task-TCB 才用于任务调度和 TEC 执行。

完整关系可以理解为：

```text
主机写 TSM
    ↓
TSM 从 DDR 读 init-TCB 和 task-TCB
    ↓
启动 TEC
    ↓
TEC 从 DDR 取指执行
    ↓
TEC 发出 DMA / AIFF 指令
    ↓
GDMA / AIFF 读取各自需要的数据
    ↓
输出写回 DDR
    ↓
程序按运行时约定退出
    ↓
主机读取完成状态和中断信息
    ↓
比对输出
```

**在 DDR 放好 AIFF 描述符后，它不会自行开始运算。还必须有相应的 TEC 程序发出 AIFF 指令。**

---

**7．完成等待怎么做，不能只等一个 IRQ**

我会同时监测：

```text
任务链完成状态
错误和超时状态
IRQ 记录
AXI 协议与访问错误
整个测试的 watchdog
```

有两个容易误判的地方。

**第一，`idle=1` 不是 PASS。**

命令池复位后就可能是 idle。因此：

```text
读取 idle = 1
```

不能证明任务已经执行过。

本例需要确认提交成功，并看到预期的任务链/软件线程完成状态。PCP0 的 `done` 对应线程退出，不能把某个中间事件当作整个用例完成。

**第二，第一条 IRQ 不一定是任务完成。**

它可能是错误、异常、软件信号或其他层级的事件。

本版 TSM 提供：

```text
0x0080：IRQ pending 槽及 clear_busy 状态

槽 n：
0x0A00 + 0x10*n：类型信息
0x0A04 + 0x10*n：TCB pointer
0x0A08 + 0x10*n：IRQ signal ID
0x0A0C + 0x10*n：IRQ signal flag
```

处理顺序应是：

1. 读取 pending 状态。
2. 读取并记录对应槽的类型、来源和 TCB 信息。
3. 判定是不是本测试预期的完成或错误事件。
4. 按该寄存器的 W1C 和 `clear_busy` 规则清除。
5. 检查后续状态。

**先清槽再读详情，会丢失诊断信息。**

另外，`IRQO` 是电平信号，多个事件可以合并在同一次持续有效期间，不能简单要求“提交一次任务，就一定产生一个独立上升沿”。

最终 PASS 条件应类似：

```text
提交成功
AND 预期任务链完成
AND 无非预期错误/超时
AND 输出内容正确
AND 无越界写
AND 无协议错误
AND 中断状态及清除行为正确
```

---

**8．第二层冒烟：把真实 AIFF 运算接进来**

DMA 闭环通过后，我会优先移植官方：

```text
TEST_RESNET_CONV3X3
```

这样可以先验证真实的程序和描述符格式，而不用在环境尚未稳定时同时调试编译器、描述符打包和总线连接。

后面再加入便于人工核对的小卷积，例如前面讨论的：

```text
4×4 输入，单通道
3×3 卷积核
stride=1，padding=0
```

如果配置为保留原始 INT32 输出、不做 bias、激活和缩放，则那个例子的输出为：

```text
30  35
50  55
```

这个用例中，DDR 要增加正确的：

```text
AIFF ACT descriptor
AIFF PARAM descriptor
AIFF CTRL descriptor
权重及相关参数
```

三类描述符负责的事情不同：

| 描述符 | 需要表达的内容 |
|---|---|
| ACT | 输入、输出及相关激活值地址配置 |
| PARAM | 权重及后处理参数等地址配置 |
| CTRL | 数据类型、张量尺寸、卷积核、步长、padding、模式及后处理控制等 |

TRM 中这些描述符要求 **256 位，即 32 字节对齐**；不要误读成 256 字节。

同时注意两个问题：

- 逻辑上的 `4×4×1` 张量，实际内存可能采用通道分块、padding 和特殊权重布局。**不能直接把 Python 矩阵逐元素展开，就认定它是合法的 AIFF 输入镜像。**
- AIFF 控制描述符中的 `EOF/NOE` 是该描述符链的定义，不能拿来当成 TCB 链的结束标志。

因此，golden 生成要跟实际数据格式和量化配置一致。首次使用交付工具生成的镜像和参考输出，随后用独立的小算例加强核对。

---

**9．Reference model 和 scoreboard 怎么做**

在子系统层，我会采用分工明确的几类检查，而不是重写一个周期精确的 NPU。

| 检查模型 | 输入依据 | 检查内容 |
|---|---|---|
| 寄存器模型 | 寄存器规范与主机访问 | 配置正确、访问合法、状态行为正确 |
| 地址和权限模型 | 用例 manifest、ASID/ASX、系统映射 | AXI 请求是否访问正确区域、是否越界或越权 |
| 协议 checker | 实际 AHB/AXI/Q-channel 事务 | 握手、稳定性、顺序和响应是否合法 |
| 任务状态模型 | 提交记录、状态和 IRQ 详情 | 任务有没有丢失、错误归属、重复完成或无法结束 |
| 输出 reference model | 原始输入、权重及算子配置 | 最终输出是否正确 |
| 内存完整性检查 | 写事务与缓冲区边界 | 输入、描述符、保护区是否被意外修改 |

输出 reference model 可以是：

- 官方功能模型或工具生成的 golden；
- 对简单 DMA、向量和卷积用例，使用独立 Python/C 模型；
- 整数按规定的截断、饱和和量化规则比较；
- 浮点按模型约定采用逐位或容差比较。

**不要求 AXI 请求逐拍、逐笔顺序与参考模型一致。**缓存、预取和调度可能改变访问顺序。

但也不能只比较最终输出：

```text
输出正确
≠ 没有越界写
≠ 没有非法访问
≠ 中断路径正确
≠ 所有 AXI 端口都被覆盖
```

地址模型的预期必须来自配置和缓冲区布局，不能直接把 DUT 发出的地址拿来作为自己的期望地址。

---

**10．冒烟以后如何扩展成完整的子系统/SoC 方案**

我会按下面的顺序扩展：

| 阶段 | 主要用例 |
|---|---|
| 基本连通 | 寄存器访问、`TEST_DMA_4P`、`TEST_SPU` |
| 执行路径 | `TEST_VPE`、`TEST_FPU`、`TEST_RESNET_CONV3X3` |
| 并发共享 | `TEST_TS_2CORE`、连续提交、读写竞争、不同端口背压 |
| 地址集成 | 高于 4GB 地址、ASID base/limit、不同 DDR 区域、合法边界访问 |
| 中断与错误 | mask/clear、连续完成、多个 pending 事件、受控总线错误、超时与恢复 |
| 电源复位 | 空闲复位、规范允许的忙时复位、Q-channel 下电/拒绝/唤醒、UPF 仿真 |
| SoC 软件 | 真实 CPU 提交、缓存维护、GIC 路由、驱动读取结果 |
| 系统竞争与性能 | NPU 与 CPU/DMA 等竞争内存，按系统预算检查吞吐和延迟 |

还需要明确两项范围：

- NPU 顶层是 AXI4 接口，不能仅因为内部有缓存一致性，就认定它天然与 SoC CPU 全系统一致。外部 coherent bridge、SMMU 和 CPU cache maintenance，要按实际集成方案验证。
- AXI DDR 功能模型可以验证数据和协议，不能证明 DDR PHY、电气和训练正确，也不能用零延迟 memory model 的结果代表真实 DDR 性能。

最终移植到 SoC 时，我希望**保留同一套镜像、manifest、golden 和任务检查规则**，主要替换两端：

```text
AHB 主机 BFM
    → CPU 执行真实测试程序/驱动

直接 IRQ monitor
    → 中断控制器路由 + CPU 中断处理
```

这样，同一个用例在子系统通过、SoC 失败时，就能重点沿着新增的控制总线、地址转换、缓存维护和中断路径定位，而不用重新怀疑整套算子程序。

