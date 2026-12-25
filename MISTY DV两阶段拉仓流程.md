---
title: MISTY DV两阶段拉仓流程
created: 2026-12-04
updated: 2026-12-26
tags: [MISTY, SoC, DV, Git, Gerrit, repo]
aliases:
  - MISTY DV多仓搭建与使用流程
  - DV建仓流程
  - MISTY验证多仓
---

# MISTY DV两阶段拉仓流程

先按设计流程拉取 DE，再用 DV 自己维护的清单追加 14 个 DV 代码仓。整个工作区只初始化一次。

本文命令适用于 SoC Linux 的 tcsh，示例账号和个人路径按实际替换。关联记录：[[2026-12-03]]。

> [!tip] 从哪里开始
> - **新成员**从 [[#3. 每位成员：先执行设计流程|第 3 节]] 开始。已有纯 DE 工作区直接看 [[#4. 每位成员：再执行 DV 追加流程|第 4 节]]。
> - **已拉好仓**看 [[#5. 后续更新|更新]]、[[#6. 子仓开发与送审|开发送审]] 或 [[#7. 保存回归基线|回归基线]]。遇到问题看 [[#8. 常见问题|排错]]。
> - **DV 管理员**首次部署看 [[#2. DV admin 一次性准备|第 2 节]]。已创建的仓跳过建仓步骤，新增仓看 [[#管理员增加 DV 仓]]。

## 1. 采用的结构

主清单继续使用设计的 MISTY/manifest；DV 通过 repo 自动加载的 local_manifests 追加。第二阶段不执行另一次 repo init，不复制或修改设计清单。

```text
/project/cse/hw/jinliu01/misty_two_stage/
├── .repo/
│   ├── manifests/            # 设计主清单仓 MISTY/manifest
│   ├── manifest.xml          # repo 管理的设计入口
│   ├── dv-manifest/          # 普通 clone：MISTY/dv/manifest
│   │   ├── dv.xml            # 只有 DV 项目
│   │   └── sync_dv.py        # 安装追加清单、只同步 DV
│   └── local_manifests/
│       └── misty-dv.xml      # 脚本从 dv.xml 安装
├── de/
└── dv/
```

`misty_two_stage` 是示例工作区名。设计版本由第一阶段选择的 `default.xml` 或 release 清单决定。DV 管理员只维护 `MISTY/dv/manifest` 中的 `dv.xml` 和 `sync_dv.py`，无需修改设计清单。

| 要做的事            | 操作的仓                   | 发布方式                                  |
| --------------- | ---------------------- | ------------------------------------- |
| 选设计版本           | `MISTY/manifest`       | 按设计指南选清单，DV 成员只读                      |
| 增加 DV 项目、更新同步脚本 | `MISTY/dv/manifest`    | 有直推权限的 DV 管理员发布到 `refs/heads/master`  |
| 提交验证代码          | `MISTY/dv/common` 等代码仓 | 开发者推到 `refs/for/master` 送审，Submit 后合入 |

## 2. DV admin 一次性准备

### 2.1 创建仓及 master

先在已登录的 Gerrit 中[检查 Create Project 权限](http://szc-gerritas01.armchina.com:8080/accounts/self/capabilities?q=createProject)。返回 `"createProject": true` 表示具备建仓权限。已有仓的 Owner 不一定能建新仓，缺少权限时联系平台管理员代建或授权。

1. 在 **Browse → Groups** 查找或创建管理组，如 `MISTY-dv-manifest-admins`、`MISTY-dv-common-admins`，以及开发组，如 `MISTY-dv-common-devs`。在 **Members** 加入负责人和成员，或在 **Included Groups** 引入团队组。
2. 确认负责人已加入管理组。组的 Owners 管理成员和组设置，仓库的 Owner 管理项目权限。组名本身不赋权，建仓后按第 2.2 节配置。
3. 确认父项目和管理组。`--parent` 指定权限继承来源，`--owner` 指定管理组。仓名里的斜杠不产生继承关系，无需先创建 `MISTY/dv` 仓。

需要清单仓 `MISTY/dv/manifest`，以及 common、chip_top、mscp、cpu、npu、pcie、ls、eth、ufs、usb、ddr、smmu、mainbus、crg 这 14 个代码仓。

仅在清单仓尚未创建时执行以下命令。

```tcsh
ssh -p 29418 jinliu01@szc-gerritas01.armchina.com gerrit create-project --parent All-Projects --owner MISTY-dv-manifest-admins --branch master --empty-commit MISTY/dv/manifest
```

以下命令创建 common 代码仓。其他仓(chip_top、mscp、cpu、npu、pcie、ls、eth、ufs、usb、ddr、smmu、mainbus、crg)替换组名和仓名。

```tcsh
ssh -p 29418 jinliu01@szc-gerritas01.armchina.com gerrit create-project --parent All-Projects --owner MISTY-dv-common-admins --branch master --empty-commit MISTY/dv/common
```

已经存在的仓不要重复创建。检查仓和分支：

```tcsh
git ls-remote ssh://jinliu01@szc-gerritas01.armchina.com:29418/MISTY/dv/manifest refs/heads/master
```

检查代码仓时，将地址末尾的 `manifest` 换成对应仓名。正常输出一串 SHA 和 `refs/heads/master`。报错或无输出先处理，不继续后续步骤。

`--empty-commit` 适合从零开始。需要保留旧仓历史时，先确认迁移方案。批量创建其余子系统仓见 [[#附录：批量创建子系统仓]]。

### 2.2 分别配置清单仓和代码仓权限

在 MISTY/dv/manifest → Access 检查或添加：

| Reference | 权限 | 授权组 |
| --- | --- | --- |
| refs/* | Owner | MISTY-dv-manifest-admins |
| refs/* | Read | 管理组、需要拉仓的 DV 成员所在组 |
| refs/heads/master | Push → ALLOW | MISTY-dv-manifest-admins；Force 不勾选 |

已有有效继承权限不重复添加。不修改 All-Projects 或任何 DE 仓的权限。

在 Add group 输入组名后，要点击下拉候选中的实际组，看到 ALLOW + 组名链接的规则后再 SAVE。仅输入组名文字不会添加规则。

**DV 代码仓**单独配置。以下以 `MISTY/dv/common` 为例，其他仓按实际组名替换。

| 角色                       | Gerrit 权限                                   |
| ------------------------ | ------------------------------------------- |
| `MISTY-dv-common-admins` | 仓库 Owner                                    |
| 需要拉仓的 DV 团队              | Read，覆盖清单列出的所有 DV 代码仓                       |
| `MISTY-dv-common-devs`   | 在 `refs/for/refs/heads/master` 授予上传评审的 Push |
| 审核人和合入人                  | 按团队规则配置 Code-Review、Submit 和 CI/Verified    |

保留现有 DE 读取权限。代码仓送审使用 `refs/for/master`，不要照搬清单仓的直推权限。

### 2.3 下载空维护副本并创建repo中仓的清单

在 SoC 服务器的 tcsh 中执行以下命令。

```tcsh
mkdir -p /project/cse/hw/jinliu01/misty_dv_admin
cd /project/cse/hw/jinliu01/misty_dv_admin
git clone --branch master ssh://jinliu01@szc-gerritas01.armchina.com:29418/MISTY/dv/manifest dv-manifest
cd dv-manifest
```

已有独立维护副本可跳过上面的 clone，先用 `git remote -v` 确认地址。进入已发布的仓后检查 `ls -l dv.xml sync_dv.py`。两份文件均以 DV 清单仓中的版本为准。

首次部署时，将下方 XML 和团队的 `sync_dv.py` 放在维护副本根目录。下方只收录 XML，脚本需要从已有 DV 清单仓或工作区的 `.repo/dv-manifest/` 取得。不要只把文件放进个人的 `.repo/manifests/`。

清单内容：

```xml
<?xml version="1.0" encoding="UTF-8"?>
<manifest>
  <!-- Append DV projects; reuse the DE manifest origin remote. -->
  <project name="MISTY/dv/common" path="dv/common"
           remote="origin" revision="refs/heads/master"
           dest-branch="master" groups="misty-dv"/>
  <project name="MISTY/dv/chip_top" path="dv/chip_top"
           remote="origin" revision="refs/heads/master"
           dest-branch="master" groups="misty-dv"/>
  <project name="MISTY/dv/mscp" path="dv/mscp_subsys"
           remote="origin" revision="refs/heads/master"
           dest-branch="master" groups="misty-dv"/>
  <project name="MISTY/dv/cpu" path="dv/cpu_subsys"
           remote="origin" revision="refs/heads/master"
           dest-branch="master" groups="misty-dv"/>
  <project name="MISTY/dv/npu" path="dv/npu_subsys"
           remote="origin" revision="refs/heads/master"
           dest-branch="master" groups="misty-dv"/>
  <project name="MISTY/dv/pcie" path="dv/pcie_subsys"
           remote="origin" revision="refs/heads/master"
           dest-branch="master" groups="misty-dv"/>
  <project name="MISTY/dv/ls" path="dv/ls_subsys"
           remote="origin" revision="refs/heads/master"
           dest-branch="master" groups="misty-dv"/>
  <project name="MISTY/dv/eth" path="dv/eth_subsys"
           remote="origin" revision="refs/heads/master"
           dest-branch="master" groups="misty-dv"/>
  <project name="MISTY/dv/ufs" path="dv/ufs_subsys"
           remote="origin" revision="refs/heads/master"
           dest-branch="master" groups="misty-dv"/>
  <project name="MISTY/dv/usb" path="dv/usb_subsys"
           remote="origin" revision="refs/heads/master"
           dest-branch="master" groups="misty-dv"/>
  <project name="MISTY/dv/ddr" path="dv/ddr_subsys"
           remote="origin" revision="refs/heads/master"
           dest-branch="master" groups="misty-dv"/>
  <project name="MISTY/dv/smmu" path="dv/smmu"
           remote="origin" revision="refs/heads/master"
           dest-branch="master" groups="misty-dv"/>
  <project name="MISTY/dv/mainbus" path="dv/mainbus"
           remote="origin" revision="refs/heads/master"
           dest-branch="master" groups="misty-dv"/>
  <project name="MISTY/dv/crg" path="dv/crg"
           remote="origin" revision="refs/heads/master"
           dest-branch="master" groups="misty-dv"/>
</manifest>
```

这份清单复用设计清单定义的 `origin`，为 DV 项目单独指定 `master`。使用 release 时也要确认它定义了同名 remote，且可解析到 DV 仓。DV 清单无需重复定义 remote/default，也不引入设计的 default.xml。

尚未建好的 DV 项目先整条注释掉；至少保留一个已创建且有 master 的 DV 仓。

### 2.4 将完成的repo清单检查并直接发布

在 DV manifest 维护副本执行：

```tcsh
python3 -m py_compile sync_dv.py
python3 -c 'import xml.etree.ElementTree as ET; ET.parse("dv.xml"); print("XML syntax OK")'
git remote -v
```

remote 必须指向 MISTY/dv/manifest。检查出错先处理。

```tcsh
git add dv.xml sync_dv.py
git diff --cached --check
git diff --cached
git commit -m "Add DV local manifest and targeted sync helper"
git push origin HEAD:refs/heads/master
```

仅提交这两个文件，不提交 Python 生成的 `__pycache__`。此处直推仅适用于已获授权的 DV 清单仓管理员。

## 3. 每位成员：先执行设计流程

示例环境的 repo 入口为 `/project/cse/hw/tools/bin/repo`，内部镜像为 `/project/cse/hw/tools/git-repo.git`，以服务器配置为准。

使用新的空目录。已有纯 DE 工作区可跳到第 4 节。若主清单或其他 local manifest 已声明 DV 路径，先看 [[#8. 常见问题]]，避免重复追加。

```tcsh
set DV_GERRIT_USER = jinliu01
mkdir /project/cse/hw/jinliu01/misty_two_stage
cd /project/cse/hw/jinliu01/misty_two_stage
repo init -u ssh://${DV_GERRIT_USER}@szc-gerritas01.armchina.com:29418/MISTY/manifest -b master -m default.xml
repo sync -j4
repo status
```

如果设计指南要求某个 release，第一阶段使用其发布清单即可。例如下面是替代上面 master 初始化、同步的命令，不是要求两套都执行：

```tcsh
repo init -u ssh://${DV_GERRIT_USER}@szc-gerritas01.armchina.com:29418/MISTY/manifest -b master -m release/MISTY_de_multirepo-20261202.xml
repo sync -j4
```

第二阶段保留第一阶段选定的设计清单及 DE 代码版本。若 release 锁定了 RTL 的 SHA，DV 仍按自己的清单跟随 master。

## 4. 每位成员：再执行 DV 追加流程

在工作区根目录执行。可先用 `repo list -a` 确认没有同名 DV 路径。若已有 `.repo/dv-manifest`，直接按第 5 节更新。若已有同名路径但没有该配置副本，先看第 8 节。

```tcsh
set DV_GERRIT_USER = jinliu01
git clone --branch master ssh://${DV_GERRIT_USER}@szc-gerritas01.armchina.com:29418/MISTY/dv/manifest .repo/dv-manifest && python3 .repo/dv-manifest/sync_dv.py
```

`&&` 确保 clone 成功后才运行脚本。

按现有流程，脚本会执行以下操作，实际行为以团队发布的脚本版本为准。

1. 确认在工作区根目录运行，配置副本位于 .repo/dv-manifest。
2. 检查清单仅包含 DV 代码项目、路径均在 dv/ 下且不重复；空清单拒绝执行。
3. 安装 .repo/local_manifests/misty-dv.xml。
4. 用 repo list 检查合并后清单，失败则恢复脚本自己的 local manifest 文件。
5. 使用 repo sync --no-manifest-update -j4，并明确传入清单中的 DV 项目路径。

脚本不执行全仓同步、repo init、git push、强制 reset 或全仓分支切换。

检查：

```tcsh
repo list -a -g misty-dv
ls de
ls dv
repo status
git -C .repo/manifests remote -v
git -C .repo/dv-manifest remote -v
```

预期设计主清单仍来自 MISTY/manifest，追加配置来自 MISTY/dv/manifest。按当前清单是 17 个 DE + 14 个 DV，实际以设计清单为准。

DV manifest 配置副本在 .repo/dv-manifest，不会自动生成 dv/manifest。空仓仅有初始提交时，代码目录可能只有隐藏的 .git，这是正常现象。

## 5. 后续更新

### 只更新 DV

回到工作区根目录：

```tcsh
cd /project/cse/hw/jinliu01/misty_two_stage
git -C .repo/dv-manifest pull --ff-only origin master && python3 .repo/dv-manifest/sync_dv.py
```

pull 失败时先处理失败，不继续运行脚本。这个配置副本用于读取团队发布内容；管理员在独立维护副本中编辑和发布。

repo sync 不会自动 git pull 手工克隆的 .repo/dv-manifest，因此上面的 pull 是让新 DV 仓配置到达团队工作区的必要步骤。

只更新一个已经加入清单的 DV 仓：

```tcsh
repo sync --no-manifest-update -j4 dv/common
```

### 管理员增加 DV 仓

1. 在 Gerrit 创建仓和 master 分支，配置团队读取与代码送审权限。
2. 在管理员维护副本的 dv.xml 增加项目条目。
3. 提交并直接 push 到 DV manifest 的 master。
4. 团队执行上面的“只更新 DV”流程。

脚本从 XML 自动提取项目列表，不需要另改同步路径列表。

### DE 更新

按设计流程处理。DV 已加入后，不带项目参数的 repo sync 会同步 DE 和 DV。只需要更新 DV 时使用上述脚本或指定 DV 项目的命令。

## 6. 子仓开发与送审

从工作区根目录开始。以 `dv/common` 为例，`repo start` 只在首次创建该开发分支时执行。

```tcsh
repo start add-common-env dv/common
cd dv/common
git status
git remote -v
git branch --show-current
git rev-parse --git-path hooks/commit-msg
```

确认 remote 指向 `MISTY/dv/common`。检查上一步打印的 hook 文件存在且可执行。若设置了 `core.hooksPath`，以自定义目录为准。缺失时按 [Gerrit 的 commit-msg 安装说明](https://gerrit-review.googlesource.com/Documentation/cmd-hook-commit-msg.html) 安装。导入源文件时排除旧的 `.git/`、`.repo/`、波形、编译产物和回归日志。

修改后先检查暂存内容，下面的 `README.md` 替换为实际改动的文件。

```tcsh
git diff
git add README.md
git diff --cached --check
git diff --cached
git commit -m "Add common verification environment"
git log -1 --format=%B
```

确认提交说明末尾有 `Change-Id`，再上传评审。

```tcsh
git push origin HEAD:refs/for/master
```

修改同一个未合入的 Change 时，先暂存本次修改，确认 HEAD 是目标提交，再执行以下命令。保留原 Change-Id，Gerrit 才能在同一仓和目标分支下更新原评审。

```tcsh
git diff --cached
git commit --amend --no-edit
git push origin HEAD:refs/for/master
```

> [!warning] 限定操作范围
> 即使在 `dv/common` 目录，未指定项目的 `repo forall` 也可能遍历 DE 和 DV。只看当前仓用 `git branch --show-current`。从工作区根目录只查 common 可用 `repo forall dv/common -c 'git branch --show-current'`。避免全仓切分支，尤其是固定 RTL 版本的工作区。

## 7. 保存回归基线

设计 release 只固定它列出的设计项目。要复现某次 DE + DV 联合回归，先确认工作区干净、相关提交已合入且其他成员能读取。从工作区根目录执行，文件名按回归编号修改，避免覆盖之前的基线。

```tcsh
repo status
repo manifest -r -o ../MISTY_dv_verified_baseline.xml
git -C .repo/dv-manifest rev-parse HEAD
```

检查导出的 XML 同时包含预期的 `de/` 和 `dv/` 项目及其 SHA。单独记录最后一条命令输出的 DV 清单仓提交号，连同仿真器版本、命令、配置和 seed 一起保存。未提交的改动和仿真产物不在清单里。

> [!important] 完整基线与追加清单用途不同
> 已含 DE 和 DV 的完整基线应单独归档。不要拿它覆盖只含 DV 的 `dv.xml`，也不要在使用完整基线的工作区再追加同一批 DV 仓。

## 8. 常见问题

| 现象 | 先检查什么 |
|---|---|
| 已建仓，本地却没有目录 | 建仓只影响远端。确认管理员已发布清单，成员按第 5 节更新。用 `repo list -a -g misty-dv` 查清单，普通 `repo list` 可能看不到尚未检出的仓。 |
| 同名项目或路径重复 | 检查 `.repo/manifest.xml` 引用的主清单和 `.repo/local_manifests/`。旧工作区若已有 DV，保留原目录，另建纯 DE 工作区验证。 |
| 找不到清单或脚本 | 主清单来自 `MISTY/manifest`。检查 `git -C .repo/dv-manifest remote -v` 和 `ls -l .repo/dv-manifest/`，确认 DV 清单仓已发布两个文件。 |
| 新增 DV 仓只在管理员电脑可见 | 确认 `dv.xml` 变更已到远端 master。成员先更新 `.repo/dv-manifest` 再运行脚本，单独 `repo sync` 不更新这个 clone。 |
| 项目不存在、无权限或无 master | 核对仓名、本人账号、Read 权限及第 2.1 节的 `git ls-remote` 结果。初始空提交的目录只有隐藏的 `.git` 也正常。 |
| 代码 push 成功，同事拉不到 | `refs/for/master` 只创建或更新评审。确认已 Submit 到对应代码仓的 master。 |
| missing Change-Id | 安装并启用 commit-msg hook，在目标提交上执行 `git commit --amend --no-edit`，检查提交说明后重新送审。 |
| 不识别 `--no-manifest-update` | 在 SoC 服务器查 `repo version` 和 `repo help sync`。不要直接改成全仓同步，以免改变 DE 版本。 |
| `Bad configuration option: setenv` | 在执行 repo 的计算节点用 `which ssh` 和 `ssh -V` 检查 SSH 客户端。旧客户端可能不支持 SetEnv，联系工具管理员切换兼容版本。 |
| 进度已到 100% 但怀疑失败 | tcsh 中紧接着执行 `echo $status`。0 表示上一条命令成功，中间执行其他命令会覆盖结果。 |

## 附录：批量创建子系统仓

仅供管理员首次部署或补建缺失仓时使用。先检查各项目是否存在并创建对应管理组。保存为独立文件 `~/create_dv_repos.csh`，将脚本中的示例账号替换为自己的账号。下面以只缺 `cpu`、`npu` 为例。清单仓与 common 按第 2.1 节单独处理。

```tcsh
#!/bin/tcsh

# 从命令行接收已确认尚未创建的仓名，不传参数时不建仓
if ( $#argv == 0 ) then
    echo "Usage: tcsh ~/create_dv_repos.csh <subsystem> ..."
    exit 1
endif

foreach p ( $argv:q )
    switch ( "$p" )
        case chip_top:
        case mscp:
        case cpu:
        case npu:
        case pcie:
        case ls:
        case eth:
        case ufs:
        case usb:
        case ddr:
        case smmu:
        case mainbus:
        case crg:
            breaksw
        default:
            echo "Unknown subsystem: $p"
            exit 1
    endsw
end

foreach p ( $argv:q )
    echo "Creating MISTY/dv/${p}, owner=MISTY-dv-${p}-admins"

    ssh -p 29418 "jinliu01@szc-gerritas01.armchina.com" \
      gerrit create-project \
      --parent All-Projects \
      --owner "MISTY-dv-${p}-admins" \
      --branch master \
      --empty-commit \
      "MISTY/dv/${p}"

    if ($status != 0) then
        echo "Failed: MISTY/dv/${p}. Check the error before continuing."
        exit 1
    endif
end
```

```tcsh
tcsh ~/create_dv_repos.csh cpu npu
```

`${p}` 自动替换仓名和管理组名。脚本不会自动创建用户组；失败后检查错误，从剩余仓继续。

**不要放入 .tcshrc，也不要通过 source 执行这个建仓脚本**，避免每次启动终端重复建仓，或脚本 exit 退出当前交互终端。

## 参考资料

- [repo 本地追加清单](https://gerrit.googlesource.com/git-repo/+/HEAD/docs/manifest-format.md#Local-Manifests) · [同步选项](https://gerrit.googlesource.com/git-repo/+/HEAD/man/repo-sync.1) · [列出项目](https://gerrit.googlesource.com/git-repo/+/HEAD/man/repo-list.1) · [导出清单](https://gerrit.googlesource.com/git-repo/+/HEAD/man/repo-manifest.1)
- [Gerrit 建仓](https://gerrit-review.googlesource.com/Documentation/cmd-create-project.html) · [权限与继承](https://gerrit-review.googlesource.com/Documentation/access-control.html) · [commit-msg hook](https://gerrit-review.googlesource.com/Documentation/cmd-hook-commit-msg.html)
- [OpenSSH 7.8 的 SetEnv 支持](https://www.openssh.org/txt/release-7.8)
