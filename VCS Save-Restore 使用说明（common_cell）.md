# Save/Restore（S/R）使用说明

> [!info] 来源
> 根据用户提供的 7 张 `save_restore.md` 截图提取整理。已合并截图重叠内容，恢复代码块、表格和长行；技术结论与实测输出保留原文，未在本次执行仿真或另行验证。

> 适用范围：`verif/common/common_cell` 验证环境
> 我的理想状态：1.可以把PCIE case跑到LTSSM training结束，然后改写test/seq， 然后只编译这个test，并且接着training之后跑。
> 那么save restore功能就是支持1000ns以后跑，而dtl是为了只编译test

---

## 1. 功能概述

Save/Restore（S/R）用于：仿真跑到某个**检查点（checkpoint）**时，把整个仿真状态（所有信号值、寄存器、UVM 对象、`n_checks` 计数器等）存成一个**快照**；之后从快照恢复，跳过前面已经跑过的部分，从检查点接着跑。

典型用途：

```text
跑 comb_test 到 1000ns → save 快照
                ↓
从快照 restore → 接着从 1000ns 跑到底（前面 1000ns 被跳过）
```

**关键区分**：

| 需求 | 用什么 | 本环境状态 |
|---|---|---|
| 同一个 test 存点后接着跑（如 comb_test 存 1000ns 续跑） | **S/R** | ✔ 已实现（本文档） |
| 换一个 test 接着跑（如 random_test 接着 comb_test 的快照） | DTL + S/R | ❌ 未实现（需要 `refresh_test` + sub-phase 改造） |

---

## 2. 实现方式

### 2.1 核心机制

VCS 的 S/R 通过 **UCLI 的 `save` / `restore` 命令**实现。

> ⚠️ 注意：**不是** `$save` / `$restore` 系统任务。VCS 里这两个系统任务未定义，直接写进 RTL/TB 会报编译错误：
>
> ```text
> Error-[UST] Undefined System Task Call: '$restore'
> ```
>
> 所以必须走 UCLI（`-ucli -do <脚本>`）。

### 2.2 流程

1. `save`：simv 以 `-ucli -do save_snap.tcl` 运行，脚本先 `run <时间>` 跑到检查点，再 `save <快照名>`。
2. `restore`：simv 以 `-ucli -do restore_snap.tcl` 运行，脚本先 `restore <快照名>`（仿真状态跳回检查点），再 `run` 跑到底。

### 2.3 Makefile 目标

在 `Makefile.acs_common_cell` 里定义了两个目标，本质是复用 `make ncrun` 并追加 UCLI 脚本：

```makefile
save:
	$(MAKE) ncrun tc=$(tc) mode=$(mode) WAVE=none udr="-ucli -do $(SCRIPT_DIR)/save_snap.tcl"

restore:
	$(MAKE) ncrun tc=$(tc) mode=$(mode) WAVE=none udr="-ucli -do $(SCRIPT_DIR)/restore_snap.tcl"
```

说明：

- `WAVE=none`：避免和 FSDB dump 的 `-ucli -do dump_fsdb.tcl` 冲突（一个 simv 只能挂一个 `-ucli -do`）。
- `udr=...`：把 `-ucli -do <脚本>` 追加到 simv 运行命令后面（`udr` 是 config 里定义的“额外运行选项”）。

---

## 3. 涉及的文件

| 文件 | 作用 | 是否新增 |
|---|---|---|
| `scripts/save_snap.tcl` | 跑到检查点 + `save` 快照 | 新增 |
| `scripts/restore_snap.tcl` | `restore` 快照 + `run` 到底 | 新增 |
| `Makefile.acs_common_cell` | 加 `save` / `restore` 两个目标 | 修改 |

### 3.1 `scripts/save_snap.tcl`（完整内容）

```tcl
# ============================================================================
#  save_snap.tcl : VCS Save/Restore - run to a checkpoint then SAVE a snapshot
# ============================================================================

set SNAP_TIME 1000ns

puts "\[save_snap\] running to checkpoint: $SNAP_TIME"
run $SNAP_TIME

puts "\[save_snap\] saving snapshot to: common.snap"
save common.snap
puts "\[save_snap\] done"
```

### 3.2 `scripts/restore_snap.tcl`（完整内容）

```tcl
# ============================================================================
#  restore_snap.tcl : VCS Save/Restore - RESTORE a snapshot then run to the end
# ============================================================================

puts "\[restore_snap\] restoring snapshot: common.snap"
restore common.snap
puts "\[restore_snap\] restored, running to completion"
run
```

