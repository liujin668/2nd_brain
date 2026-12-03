---
title: MISTY DV多仓搭建与使用流程
created: 2026-12-03
updated: 2026-12-03
tags:
  - SoC
  - DV
  - Git
  - Gerrit
  - repo
aliases:
  - DV建仓流程
  - MISTY验证多仓
---

# MISTY DV多仓搭建与使用流程

采用 **common + 每个子系统独立一仓**。Gerrit 保存远端仓并管理权限、评审；repo 通过 `dv.xml` 将 DE 和 DV 仓组合到同一工作区。命令适用于已配置好账号、Git 和 repo 的 **Linux tcsh** 环境。

关联记录：[[2026-12-03]]

> [!summary] 操作顺序
> 建组并添加成员 → 创建远端仓 → 配置并发布 dv.xml → repo 初始化及同步 → 在具体子仓开发和送审。
> **远端建仓、编辑 XML 都不会自动生成本地目录，需要执行 repo sync。**

## 1. 环境与基本概念

| 项目 | 本次环境 |
|---|---|
| 个人目录 | `/project/cse/hw/jinliu01/` |
| 已有工作区 | `/project/cse/hw/jinliu01/misty` |
| Shell | tcsh |
| repo wrapper | `/project/cse/hw/tools/bin/repo` |
| repo 内部镜像 | `/project/cse/hw/tools/git-repo.git` |
| Gerrit SSH | `szc-gerritas01.armchina.com:29418` |
| Manifest 仓及分支 | `MISTY/manifest`，本项目指南使用 `master` |
| 设计与验证清单 | `default.xml` 与 `dv.xml` |

- `MISTY`、`MISTY/de/common`、`MISTY/dv/common` 是独立项目，各自管理代码、提交和分支。
- 仓名中的斜杠不会自动建立 Git 子模块或权限父子关系；无需先建一个 `MISTY/dv` 仓。
- `--parent` 是权限继承来源；`--owner` 是管理该仓的用户组。
- `All-Projects` 是全站公共权限配置根项目，不是存放所有源码的文件夹。
- 各仓都叫 master，不代表它们是同一个分支。

## 2. 建仓权限与用户组

### 2.1 确认权限

在已经登录 Gerrit 的浏览器中打开：

