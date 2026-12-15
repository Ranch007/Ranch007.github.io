---
title: "写给新手的 Git 实战指南（下篇）｜清理旧分支、撤销误操作与追查 Bug"
slug: "2026-12-15-git-rin-3"
description: "从五条真实分支判断哪些能删，再看如何恢复提交、追踪历史、读懂常见 Git 报错。"
date: "2026-12-15T08:02:00+08:00"
hidden: false
draft: false
categories: ["博客与建站"]
tags: ["Git", "GitHub", "Rin", "开源协作"]
---

> 系列导航 · [上篇](/p/2026-12-15-git-rin/) · [中篇](/p/2026-12-15-git-rin-2/) · **下篇**

我在[自己的 Rin 仓库](https://github.com/Ranch007/Rin)里看到三条名字很像的分支。`fix-favicon`、`fix-favicon-display`、`fix-favicon-storage`，都是为了改博客图标。后两条还在等审核，第一条对应的 PR 几个月前就关了。

光看名字和时间，这条老分支似乎最该删。可把三个 PR 的文件清单摆在一起，就会发现一个容易忽略的区别。

下面的 `origin` 指我的 Fork，`upstream` 指官方仓库。需要查具体命令时，也可以直接跳到[撤销与恢复](#undo)或[日常速查表](#quick)。

## 13｜五条分支摆在面前，哪些可以清理？ {#cleanup}

先看一眼 [GitHub 上的分支列表](https://github.com/Ranch007/Rin/branches)。加上主分支和修复 Windows 测试的分支，一共五条。上篇的终端截图里却还有一条 `backup/before-upstream-update`。多出来的这条是怎么回事？

![个人 Fork 的分支列表](15-branches.png)

*GitHub 上的列表只显示已经推到这个仓库的分支。留在我电脑里的备份，不会出现在这里。*

```bash
git remote -v
git branch
git branch -r
git branch -a
git branch -vv --sort=-committerdate
git worktree list
git ls-remote --heads origin
```

这几条命令里，最容易弄混的是 `git branch -r` 和 `git ls-remote --heads origin`。前者读的是本机上次记下的远端分支，后者直接去 GitHub 查。有人刚在网页上删过分支，两份清单就可能对不上。至于本地到底有哪些分支，看第一条 `git branch` 就够了。

### GitHub 上已经删了，本地还看得见

先预览，再实际清理：

```bash
git remote prune origin --dry-run
git fetch origin --prune
git branch -vv
```

在普通克隆的仓库里，`--prune` 清掉的是已经过期的远端跟踪记录。假如 GitHub 上的分支已经删了，本地那条同名分支还在，`git branch -vv` 里就可能出现 `[gone]`。它只告诉我原来跟踪的目标找不到了。至于这条分支上的代码有没有合并，还得另外查。

### 回头看看那条最老的图标分支

点开 [#576](https://github.com/openRin/Rin/pull/576)，标题下面写着 Closed。再往下看，GitHub 还说明了这次请求关闭时并没有合并。那后来提交的 #594 和 #595，已经把旧方案里的改动都包含进去了吗？

![已关闭但未合并的 PR #576](16-closed-pr.png)

*#576 关闭后，`codex/fix-favicon` 依然留在个人 Fork 里。*

```bash
git fetch --all --prune
git branch --merged upstream/main
git branch --no-merged upstream/main
git log --oneline upstream/main..origin/codex/fix-favicon
git diff --stat upstream/main...origin/codex/fix-favicon
git cherry -v upstream/main origin/codex/fix-favicon
```

前两条 branch 命令检查本地分支；要看远端跟踪分支可以加 `-r`。如果上面的旧远端分支日后消失，可像上篇第 2 节那样取回 `refs/pull/576/head` 做历史比较。

最后一条 `git cherry` 会把修改内容也拿来比。看到 `-`，说明另一边有等价的补丁；看到 `+`，说明没找到。可要是旧方案后来拆成了两次提交，或者换了一种写法，Git 就未必认得出来了。于是我又打开 [#576](https://github.com/openRin/Rin/pull/576/files)、[#594](https://github.com/openRin/Rin/pull/594/files) 和 [#595](https://github.com/openRin/Rin/pull/595/files)，直接对照这三份文件清单。

有一个文件只在旧方案里出现过，`server/src/core/register-routes.ts`。再看 #594 的说明，里面特意写了要保留原来的 `/favicon.ico` 路由。原来，后来两个 PR 在处理图标显示和存储时，连路由的处理方式也变了。

这时我真正要决定的是，旧方案里那部分路由改动，以后还有没有用？光看分支名、提交日期，甚至 PR 是否关闭，都回答不了这个问题。

| 我的远端分支 | 写作时的判断 |
|---|---|
| `main` | 默认分支，保留，另核实部署用途 |
| `codex/fix-favicon` | #576 已关闭，先核对旧方案和本地独有修改 |
| `codex/fix-windows-migration-test` | #593 开放中，保留 |
| `codex/fix-favicon-display` | #594 开放中，保留 |
| `codex/fix-favicon-storage` | #595 开放中，保留 |

原本想清理几条旧分支，查到这里，我反而觉得这五条暂时都可以留下。等路由的处理方式确认了，再回头处理 `codex/fix-favicon` 也不迟。

### 真正完成任务后，怎样分三步清理？

![清理前确认分支无人使用、没有独有工作，再分别判断本地和远端是否保留](diagram-branch-cleanup.png)

那真正做完的分支怎么删？换一条已经完成的 `fix/completed-example` 来说。先离开这条分支，看看有没有别的工作目录还在用它，顺便确认电脑上和个人 Fork 上的两个版本是否一致。最后一行才是删除本地分支的命令，前面的结果没看清楚时，先停在那儿。

```bash
git switch main
git worktree list
git rev-list --left-right --count fix/completed-example...origin/fix/completed-example
git log --oneline upstream/main..fix/completed-example
git branch -d fix/completed-example
```

1. **删本地分支。** `git branch -d` 有一道合并检查，但它看的通常是这条分支自己的跟踪目标。只有没设置跟踪目标时，它才看 HEAD。假如跟踪的是个人 Fork 上的同名分支，推送成功后 Git 就可能允许删除。这也是前面要单独和官方 main 比较的原因。
2. **决定是否删除个人 Fork 上的分支。** 还有 PR 在审核，或其他人还在用，就保留。确认可以删了，先用 `git push --dry-run origin --delete fix/completed-example` 看目标地址，再用 `git push origin --delete fix/completed-example` 删除。
3. **再看一遍列表。** 执行 `git fetch origin --prune`，再用 `git branch -avv` 查看结果。有的仓库会在合并后自动删除源分支，这时第二步可以跳过，前面也只需把本地分支和合并目标做比较。

Squash 合并后原提交可能不在官方祖先链里，`-d` 有时会拒绝。先核对 PR 的 Merged 状态、合并结果和后续独有提交。必要时用 `git tag archive/completed-example fix/completed-example` 留下本地引用，核实 `git show -s archive/completed-example` 后，才考虑 `git branch -D fix/completed-example`。大写 D 跳过合并检查，不提供额外备份。

很多分支要处理时，我会批量列候选，不会把 `gone` 的输出直接接删除命令：

```bash
git branch --merged upstream/main --format="%(refname:short) %(committerdate:short) %(subject)"
```

从候选清单里排除主分支、长期保留的个人定制分支，以及仍在审核或使用中的分支。假如最后只剩两条确定能删的，写在同一条命令后面就行，`git branch -d fix/done-a fix/done-b`。

## 14｜说“撤销”的时候，我想保留什么？

有时候我对 AI 说“刚才那步撤一下”，心里想的其实是把选错的文件从提交清单里拿出来，文件里的代码还得留着。可要是把这句话理解成“把刚才写的代码也删掉”，结果就完全不同了。碰到这种情况，先看看修改到了哪一步。

```bash
git status -sb
git diff
git diff --staged
git log --oneline --decorate -5
git branch -vv
```

如果连自己想保留哪个版本都还没想好，先把重要文件另存一份。给当前提交建个备份分支也有用，只是没提交的那几行代码不会跟着进去。

![根据文件的暂存状态和提交是否已共享，选择撤销或恢复方式](diagram-undo-guide.png)

### 文件还没有提交

以 `client/index.html` 为例，下面是三种不同的需求，各选一条。

| 我想做什么 | 命令 | 结果 |
|---|---|---|
| 执行了 add，想重新选择 | `git restore --staged -- client/index.html` | 取消暂存，磁盘上的内容还在 |
| 放弃暂存以后又写的几行 | `git restore -- client/index.html` | 用暂存区内容覆盖工作区文件，未暂存的修改会丢失 |
| 确定丢弃该已跟踪文件的所有未提交改动 | `git restore --source=HEAD --staged --worktree -- client/index.html` | 暂存区和工作区都恢复到 HEAD，两个版本的未提交修改都会丢失 |

上篇里，图标声明已经 `add` 过，注释是后来才补的。现在对这个文件执行 `git restore -- client/index.html`，消失的只有注释，图标声明还在。原因就在于，Git 默认拿暂存区里的版本来恢复工作区。刚创建、从未被 Git 跟踪过的文件，又是另一回事。

### 已经 commit，还没分享给别人

提交说明有错，且已确认暂存区没有其他内容，才用：

```bash
git diff --staged
git commit --amend -m "fix: 上传成功后刷新当前标签页图标"
```

如果遗漏了同一修复的测试，先暂存遗漏文件，再用 `git commit --amend --no-edit`。两种 amend 都会生成替代提交。如果原来的提交已经被别人取走，我通常追加一个新提交。

想把最近一次普通提交拆开，先确认 HEAD 有父提交，工作区没有其他混杂修改。下面三种 reset 会把当前分支移动到指定位置，差别在于是否同时改动暂存区和工作区。

| 选择 | 暂存区 | 工作区 |
|---|---|---|
| `git reset --soft HEAD~1` | 保持原状 | 保持原状 |
| `git reset --mixed HEAD~1` | 重置到父提交 | 保留磁盘修改，便于重新分块暂存 |
| `git reset --hard HEAD~1` | 重置到父提交 | 覆盖已跟踪文件，还可能移除妨碍写入的未跟踪内容 |

表里的三行各有各的用途，千万别顺着执行。`HEAD~1` 指当前提交的第一个父提交，走回去一次，下一次再写 `HEAD~1` 就又往前退了一步。要是只写错了提交说明，上面的 `--amend` 就够了。

### 提交到了错误的 main 分支

如果刚在本地 main 多提交了一次，尚未推送，且工作区干净，我会先保住这次提交：

```bash
git branch rescue/icon-on-main HEAD
git log -2 --oneline main
git show --stat rescue/icon-on-main
```

假设父提交正是 main 应该回到的位置，确认没有共享这次提交，当前仍在 main，才用 `git reset --keep HEAD~1` 让本地 main 回到父提交。若本地修改妨碍更新，命令会拒绝，先保存这些修改。随后可以切到 `rescue/icon-on-main` 继续做。如果个人 main 有别的定制，另从官方 main 建分支，再用 `git cherry-pick rescue/icon-on-main` 只取最后那次修改。

已经推到共享 main 的情况不同。我会先核对错误提交，使用 `git revert 提交号` 生成反向提交，检查代码和测试结果，按项目流程走 PR。这样别人的历史仍然能接上。合并提交有多个父提交，revert 前需要判断保留哪条主线，不能照搬普通提交的命令。

### 误删分支，或者 reset 之后找不到提交

这时候我最想知道的，其实是刚才那个分支指向哪次提交。先回到执行误操作的那台电脑上，查一查 Git 留下的记录。

```bash
git reflog --date=local
git reflog show main --date=local
```

第一条列出 HEAD 最近到过哪些位置，第二条只看 main 这条分支。找到时间和提交说明都对得上的那一行，先用 `git show --stat 提交号` 确认改过哪些文件。确实是我要找的版本，就用 `git branch rescue/recovered 提交号` 给它重新起个名字。

这一步很适合用来找回误删的分支。眼前的文件不用动，刚找回来的提交也有了去处。用 `git log -1 rescue/recovered` 核实后，再决定要不要合回来。

如果远端分支仍在，直接从远端恢复本地分支更简单。若 PR 还找得到，也可尝试上篇第 2 节的取回方式。reflog 属于本地，会过期，且不记录每一次保存文件的动作。未提交、未暂存、没有备份的内容被覆盖后，先看编辑器本地历史、文件备份或云盘版本，Git 不保证能恢复。

还有一点和我的博客有关。即使把 Rin 的代码退回昨天，Cloudflare D1 里的数据和 R2 里的图片也不会跟着回到昨天。遇到线上问题，得先弄清楚变的是代码、配置，还是存进去的数据。

## 15｜沿着历史查一个 Bug，别只看最后改过文件的人

上面找的是自己刚刚删掉的提交。要是连问题从什么时候开始的都不知道，又该从哪里查？拿网站图标来说，我手头最明确的线索只有一个地址，`/favicon.ico`。我想知道它是什么时候加进去的，当时又为什么这样写。

![GitLens 的分支历史与提交详情](17-git-history.png)

*选中图标存储修复的提交后，下方列出它修改的服务和测试文件，可以从这里继续查具体差异。*

```bash
git log --graph --oneline --decorate --all -20
git log --follow -- server/src/services/favicon.ts
git show --stat efc988dc
git show efc988dc -- client/index.html
git blame a1b0c503 -- client/src/app/providers.tsx
```

这里我特意给 `git blame` 指定了 #594 之前的版本 `a1b0c503`。原因很简单，新版本里旧的图标声明已经删掉了。如果只盯着今天的代码看，就找不到那一行。前面的 `git log --follow` 也很有用，哪怕文件中途改过名字，它也会尝试沿着旧名字往前找。

![GitHub 上 favicon.ts 的文件历史](18-file-history.png)

*路径栏限定在 server/src/services/favicon.ts。点击某次提交，就能查看那个版本改了哪些代码。*

`blame` 能告诉我上一次是谁改了这行，但那次改动可能只是排了个版。要找最早引入这个地址的提交，直接搜 `/favicon.ico` 往往更快。

```bash
git log --all --oneline -S'/favicon.ico' -- client server
git log --all --oneline -G'favicon.*original' -- client server
git diff a1b0c503 efc988dc -- client/src/page/settings-helpers.ts
```

`-S` 关心指定字符串出现次数是否改变，`-G` 看补丁里增加或删除的行是否匹配正则。只把某个地址移动到另一处，次数没变时，第二种搜索可能更合适。第三条直接看 #594 的上传处理，可以发现刷新地址发生在上传成功的分支中。

### 已知以前正常、现在异常，怎样缩小范围？

如果有一个能稳定重现问题的命令，同时知道一个正常版本和一个异常版本，可以用二分查找。以 Windows 迁移测试为例，先确认同一台机器上两个端点确实一好一坏。没有证据说明某个旧提交正常，就不能凭日期随便选一个。

在干净的独立工作区中，替换下列两个占位符：

```bash
git bisect start
git bisect bad BAD_COMMIT
git bisect good GOOD_COMMIT
bun test ./scripts/__tests__/feeds-top-migration.test.ts
```

Git 会切到中间某个版本。目标故障复现就标 `git bisect bad`，目标故障消失标 `git bisect good`，然后在下一版重新验证。如果旧版本连这份测试都没有，或依赖装不上，标 `git bisect skip`，别把环境问题误判成同一个 Bug。

找到首个异常提交后用 `git show` 查看前后变化，记下哈希，执行 `git bisect reset` 回到原来的位置。对于图标刷新，还需要固定浏览器、缓存和上传步骤，否则每次观察的条件都不同，二分得到的结论很难信任。

## 16｜终端报错时，先读它在保护什么

终端里有些提示看起来很像报错，其实只是告诉我当前处于什么状态。比如为了查看旧版本而进入 `detached HEAD`，完全可以继续看代码。下面保留了英文提示里最容易认出来的几个词，方便直接搜索。

| 报错或提示 | 先检查 | 怎样处理 |
|---|---|---|
| `not a git repository` | PowerShell 的 `Get-Location`、`Get-ChildItem -Force` | 进入真正的克隆目录。下载的源码 ZIP 没有 Git 历史，随手 init 也接不上原仓库 |
| `remote origin already exists` | `git remote -v` | 地址正确就继续用。确认地址错误才用 `git remote set-url origin 正确地址` |
| `Repository not found` | 浏览器当前账号能否打开仓库，`git remote get-url origin` 是否正确 | 核对 owner、仓库名和授权；能看官方仓库不代表能向它推送 |
| `Permission denied (publickey)` | `ssh -T git@github.com` 返回哪个身份 | 核对 SSH 使用的账号和公钥。需要配置时参考 [GitHub SSH 指南](https://docs.github.com/zh/authentication/connecting-to-github-with-ssh) |
| `couldn't find remote ref` | `git ls-remote --heads origin` | 核对远端名称、分支大小写和分支是否还存在；个人分支可能只在 origin |
| `Your local changes would be overwritten` | `git status`、`git diff`、`git diff --staged` | 先提交或 stash，再切换。提示未跟踪文件会被覆盖时，也要把它们保存好 |
| `has no upstream branch` | `git branch -vv` | 新分支首次发布用 `git push -u origin 分支名`；对应远端已存在则先 fetch，再用 `git branch --set-upstream-to=origin/分支名` |
| `non-fast-forward` | `git fetch origin` 后比较本地和目标分支的双向差异 | 核实别人新增了什么，选择合并或整理自己的提交，别直接强推 |
| `divergent branches` | `git log --graph --oneline --all -20` | 先 fetch 再明确选 merge 或 rebase。真正分叉时 `--ff-only` 会拒绝 |
| `detached HEAD` | `git status -sb` | 查看历史时正常。若在此处做了值得保存的提交，离开前用 `git switch -c rescue/detached` |
| `refusing to merge unrelated histories` | 核对两个仓库地址和 `git merge-base HEAD upstream/main` | 先排查克隆错仓库、独立初始化和浅克隆。常见做法是重新克隆正确仓库再迁移自己的修改 |
| `branch is not fully merged` | 检查跟踪目标、官方合并结果和剩余提交 | 按第 13 节确认是否 squash、是否遗漏提交，再决定保留或删除 |
| `CONFLICT (content)` | `git status`、`git diff --name-only --diff-filter=U` | 查看两边的意图，解决后执行当前操作对应的 continue |
| `LF will be replaced by CRLF` | `git ls-files --eol -- client/index.html`、仓库的 `.gitattributes` | 通常是换行转换提示。先查团队规则，避免让一次功能修复夹带全仓换行变更 |

把报错交给 AI 时，除了最后那行红字，我还会带上刚才执行的命令、当前分支，以及第一条出错的提示。比如同样是“推不上去”，没权限写官方仓库和个人分支落后远端，处理起来就是两回事。贴终端输出前，记得把地址里的令牌和私人路径遮掉。

## 17｜日常 Git 工作流与命令速查 {#quick}

这张表按平时要做的事来查。先找到左边那一行，核对中间一列，再看右边的命令。`分支名`、`文件` 和 `提交号` 都要换成自己的。

| 我现在想做什么 | 先看什么 | 常用命令 |
|---|---|---|
| 第一次接手 Fork | GitHub 上确认克隆的是自己的仓库 | `git clone 个人仓库地址`，进入目录，`git remote add upstream https://github.com/openRin/Rin.git` |
| 很久没打开项目 | `git status -sb`、`git remote -v` | `git fetch --all --prune`，再看 `git branch -vv` |
| 查本地和 Fork 谁领先 | 确认当前比较的是 main | `git rev-list --left-right --count main...origin/main` |
| 查 Fork 和官方谁领先 | 左边官方，右边个人 | `git rev-list --left-right --count upstream/main...origin/main` |
| 更新落后的本地 main | 工作区干净，确认可以快进 | `git switch main`，`git merge --ff-only origin/main` |
| 同步官方到个人 Fork | 本地已和个人对齐，官方可快进，已核对部署影响 | `git merge --ff-only upstream/main`，核对后 `git push origin main` |
| 从官方开新分支 | `git fetch upstream` | `git switch --no-track -c 分支名 upstream/main` |
| 回到已有工作 | `git branch -a` | `git switch 分支名`，远端独有时 `git switch --track origin/分支名` |
| 临时换任务 | 记下当前分支和暂存状态 | `git stash push -u -m "说明"`，回原分支查看列表后 `git stash apply --index 'stash@{0}'` |
| 提交一部分修改 | `git diff` | `git add -p`，`git diff --staged`，`git commit -m "说明"` |
| 首次推送 | `git push --dry-run origin 分支名` | `git push -u origin 分支名` |
| 审查 PR 范围 | `git log --oneline upstream/main..HEAD` | `git diff upstream/main...HEAD` |
| 更新审核中的 PR | 核对源分支及远端，检查新增提交 | 在同一分支继续提交并 `git push` |
| 看其他人的 PR | 确认 PR 编号和上游 | `git fetch upstream refs/pull/594/head:refs/remotes/review/pr-594`，`git show review/pr-594` |
| PR 合并后收尾 | 核对 Merged，更新主分支，检查剩余差异 | `git fetch --all --prune`，`git branch --merged upstream/main` |
| 删除已确认完成的分支 | 切离该分支，确认没有独有工作 | 本地 `git branch -d 分支名`，个人远端 `git push origin --delete 分支名` |
| add 选错文件 | `git diff --staged` | `git restore --staged -- 文件` |
| 找回刚才的提交 | `git reflog`、`git show 提交号` | `git branch rescue/recovered 提交号` |

有几条命令我刻意不放进日常流程：`reset --hard` 会覆盖本地内容，`clean -fd` 会删除未跟踪的文件和目录，`branch -D` 绕过合并检查，`push --force` 可能覆盖远端历史。遇到清理未跟踪文件的建议，可以先用 `git clean -nd` 预览名单。若我还解释不清将失去什么，就先保留现场。

## 写在最后｜下次再让 AI 帮我更新博客

写到这里，我又翻回去看了 [#593](https://github.com/openRin/Rin/pull/593)。它只改了一个测试文件。可这次修复里，对我最有用的一步发生在动手改代码之前。我回到原来的官方版本，把失败的测试又跑了一遍。

这样再有人问我，为什么修网站图标还要改数据库测试，我就能把话说清楚了。原来的代码在 Windows 上也会报错，两个问题碰巧在同一次测试里冒了出来，所以我把它们分开提交了。

以后再打开一个几个月没碰的项目，我还是会让 AI 帮忙。只是以前那句“帮我同步一下”，现在大概会这样说：

> 先帮我看一下，我现在在哪条分支上？电脑里还有什么没提交？我的 Fork 和官方仓库各自多了哪些提交？先把你看到的结果和用到的命令列给我，暂时别改文件，也别推送。

等它把结果列出来，我想先试着自己读一遍。比如上篇那张终端截图里的 `0 7`，现在我知道得先看左右两边写的是谁。我也知道，就算这两个数字完全看懂了，想判断电脑里的代码是不是最新的，还得往上看另一行。

以前 AI 把代码推上去，事情就算办完了。现在碰到一句看不懂的输出，我愿意多停一会儿，问清楚它是怎么得出这个结论的。下次再碰到同样的情况，能有一两步是我自己看明白的，这点时间就花得值。
