---
title: MISTY DV两阶段拉仓流程
created: 2026-12-04
updated: 2026-12-04
tags: [MISTY, DV, Git, repo]
---

# MISTY DV两阶段拉仓流程

目标：每位 DV 工程师先执行设计拉仓流程，再追加 DV 仓，在一个工作区得到完整的 de/ 和 dv/。下面是 SOC Linux tcsh 上的操作指南。远端建仓、权限修改、推送和实际拉仓尚需你执行。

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

这里示例使用新的 misty_two_stage，保留你原来已经做过实验的 misty。团队可将各自的新工作区命名为 misty。

MISTY/dv/manifest 在本方案中发布追加配置和脚本；不会作为 repo init 的主清单，不必准备 default.xml。此前方案中的 default.xml、de.xml 即便仍保留在该仓，也不由本脚本加载。

## 2. DV admin 一次性准备

已完成的建仓和权限步骤直接跳过。Git、repo、SSH 账户和版本继续使用现有配置。

### 2.1 创建仓及 master

需要 MISTY/dv/manifest，以及 common、chip_top、mscp、cpu、npu、pcie、ls、eth、ufs、usb、ddr、smmu、mainbus、crg 这 14 个代码仓。

相应管理员组需先存在，你是组成员。例如 MISTY-dv-manifest-admins 和 MISTY-dv-common-admins。

若 manifest 仓尚未创建：

```tcsh
ssh -p 29418 jinliu01@szc-gerritas01.armchina.com gerrit create-project --parent All-Projects --owner MISTY-dv-manifest-admins --branch master --empty-commit MISTY/dv/manifest
```

若代码仓尚未创建，以 common 为例；其他仓替换组名和仓名：

```tcsh
ssh -p 29418 jinliu01@szc-gerritas01.armchina.com gerrit create-project --parent All-Projects --owner MISTY-dv-common-admins --branch master --empty-commit MISTY/dv/common
```

已经存在的仓不要重复创建。检查仓和分支：

```tcsh
git ls-remote ssh://jinliu01@szc-gerritas01.armchina.com:29418/MISTY/dv/manifest refs/heads/master
```

正常输出一串 SHA 和 refs/heads/master。报错或无输出先处理，不继续后续步骤。

### 2.2 配置本仓权限

在 MISTY/dv/manifest → Access 检查或添加：