[查询当前账号的 Create Project 权限](http://szc-gerritas01.armchina.com:8080/accounts/self/capabilities?q=createProject)

正常返回 JSON 时，`"createProject": true` 表示有建仓权限，`{}` 表示没有。登录页或 HTTP 错误不代表查询成功。

没有权限时找 Leo 或 Gerrit 平台管理员代建或授权。`Create Project` 不等于全站管理员；已有仓的 Owner 也不一定能创建新仓。

### 2.2 为各仓准备组

| 仓库 | 管理组 | 开发组 |
|---|---|---|
| common | `MISTY-dv-common-admins` | `MISTY-dv-common-devs` |
| cpu | `MISTY-dv-cpu-admins` | `MISTY-dv-cpu-devs` |
| 其他子系统 | `MISTY-dv-子系统名-admins` | `MISTY-dv-子系统名-devs` |

1. 在 **BROWSE → Groups** 搜索对应组；没有则点击 **CREATE NEW**。
2. **Members** 添加个人，确认管理组包含实际负责人。
3. **Included Groups** 可以包含已有团队组。有效成员随被包含组成员变化而变化，不是一次性复制名单。
4. 在组信息页查看 **Group UUID**。`--owner` 支持 UUID，也支持已有且名称唯一的组名。
5. 名字带 admins/devs 不会自动赋权，需要在仓库 **Access** 中关联对应权限。

组页面的 Owners 管理“谁能维护用户组”；仓库 Owner 管理“谁能维护仓库”，两者要区分。

### 2.3 权限配置

在仓库 **Access → Rights Inherit From** 查看父项目。下面示例沿用本次方案中的 `All-Projects`；其他项目按实际确认的父项目填写。

| 对象 | 需要的权限 |
|---|---|
| 管理组 | 仓库 Owner |
| 开发组 | Read、上传代码评审的 Push |
| 审核人及合入人 | 按团队规范设置 Code-Review、Submit、CI/Verified |
| manifest 提交人 | manifest 仓的 Read、上传评审权限 |

向 master 上传评审的 Push 可配置在 `refs/for/refs/heads/master`。继承规则仍按其范围生效，指定 Owner 不会自动取消其他继承权限。建 DV 仓无需修改全站 All-Projects。

## 3. 创建远端仓

### 3.1 创建 common

在 SoC 服务器 tcsh 终端执行，当前位置不影响远端建仓：

```tcsh
set GERRIT_USER = "jinliu01"
set ACL_PARENT = "All-Projects"

ssh -p 29418 "${GERRIT_USER}@szc-gerritas01.armchina.com" \
  gerrit create-project \
  --parent "$ACL_PARENT" \
  --owner MISTY-dv-common-admins \
  --branch master \
  --empty-commit \
  MISTY/dv/common
```

管理组应提前存在。初始空提交适合从零开始或导入源文件快照；如果要保留旧仓历史，应先制定历史迁移方案。

确认远端 master：

```tcsh
git ls-remote \
  "ssh://${GERRIT_USER}@szc-gerritas01.armchina.com:29418/MISTY/dv/common" \
  refs/heads/master
```

返回“提交哈希 + refs/heads/master”表示可读取该分支。再到网页 Access 核对父项目、Owner 和开发权限。

### 3.2 批量创建其他仓

保存为独立脚本 `~/create_dv_repos.csh`。先删除名单中已经创建过的仓；下面不包含已建好的 common。

```tcsh
#!/bin/tcsh

foreach p (chip_top mscp cpu npu pcie ls eth ufs usb ddr smmu mainbus crg)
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
tcsh ~/create_dv_repos.csh
```

`${p}` 自动替换仓名和管理组名。脚本不会自动创建用户组；失败后检查错误，从剩余仓继续。

**不要放入 .tcshrc，也不要通过 source 执行这个建仓脚本**，避免每次启动终端重复建仓，或脚本 exit 退出当前交互终端。

## 4. 配置 dv.xml

文件位于 `MISTY/manifest` 仓根目录，本地对应 `.repo/manifests/dv.xml`。其中 name 是 Gerrit 仓名，path 是本地目录。

```xml
<?xml version="1.0" encoding="UTF-8"?>
<manifest>
  <include name="default.xml"/>

  <project name="MISTY/dv/common" path="dv/common"
           revision="refs/heads/master" dest-branch="master"/>
  <project name="MISTY/dv/chip_top" path="dv/chip_top"
           revision="refs/heads/master" dest-branch="master"/>
  <project name="MISTY/dv/mscp" path="dv/mscp_subsys"
           revision="refs/heads/master" dest-branch="master"/>
  <project name="MISTY/dv/cpu" path="dv/cpu_subsys"
           revision="refs/heads/master" dest-branch="master"/>
  <project name="MISTY/dv/npu" path="dv/npu_subsys"
           revision="refs/heads/master" dest-branch="master"/>
  <project name="MISTY/dv/pcie" path="dv/pcie_subsys"
           revision="refs/heads/master" dest-branch="master"/>
  <project name="MISTY/dv/ls" path="dv/ls_subsys"
           revision="refs/heads/master" dest-branch="master"/>
  <project name="MISTY/dv/eth" path="dv/eth_subsys"
           revision="refs/heads/master" dest-branch="master"/>
  <project name="MISTY/dv/ufs" path="dv/ufs_subsys"
           revision="refs/heads/master" dest-branch="master"/>
  <project name="MISTY/dv/usb" path="dv/usb_subsys"
           revision="refs/heads/master" dest-branch="master"/>
  <project name="MISTY/dv/ddr" path="dv/ddr_subsys"
           revision="refs/heads/master" dest-branch="master"/>
  <project name="MISTY/dv/smmu" path="dv/smmu"
           revision="refs/heads/master" dest-branch="master"/>
  <project name="MISTY/dv/mainbus" path="dv/mainbus"
           revision="refs/heads/master" dest-branch="master"/>
  <project name="MISTY/dv/crg" path="dv/crg"
           revision="refs/heads/master" dest-branch="master"/>
</manifest>
```

- include 引入设计项目和其 remote/default，无需重复抄写这些配置。
- 复用配置是因为有 include，不是因为两个文件放在同一目录。
- revision 选择代码版本；dest-branch 指 repo 上传评审的目标分支。
- 保留已工作的 `fetch=".."`，不要根据本地目录重新猜 fetch 地址。
- 只有 common 建好时，用 `<!-- ... -->` 包住其他尚未创建的项目。common 和最后的 `</manifest>` 留在注释外，注释不能嵌套。
- 其他仓建立后取消对应注释并保存；同步即可生成目录。

### 固定 RTL 版本

把 include 那一行替换成团队确认的 release，例如：

```xml
<include name="release/MISTY_de_multirepo-20261202.xml"/>
```

该文件必须在同一 manifest 仓的目标分支内，并提供所需 remote/default。**不要同时 include default.xml 和完整的 RTL release 清单**，避免重复项目。

这形成“RTL 固定 SHA、DV 跟随 master”的组合。设计项目的 upstream/dest-branch 不会让固定 SHA 自动变成最新 master。

## 5. 发布清单给团队

> [!important]
> 本地写好 dv.xml 只能供当前工作区试用。其他人新建工作区前，必须将它提交并合入远端 MISTY/manifest 的 master。
> push 到 refs/for/master 只是进入评审，审核后 Submit 才更新 master。

建议独立 clone manifest 提交。下方目录应尚未存在；若已存在，换一个新名字。

```tcsh
cd /project/cse/hw/jinliu01

git clone -b master \
  ssh://jinliu01@szc-gerritas01.armchina.com:29418/MISTY/manifest \
  misty_manifest_publish

cd misty_manifest_publish
git checkout -b add-dv-manifest
cp -i ../misty/.repo/manifests/dv.xml dv.xml
```

新 clone 的仓安装 Gerrit commit-msg hook 后再提交：

```tcsh
scp -p -P 29418 \
  jinliu01@szc-gerritas01.armchina.com:hooks/commit-msg \
  .git/hooks/commit-msg

chmod u+x .git/hooks/commit-msg

git add dv.xml
git diff --cached
git commit -m "Add subsystem DV manifest"
git log -1 --format=%B
git push origin HEAD:refs/for/master
```

确认提交包含 Change-Id，再按返回链接完成评审和 Submit。新版 scp 如报 SFTP/subsystem 错误，可能需要 `scp -O`，以内部提供的命令为准。

## 6. 拉仓和增量同步

### 6.1 已有工作区

确认 dv.xml 保存；本地未提交时先备份到工作区外，再选择清单：

```tcsh
cd /project/cse/hw/jinliu01/misty

cp -i .repo/manifests/dv.xml ../dv.xml.backup
repo init -m dv.xml
repo list -a

repo sync dv/common
ls -la dv/common
git -C dv/common log -1 --oneline
```

其他仓建立并取消注释后，只同步新增 DV 仓：

```tcsh
repo list -a

repo sync -j4 \
  dv/chip_top dv/mscp_subsys dv/cpu_subsys dv/npu_subsys \
  dv/pcie_subsys dv/ls_subsys dv/eth_subsys dv/ufs_subsys \
  dv/usb_subsys dv/ddr_subsys dv/smmu dv/mainbus dv/crg

ls dv
```

参数是 XML 中的 path。尚未建好的仓继续注释，并从命令中移除。更新后的 dv.xml 仍需提交合入以便团队复用。

### 6.2 新工作区

前提：远端 manifest 的 master 已包含 dv.xml；账号能读取它引用的所有仓库。

```tcsh
mkdir /project/cse/hw/jinliu01/misty_dv
cd /project/cse/hw/jinliu01/misty_dv

set GERRIT_USER = "jinliu01"

repo init \
  -u "ssh://${GERRIT_USER}@szc-gerritas01.armchina.com:29418/MISTY/manifest" \
  -b master \
  -m dv.xml

repo list -a
repo sync -j8
repo status
ls de
ls dv
```

使用新空目录，其他同事替换自己的路径和用户名。HTTP 方式只需将初始化命令替换为：

```tcsh
repo init \
  -u http://szc-gerritas01.armchina.com:8080/MISTY/manifest \
  -b master \
  -m dv.xml
```

沿用公司 repo wrapper 与内部镜像，SSH 和 HTTP 选一种即可。

### 6.3 命令范围

| 命令 | 含义 |
|---|---|
| `repo init -b master -m dv.xml` | 选择 manifest 仓分支和清单；不是统一选择各代码仓的版本 |
| `repo list` | 默认只显示已经检出的项目 |
| `repo list -a` | 包括清单中未下载的项目，仍受 group 过滤设置影响 |
| `repo sync dv/common` | 同步 common 代码；仍可能更新 manifest 元数据 |
| `repo sync -j8` | 同步整个有效清单，包括 DE 和 DV |
| `repo status` | 查看各项目本地状态 |

## 7. 日常开发与回归基线

### 在目标子仓开发

```tcsh
cd /project/cse/hw/jinliu01/misty
repo start add-common-env dv/common
cd dv/common

git status
git remote -v
git diff
```

确认 remote 指向 MISTY/dv/common。准备 README、源文件和 .gitignore，排除波形、编译输出及回归日志。导入已有文件时不复制旧 .git/.repo；普通复制不保留旧 Git 历史。

提交前确认该仓有可执行的 commit-msg hook。repo 子仓可用 `git rev-parse --git-path hooks/commit-msg` 查找其路径。

```tcsh
git add 实际修改的文件路径
git diff --cached
git commit -m "Add common verification environment"
git push origin HEAD:refs/for/master
```

修改同一个尚未合入的评审时，修改并暂存文件后：

```tcsh
git commit --amend --no-edit
git push origin HEAD:refs/for/master
```

编辑只影响本地工作区；commit 更新当前本地分支；上传评审创建 Change；Submit 更新对应仓的远端 master。修改 common 不会自动改变 DE 的代码或提交历史，但使用 common 的验证环境在更新后可能发生行为变化。

### repo forall 的范围

> [!warning]
> 即使当前目录是 dv/common，未指定项目的 `repo forall -c '...'` 仍遍历整个清单，包括 DE。
> 对所有仓 checkout master 会改变本地分支状态，也可能切换本地文件版本；没有 push 不会更新远端 DE 分支。

只查看当前仓分支：

```tcsh
git branch --show-current
```

限定 common 执行：

```tcsh
repo forall dv/common -c 'git branch --show-current'
```

### 固定整套回归版本

工作区干净、需要共享的提交已合入且别人可读取时：

```tcsh
cd /project/cse/hw/jinliu01/misty
repo status
repo manifest -r -o ../MISTY_dv_verified_baseline.xml
```

审核后可将此文件保存到 manifest 的 release 目录。它记录各仓当前 SHA，不包含未提交修改、仿真输出或工具环境；回归记录还需保存仿真器版本、命令、配置和 seed。

## 8. 常见问题

| 现象 | 处理 |
|---|---|
| 网页找不到 Create | 检查 Create Project；Groups 的 CREATE NEW 建组，Repositories 的入口建仓 |
| 建仓后本地仍只有 de | 在有效清单加入 DV 项目后执行 sync，不需要手工 mkdir 子仓 |
| init 成功但 list 没有新仓 | 改用 repo list -a，普通 list 默认不列尚未检出的项目 |
| list -a 仍无 common | 检查 .repo/manifest.xml 引用、文件是否保存、注释范围，再检查 group 过滤 |
| 新工作区找不到 dv.xml | 未合入远端 manifest 目标分支，或 init 分支选错 |
| 项目不存在或无权限 | 核对仓名、创建结果、账号和 Read 权限 |
| 找不到 master | 确认远端 master 有初始提交 |
| missing Change-Id | 安装 hook，对原提交 amend，再上传 |
| push 成功但别人拉不到 | 检查是否仍待审，尚未 Submit |
| 组名把 usb 写成 ufb | General 页修改 Group Name → RENAME GROUP；UUID 不变，成员和按 UUID 引用的权限保留 |
| 组改名但仓名没变 | 用户组与仓库独立，改组名不会重命名仓 |
| common 没有源文件 | 初始空提交的新仓正常，用 ls -la 查看隐藏的 .git |

### Bad configuration option: setenv

运行 repo 的计算服务器上的 SSH 客户端不支持 SetEnv，常见原因是版本旧；不是 XML 错误，也不是 tcsh 的 setenv 命令。

```tcsh
which ssh
ssh -V
```

OpenSSH 7.8 引入客户端 SetEnv。repo 建立复用连接时传入 GIT_PROTOCOL，这个步骤失败后普通 Git 下载仍可能继续成功。让工具管理员提供兼容的 SSH 客户端；升级 Git 不等于升级 SSH。

进度 100% 不单独证明整个命令成功。tcsh 中，在 sync 结束后且尚未执行其他命令时，用 `echo $status` 查看返回码；0 表示成功。

黄色提示 `repo is not tracking a remote branch` 说的是 repo 工具自身的更新跟踪，不是 DV master。是否切到提示中的 stable，应按内部镜像管理规则处理。

## 9. 官方参考

- [Gerrit 建仓命令](https://gerrit-review.googlesource.com/Documentation/cmd-create-project.html)
- [Owner、用户组及权限继承](https://gerrit-review.googlesource.com/Documentation/intro-project-owner.html)
- [Gerrit 权限配置](https://gerrit-review.googlesource.com/Documentation/access-control.html)
- [commit-msg hook](https://gerrit-review.googlesource.com/Documentation/cmd-hook-commit-msg.html)
- [repo manifest 格式](https://gerrit.googlesource.com/git-repo/+/HEAD/docs/manifest-format.md)
- [repo list 与 -a](https://gerrit.googlesource.com/git-repo/+/HEAD/man/repo-list.1)
- [repo SSH 实现](https://gerrit.googlesource.com/git-repo/+/HEAD/ssh.py)
- [OpenSSH 7.8 SetEnv 支持](https://www.openssh.org/txt/release-7.8)