---

## 4. 使用方法

### 4.1 两步命令

```bash
# 第 1 步：跑 comb_test 到 1000ns，保存快照 common.snap
make save tc=comb_test mode=fpga

# 第 2 步：从快照恢复，接着从 1000ns 跑到结束
make restore tc=comb_test seed=1 mode=fpga
```

### 4.2 实测输出（正常情况）

save 阶段：

```text
[save_snap] running to checkpoint: 1000ns
[save_snap] saving snapshot to: common.snap
[save_snap] done
```

restore 阶段：

```text
[restore_snap] restoring snapshot: common.snap
[restore_snap] restored, running to completion
*** TEST PASSED: 1179648 checks, 0 errors ***
```

### 4.3 ASIC 模式

```bash
make save    tc=comb_test mode=asic
make restore tc=comb_test seed=1 mode=asic
```

（ASIC 模式会自动带 `+notimingcheck`，跟普通运行一样。）

---

## 5. 未来修改 / 配置

### 5.1 改检查点时间

编辑 `scripts/save_snap.tcl`：

```tcl
set SNAP_TIME 5000ns   # 原来是 1000ns，改成你想要的检查点时间
```

### 5.2 改快照文件名

`save_snap.tcl` 里的 `save common.snap` 和 `restore_snap.tcl` 里的 `restore common.snap` 要**同时改**，保持一致，例如：

```tcl
# save_snap.tcl
save my_checkpoint.snap

# restore_snap.tcl
restore my_checkpoint.snap
```

### 5.3 快照文件在哪

快照 `common.snap` 生成在 **simv 运行时的当前目录**，即 work 目录：

```text
/project/cse/regression01/<user>/work/common/common_cell/fpga/common.snap   # FPGA
/project/cse/regression01/<user>/work/common/common_cell/asic/common.snap   # ASIC
```

> 因为 `make ncrun` 是在 work 目录（`$(SIM_WORK_DIR)`）里 `cd` 后跑 simv 的，所以快照落在那里，不在源码目录。

### 5.4 如果换了环境/目录

`save` / `restore` 目标完全复用现有的 `ncrun` + `udr` 机制，所以只要 `Makefile.acs_common_cell`、`config_fpga.mk`、`config_asic.mk` 正常，S/R 就正常，**不需要额外改路径**（脚本路径用的是 `$(SCRIPT_DIR)`）。

---

## 6. 注意事项 / 限制

1. **只能续跑同一个 test**：`restore` 恢复的是“保存那一刻”的整个状态，包括正在跑的 UVM test 对象。所以快照是 comb_test 存的，restore 后接着跑的也是 comb_test，`+UVM_TESTNAME` 换别的 test 不生效（会被快照里的 test 覆盖）。要换 test 得用 DTL + S/R。

2. **必须用 UCLI，不能用 `$save/$restore`**：见 2.1。

3. **`WAVE=none`**：save/restore 时不能用 `WAVE=fsdb`（会和 dump_fsdb.tcl 的 `-ucli -do` 冲突）。如果要同时看波形，需要把 dump 和 save/restore 合到同一个 UCLI 脚本里。

4. **检查点要选在“稳定”时刻**：比如 reset 完成、配置完成之后，不要在时钟边沿/信号翻转的中间时刻存，否则恢复后可能处于不稳定状态。

5. **种子**：`restore` 会恢复保存时刻的 RNG 状态，所以恢复后的随机序列是“接着保存那一刻”的，不是重新开始。想要“恢复后换一个随机种子”，需要额外做 reseed（本环境没做）。

6. **对 leaf-cell 小环境的收益**：本环境 test 都很短（comb_test 65us、其他更短），且没有“重初始化”可省，所以 S/R 在这里主要是**机制验证**，实际加速收益趋近于零；真正收益在大 SOC（长 reset/配置 + 大量 test）。

---

## 7. 相关（未实现，供参考）

- **DTL（Dynamic Test Loading）**：已实现基础版（`make dtl_base` / `dtl_test` / `dtl_run`），动态加载不同 test 的 package。
- **DTL + S/R 结合**（换 test 接着跑）：还没实现，需要：
  1. `top.sv` 加 `refresh` task（`uvm_root::get().refresh_test(test_name)`）。
  2. base_test 拆成至少两个 sub-phase（reset_phase + main_phase），save 点在 post_reset_phase。
  3. restore 脚本里加 `call $dtl_load` + `call top.refresh` + `run`。