| Reference | 权限 | 授权组 |
| --- | --- | --- |
| refs/* | Owner | MISTY-dv-manifest-admins |
| refs/* | Read | 管理组、需要拉仓的 DV 成员所在组 |
| refs/heads/master | Push → ALLOW | MISTY-dv-manifest-admins；Force 不勾选 |

已有有效继承权限不重复添加。不修改 All-Projects 或任何 DE 仓的权限。

在 Add group 输入组名后，要点击下拉候选中的实际组，看到 ALLOW + 组名链接的规则后再 SAVE。仅输入组名文字不会添加规则。

所有 DV 工程师还要有各 DV 代码仓的 Read 权限。原有 DE 读取权限照常使用。你是 DV admin，配置上述技术权限后，可直接发布 DV manifest，不需要他人审批。

### 2.3 建立维护副本

在 SOC tcsh 中执行：

```tcsh
mkdir -p /project/cse/hw/jinliu01/misty_dv_admin
cd /project/cse/hw/jinliu01/misty_dv_admin
git clone --branch master ssh://jinliu01@szc-gerritas01.armchina.com:29418/MISTY/dv/manifest dv-manifest
cd dv-manifest
```

如果已有 DV manifest 的独立维护副本，可以复用。

将两个交付文件放入服务器上的 /project/cse/hw/jinliu01/misty_dv_admin/dv-manifest/：

- [dv.xml](output/misty-dv-two-stage/dv.xml)
- [sync_dv.py](output/misty-dv-two-stage/sync_dv.py)

可通过已有文件传输方式复制，也可在 gvim 中新建同名文件并粘贴内容。不要只保存到个人工作区的 .repo/manifests 中。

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

这份清单显式复用设计清单已定义的 origin remote，为 DV 项目单独指定 master。不写 remote/default 定义，不写 fetch="../.."，也不 include 设计 default.xml。

尚未建好的 DV 项目先整条注释掉；至少保留一个已创建且有 master 的 DV 仓。

### 2.4 检查并直接发布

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

只添加这两个文件即可，不提交 Python 生成的 __pycache__。直接推送 master，无需通过 refs/for/master 发起评审。

## 3. 每位成员：先执行设计流程

以下示例账户和个人目录由每人修改。使用新的空目录；已有纯 DE 工作区可跳到第 4 节。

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

第二阶段保留第一阶段选定的设计清单及 DE 代码版本。

## 4. 每位成员：再执行 DV 追加流程

仍在工作区根目录执行：

```tcsh
git clone --branch master ssh://${DV_GERRIT_USER}@szc-gerritas01.armchina.com:29418/MISTY/dv/manifest .repo/dv-manifest
python3 .repo/dv-manifest/sync_dv.py
```

若是在新终端继续操作，需要重新设置 DV_GERRIT_USER。配置目录已经克隆过时，不再次 clone，按第 5 节更新。

脚本会：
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
git -C .repo/dv-manifest pull --ff-only origin master
python3 .repo/dv-manifest/sync_dv.py
```

pull 失败时先处理失败，不继续运行脚本。这个配置副本用于读取团队发布内容；管理员在独立维护副本中编辑和发布。

repo sync 不会自动 git pull 手工克隆的 .repo/dv-manifest，因此上面的 pull 是让新 DV 仓配置到达团队工作区的必要步骤。

只更新一个已经加入清单的 DV 仓：

```tcsh
repo sync --no-manifest-update -j4 dv/common
```

### 管理员增加 DV 仓

1. 在 Gerrit 创建仓、master 分支、团队读取权限。
2. 在管理员维护副本的 dv.xml 增加项目条目。
3. 提交并直接 push 到 DV manifest 的 master。
4. 团队执行“只更新 DV”的两条命令。

脚本从 XML 自动提取项目列表，不需要另改同步路径列表。

### DE 更新

按设计流程处理。DV 已加入后，不带项目参数的 repo sync 会同步 DE 和 DV。只需要更新 DV 时使用上述脚本或指定 DV 项目的命令。

## 6. 旧工作区注意点

此前你测试过主 dv.xml include default.xml 的方案。如果主清单已经列出 DV，再追加同样项目会报重复项目/路径。

建议先用新的 misty_two_stage 验证；保留旧 misty，不删除其 .repo、de/、dv/。已有纯 DE 工作区可直接执行第 4 节。已有其他 DV local manifest 时，先确认是否声明了相同项目。

不要用第二次 repo init -u .../MISTY/dv/manifest 来实现“追加”；它会切换主清单来源。追加由 .repo/local_manifests/misty-dv.xml 实现。

## 7. 验证范围和依据

交付文件不代表已在 SOC 执行。实际 repo 版本、Gerrit 权限、分支存在情况、网络与 EDA 环境仍需在服务器验证。repo launcher 版本不一定等于内部 repo 源码版本；若 --no-manifest-update 不被识别，先检查 repo version 和 repo help sync，不要删掉该参数后全仓重试。

- [repo Local Manifests](https://gerrit.googlesource.com/git-repo/+/v2.74/docs/manifest-format.md#Local-Manifests)
- [repo sync 项目选择和 no-manifest-update](https://gerrit.googlesource.com/git-repo/+/v2.74/man/repo-sync.1)
- [repo list 的 all 和 groups 选项](https://gerrit.googlesource.com/git-repo/+/v2.74/man/repo-list.1)
- [Gerrit Push 权限](https://gerrit-review.googlesource.com/Documentation/access-control.html#category_push)
