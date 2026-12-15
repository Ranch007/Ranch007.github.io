---
title: "写给新手的 Git 实战指南（上篇）｜同步博客仓库，开好第一个修复分支"
slug: "2026-12-15-git-rin"
description: "从 Ranch007/Rin 领先官方的七个提交出发，读懂 Fork、远端、同步、分支和暂存区。"
date: "2026-12-15T08:00:00+08:00"
hidden: false
draft: false
categories: ["博客与建站"]
tags: ["Git", "GitHub", "Rin", "开源协作"]
---

> 系列导航 · **上篇** · [中篇](/p/2026-12-15-git-rin-2/) · [下篇](/p/2026-12-15-git-rin-3/)

## 一条 `git pull`，拉的是谁的代码？

我的博客用的是开源项目 [Rin](https://github.com/openRin/Rin)。前段时间，我给博客换了个图标。后台明明提示上传成功，打开首页，浏览器标签页上却看不到它。有时候能看到，显示的又是上一次上传的那张。

修这个小问题，前前后后牵出了好几个 Pull Request（PR）。整理这些记录时，我发现自己能把图标出了什么问题讲得挺清楚，反倒有一条平时经常让 AI 帮我执行的命令，解释起来有点犹豫。

比如，几个月没动过本地项目了。我让 AI 帮忙更新一下代码，看到它准备执行这一行：

```bash
git pull
```

它要拉的是 Rin 官方的更新，还是我自己 GitHub 仓库里的更新？如果我上次关掉编辑器时还在修图标，这次更新又会落到哪条分支上？

这些事，AI 看一眼仓库就能查出来。我也想知道它是怎么看出来的。于是我翻出[自己的 Fork](https://github.com/Ranch007/Rin) 和当时的五个 PR，顺着代码从本地到 GitHub 的过程，把自己一直没弄明白的地方补了补。

现在看 AI 操作 Git，我最关心三件事。改动还留在电脑上，还是已经推到了 GitHub？接下来这条命令会动到哪条分支？执行完，看哪里能知道结果和预想的一样？

### 从一个网站图标说起

| PR | 我用的源分支 | 提交数 / 文件数 | 2026-12-15 查到的状态 |
|---|---|---:|---|
| [#575 标签页图标不显示](https://github.com/openRin/Rin/pull/575) | `main` | 5 / 5 | 已关闭，未合并 |
| [#576 再次处理图标问题](https://github.com/openRin/Rin/pull/576) | `codex/fix-favicon` | 1 / 8 | 已关闭，未合并 |
| [#593 Windows 迁移测试](https://github.com/openRin/Rin/pull/593) | `codex/fix-windows-migration-test` | 1 / 1 | 开放中 |
| [#594 首屏图标与上传刷新](https://github.com/openRin/Rin/pull/594) | `codex/fix-favicon-display` | 1 / 6 | 开放中 |
| [#595 原图与 RSS 读取](https://github.com/openRin/Rin/pull/595) | `codex/fix-favicon-storage` | 1 / 4 | 开放中 |

这五个 PR 里，最有意思的是中间那条 Windows 测试修复。明明在改网站图标，怎么又去改了数据库迁移测试？这个问题留到中篇。眼下先看第一行和第二行，修的是同一个问题，为什么我换了个分支？

文中的提交和测试结果都能在上面的 PR 里查到。命令按使用场景整理，以 Windows PowerShell 为例，方便碰到类似情况时单独查阅。

## 01｜按下保存以后，代码还要经过哪几步？

假如我在 `client/index.html` 里给网站加了一行图标声明，按下保存。此时在电脑上重新打开文件，能看到刚写的内容。可即使 GitHub 页面刷新十遍，那一行也不会出现。

从按下保存到别人能在 GitHub 上看到这行代码，中间还隔着几步。

![从工作区到 GitHub 依次经过 add、commit、push；fetch 更新远端跟踪记录，merge 合入当前分支](diagram-git-workflow.png)

按下保存只改了工作区。执行 `git add` 时，Git 把当时选中的内容写入暂存区。我还可以继续编辑，下一次普通的 `git commit` 只会记录暂存区里的版本。等我把包含这个提交的分支推到 GitHub，别人才能从那里取到它。

**我以前容易忽略的是，`git add` 之后，文件还可以接着改。** 比如我先把图标声明加进暂存区，又补了一行注释。现在提交，注释会跟着一起交上去吗？

```bash
git status --short
git diff -- client/index.html
git diff --staged -- client/index.html
```

这时，`git status --short` 可能会显示 `MM client/index.html`。左边的 M 对应已经暂存的图标声明，右边的 M 对应后来补的注释。运行 `git diff`，看到的是注释；运行 `git diff --staged`，才会看到这次准备提交的图标声明。想把注释也带上，就得再 `add` 一次。

### 分支到底是什么？

我刚接触 Git 时，很容易把新分支想成一份复制出来的项目。其实刚建好分支的那一刻，Git 只是给同一次提交多取了一个名字。看图里的 C 就很直观。

![main 与 origin/main 同指提交 C，HEAD 指向 fix/icon，后者已前进到 D](diagram-branch-head.png)

在 C 上新建 `fix/icon`，它和 `main` 都指向 C。切到 `fix/icon` 提交一次，才有了图里的 D。橙色的 HEAD 指向 `fix/icon`，说明我现在就在这条分支上。切回 `main`，刚写的代码看起来像是消失了。再切回来，它还在 D 里。

图里还有一个名字很像的 `origin/main`。它记录着本机上次看到的远端 main 在哪里。断网也能查看这条记录，只是远端后来有没有变化，得联网更新后才知道。

所以，在 `fix/icon` 上执行 `git fetch origin`，即使 `origin/main` 往前走了，`fix/icon` 依然指向 D，手头的文件也不会跟着变。

## 02｜从 Fork Rin 开始，弄清三份仓库的关系

我在 GitHub 上有一份 [Ranch007/Rin](https://github.com/Ranch007/Rin)，它和官方的 [openRin/Rin](https://github.com/openRin/Rin) 各有自己的分支。Fork 在 GitHub 上建立关联仓库，Clone 把仓库取到本地，Branch 只在一个仓库里建立新的分支指针。

![Rin 官方仓库](01-rin-repository.png)

*左上角是 openRin/Rin，右上角的 Fork 可以在个人账号下创建副本。*

![官方仓库 upstream、个人 Fork origin 与本地仓库之间的五种操作方向](diagram-fork-remotes.png)

![Ranch007 的 Rin 副本](02-fork-repository.png)

*仓库名下方标明 Fork 来源。我的 main 比官方多 7 个提交。*

### 第一次准备环境

先安装 [Git](https://git-scm.com/downloads)，在终端中检查：

```bash
git --version
git config --get user.name
git config --get user.email
```

用户名和邮箱写进提交记录。它们和 GitHub 登录凭据是两件事。若只想为这个项目设置身份，克隆后进入项目目录执行下面两条，把示例替换为自己的署名和已验证邮箱，或者 GitHub 提供的隐私邮箱。

```bash
git config user.name "Your Name"
git config user.email "you@example.com"
```

在官方仓库点 **Fork**，创建自己的副本。用 HTTPS 时按凭据管理器提示授权；已经配置 SSH 的读者可以复制 Code 菜单里的 SSH 地址。不要把令牌拼进 URL 再贴给 AI 或发进文章。

![Code 菜单中的 HTTPS 地址](03-git-clone.png)

*复制前看看地址里的账号，它决定了克隆后 origin 默认指向谁。*

下面展示我的地址。实际使用时把第一行中的 `Ranch007` 换成自己的账号。已有本地仓库就直接进入目录，从 `git remote -v` 开始。

```bash
git clone https://github.com/Ranch007/Rin.git
cd Rin
git remote -v
```

如果还没有指向官方仓库的远端：

```bash
git remote add upstream https://github.com/openRin/Rin.git
git fetch upstream
git remote -v
git branch -a
git status -sb
```

对照 `git remote -v` 的输出，我这份仓库里的几个名字就能一一对上了。

| 名称 | 在我这里指什么 | 用途 |
|---|---|---|
| `origin` | Ranch007/Rin | 我从这里克隆，通常也推回这里 |
| `upstream` | openRin/Rin | 获取官方更新 |
| `main` | 本地分支 | 真正切换过去编辑的分支 |
| `origin/main` | 本地记录的个人主分支位置 | 比较个人 Fork |
| `upstream/main` | 本地记录的官方主分支位置 | 比较官方版本 |

如果最初克隆的就是官方仓库，`origin` 可能指向官方。确认还没有叫 upstream 的远端后，可以用 `git remote rename origin upstream`，再把下面地址里的 `Ranch007` 换成自己的账号，用 `git remote add origin https://github.com/Ranch007/Rin.git` 添加个人地址。最后复查已有分支的跟踪关系。

还有一个容易混淆的词。Git 把分支默认跟踪的目标也叫 upstream。即使我把官方仓库命名为 `upstream`，本地 main 的默认跟踪目标仍可能是 `origin/main`。在 PowerShell 中给下面的表达式加上引号：

```bash
git branch -vv
git rev-parse --abbrev-ref --symbolic-full-name '@{u}'
```

第二条如果提示没有上游分支，表示当前分支还没有默认跟踪目标。先别急着设置，想清楚以后要往哪儿推。

### 项目目录和 PR 的历史版本

回头看 [Rin 的贡献指南](https://github.com/openRin/Rin/blob/main/CONTRIBUTING_zh_CN.md) 和项目目录，能发现一个细节。浏览器怎么显示图标，主要看 `client/`；返回哪张原图，要看 `server/`。可那三个失败的测试却在 `scripts/__tests__/` 里。要查清这几件事有没有关系，得找回当时那份代码。

如果分支后来改名或删除了，仍可按 PR 编号取回代码。以下以三个 PR 为例，前提是 `upstream` 指向官方仓库。这些命令不会向 GitHub 写入内容。

```bash
git fetch upstream refs/pull/593/head:refs/remotes/review/pr-593
git fetch upstream refs/pull/594/head:refs/remotes/review/pr-594
git fetch upstream refs/pull/595/head:refs/remotes/review/pr-595
git show -s --format="%h %s" a1b0c503 54b6d20a efc988dc 5cb753d0
```

我查到的共同基线是 [a1b0c503](https://github.com/openRin/Rin/commit/a1b0c5034492dbe4115ec12f0bc61a35c71c2bb1)。三个 PR 当时的头提交依次为 `54b6d20a`、`efc988dc`、`5cb753d0`。PR 以后可以追加或重写提交，届时取回的 head 可能不同。如果短哈希无法解析，先看对应 PR 的 Commits 和 Files changed，确认历史版本是否还可取得。不要拿今天的 main 当成当时的基线。

## 03｜几个月没打开项目，先查清谁比谁多了什么 {#sync}

“更新到最新版”这句话，放在我这个项目里其实有两层意思。先得知道我电脑里的代码有没有跟上自己的 Fork，再看 Fork 里有没有漏掉官方的更新。两件事查出来的结果，还真不一定一样。

### 第一步，检查自己站在哪里

```bash
git rev-parse --show-toplevel
git status -sb
git branch -vv
git remote -v
```

第一行能避免在另一个同名目录里操作。状态中如果有未完成的 merge 或 rebase，先处理它。如果看到 `## main...origin/main`，这只能说明正在比较个人仓库。此时即使显示完全同步，也不能推断官方没有更新。

![远端地址与本地分支](04-git-remote.png)

*星号标记当前分支 main，旁边的 [origin/main] 是它的跟踪目标。这里还保留了一条本地备份分支。*

### 第二步，刷新记录，再比较两对分支

```bash
git fetch --all --prune
git rev-list --left-right --count main...origin/main
git rev-list --left-right --count upstream/main...origin/main
git log --oneline --graph --decorate --all -n 20
```

这两条 `rev-list` 的输出都只有两个数字。分支名写在左边，就看左边的数字；写在右边，就看右边的数字。数字表示这一边有、另一边没有的提交数。拿官方和个人 Fork 的比较来说，常见的结果有这几种。

| 官方独有 | 个人独有 | 这个结果意味着什么 |
|---:|---:|---|
| 0 | 0 | 两边指向同一提交 |
| 8 | 0 | 个人 Fork 可以沿着已有历史前进 8 个提交 |
| 0 | 7 | 个人 Fork 已包含官方历史，还多 7 个提交 |
| 8 | 7 | 两边各自前进，需要决定如何整合 |

[我的 Fork 和官方 main](https://github.com/openRin/Rin/compare/main...Ranch007:main) 当时正好是表里的第三种情况。第一次看到那个 7，很容易以为还有七次更新没拉下来。再看一眼顺序，`origin/main` 写在右边，**多出七个提交的是我的 Fork**。

![三份 main 的两次比较](05-git-compare.png)

*第一次是 0 0，本地和 Fork 一致。第二次是 0 7，下面七行就是个人 Fork 独有的提交。*

那我自己的电脑呢？截图里上一条比较的结果是 `0 0`，说明本地 main 已经和我的 Fork 对齐了。既然两边都不缺更新，接下来值得看的是这七个提交里究竟有什么。

```bash
git log --oneline upstream/main..origin/main
git log --oneline origin/main..upstream/main
git diff --stat upstream/main...origin/main
git diff --name-status upstream/main origin/main
```

第一行列出个人独有的提交，第二行反过来。那次比较的净变化集中在以下五个文件：

```text
client/index.html
client/src/app/providers.tsx
client/src/page/settings-helpers.ts
server/src/core/register-routes.ts
server/src/services/favicon.ts
```

七次提交，最后怎么只有五个文件？同一个文件前后改了几回，`git log` 会把每次提交都列出来。`git diff --stat` 只比较两个版本的内容，每个文件只占一行。

**这里的点号值得停下来读一次。** `git log A..B` 问“B 有、A 没有的提交有哪些”；`git log A...B` 看双方各自独有的提交。`git diff A B` 比较两个端点的文件，`git diff A...B` 从共同祖先比较到 B，适合预览 B 这一侧给 PR 带来的变化。换了子命令，三个点的含义也跟着变。

### 第三步，根据状态选择动作

![同步前先检查未提交的修改，再比较本地、个人 Fork 和官方仓库的提交](diagram-sync-check.png)

图里的命令只提示操作方向。`git add` 只把修改放进暂存区。切换任务前，我会把已完成的内容提交，或用 `git stash` 收起还没写完的修改。

下面几种情况可以分开看。先处理手头还没保存好的工作，再看本地和 Fork 的差异，最后才考虑要不要合入官方更新。

**情况 A：有未提交的修改。** 如果改动已经完整，先在所属分支提交。还没做完，可以临时保存：

```bash
git branch --show-current
git stash push -u -m "WIP before syncing Rin"
git stash list
git status --short
```

记下原分支。看到新记录且工作区干净再继续。`-u` 包含未跟踪文件，不包含被忽略的文件。没有实际保存新内容时，不能把旧的第一条 stash 当成这次的工作。恢复步骤见中篇第 7 节。

**情况 B：本地 main 只落后个人 Fork。** 工作区干净，第一组计数左边为 0，就可以：

```bash
git switch main
git merge --ff-only origin/main
git rev-parse main origin/main
```

如果最后打印的两个哈希一样，本地 main 就追上了个人 Fork。`--ff-only` 的意思是，顺着现有历史能走到目标提交，就把分支移过去。两边都各自有了新提交，Git 就停下来，留给我判断该怎么合并。

**情况 C：本地还有没推送的提交。** 先读 `git log --oneline origin/main..main` 和 `git diff --stat origin/main...main`。如果这些提交属于另一个任务，先用 `git branch backup/main-before-sync main` 给当前位置留个名字。备份分支只保留已提交的历史，工作区里的草稿仍需要另存。若本地与个人远端都有独立提交，可以在干净状态下从本地 main 建整合分支，再合入 origin/main：

```bash
git switch -c integrate/fork main
git merge origin/main
```

检查、测试通过后再决定是否把 main 快进到这个结果。若其中有不打算公开的提交，就不要把整个整合分支推到 GitHub。

**情况 D：本地 main 已和 Fork 对齐，官方有更新，个人没有独立提交。**

```bash
git switch main
git merge --ff-only upstream/main
git log --oneline origin/main..main
git push --dry-run origin main
```

先读将要推送的提交，再看目标地址。确认自己的 Fork 可以更新、推送对部署的影响也符合预期，再执行 `git push origin main`。预演不会运行远端构建，不能证明部署会成功。

**情况 E：个人和官方都有独立提交。** 我想保留双方，就先在本地试合并。以下假设 main 已包含个人 Fork 的最新历史。

```bash
git switch -c integrate/rin-upstream main
git merge upstream/main
git diff --stat main HEAD
git log --oneline --graph --decorate -10
```

遇到冲突先读中篇第 12 节。合并成功后，在这个分支验证自己的博客定制和官方功能。确认接受结果，再执行：

```bash
git switch main
git merge --ff-only integrate/rin-upstream
git push origin main
```

如果只想修一个上游 Bug，完全可以跳过个人 main 的整合，直接从官方基线开新分支，见第 5 节。

### 怎么知道这次真的同步好了？

```bash
git fetch origin
git rev-list --left-right --count main...origin/main
git rev-list --left-right --count upstream/main...main
git status -sb
```

第一组应是 `0 0`。第二组只要左边是 0，就说明抓取时的官方历史已经包含在本地 main 中。保留了个人提交，右边有数字很正常。

现在可以回答开头那个问题了。假如我还在 `fix/icon` 上，哪怕明确写出 `git pull upstream main`，Git 也会尝试把官方 main 整合进 **`fix/icon`**。命令里的 `main` 说的是从哪儿取，接收更新的是我当前所在的分支。只写 `git pull` 时，通常还要看这条分支跟踪谁，以及本地配置的整合方式。

GitHub 网页上也有个 **Sync fork** 按钮。它更新的是 GitHub 上的个人 Fork。网页同步完，电脑里的文件还是原来的版本。

![Sync fork 菜单](06-sync-fork.png)

*GitHub 提示没有新提交可取。个人 Fork 仍然领先 7 个提交，这两条信息并不矛盾。*

## 04｜从我的两次 PR 看，为什么我现在更愿意单独开分支

打开 [#575 的 Commits](https://github.com/openRin/Rin/pull/575/commits)，源分支是我的 main，里面有五个提交。再看 [#576 的 Commits](https://github.com/openRin/Rin/pull/576/commits)，源分支换成了 `codex/fix-favicon`，只有一个提交，但涉及的文件从五个变成了八个。

如果只看提交数，第二次似乎整齐了不少。不过，真正让我觉得单独开分支方便的，是下面这个很日常的情况。

假如官方还在审核我的图标修复，晚上我又想改改自己博客的页脚。要是 PR 从个人 `main` 发出，我把页脚也推到了 `main`，维护者第二天再打开 PR，就可能在图标修复里看到一段页脚代码。原来，**发出 PR 以后，源分支上的新提交还会继续出现在这个 PR 里**。

这样一来，从哪里开分支就得看我今天要改什么。

| 要做什么 | 从哪里开始 | 为什么 |
|---|---|---|
| 在自己网站继续改样式 | 保存现有定制的分支 | 需要接着自己的版本做 |
| 给 Rin 修复通用问题 | 最新的 `upstream/main` | 尽量让维护者只看到这次相关的修改 |
| 复现旧问题 | 当时的提交 | 今天的代码可能已经变了 |

如果已经把个人改动提交到了 main，我会先留下一个稳定的本地名字：

```bash
git branch snapshot/personal-main main
git log -1 --oneline snapshot/personal-main
```

这相当于给现在的 main 留了一个书签，原来的分支和文件都没动。以后想把其中某一次修复交给官方，还可以从官方 main 另开分支，用中篇第 10 节的 `cherry-pick` 把那次提交单独带过去。

### 我还得考虑正在运行的博客

我 Fork 中的 [Build 配置](https://github.com/Ranch007/Rin/blob/main/.github/workflows/build.yml) 监听了向 main、master、trunk 的推送，以及目标为这些分支的部分 PR 事件。[Deploy 配置](https://github.com/Ranch007/Rin/blob/main/.github/workflows/deploy.yml) 可以由 Build 完成事件触发，也支持手动运行。

因此我会打开自己 Fork 的 Actions，找上一次成功运行，核对触发事件、分支、提交哈希和目标环境。有配置文件并不能证明某次推送已经发布到了生产环境。要把个人定制迁移到 `personal` 之类的长期分支，还得先弄清部署从哪条分支取代码。仓库里改一个分支名，Cloudflare 的部署设置不会自动理解我的意图。

## 05｜从“标签页没图标”到一个独立的修复分支

回到最初那个图标。要判断 [#594](https://github.com/openRin/Rin/pull/594) 有没有修好，得分两个时间点看。

- 第一次打开首页，查看浏览器收到的 HTML 源码，里面已经有图标声明吗？
- 在设置里成功上传另一张同格式图标，不刷新页面，当前标签页引用的图标地址有没有变化？

这里有个容易看走眼的地方。开发者工具的 Elements 面板里即使已经有了图标声明，也可能是 React 加载后才补上的。想看浏览器一开始收到了什么，得看页面源代码。

所以打开 [#594 的文件差异](https://github.com/openRin/Rin/pull/594/files)，就能看到 `client/index.html` 的 `<head>` 里多了这一行：

```html
<link rel="icon" href="/favicon/original" />
```

完整修复还涉及移除重复声明、上传后的刷新、服务端缓存和回退逻辑。

### 日常开发：从刚获取的官方版本开始

如果今天再给 Rin 修一个类似的问题，我会从最新的官方 main 开始。下面借用 #594 的分支名说明第一次怎么创建。本地已有同名分支的话，直接看下一小节。

```bash
git fetch upstream
git switch --no-track -c codex/fix-favicon-display upstream/main
git branch -vv
git rev-parse HEAD upstream/main
```

`-c` 是创建并切换，末尾是起点。`--no-track` 让我只借用官方提交，不把官方 main 设置成这个修复分支的默认跟踪目标。首次发布时我再让它跟踪个人 Fork 上的同名分支。新建后两个哈希应该一样。

### 之前已经有这个分支了呢？

```bash
git branch --list codex/fix-favicon-display
git branch -r --list origin/codex/fix-favicon-display
```

- 本地已有，用 `git switch codex/fix-favicon-display`。
- 仅个人远端有，先 `git fetch origin`，再 `git switch --track origin/codex/fix-favicon-display`。
- 刚刚切走想回去，用 `git switch -`，但要先确认上一次的位置。
- 尚未推送的分支需要改名时，在该分支执行 `git branch -m fix/favicon-display`。已有 PR 的源分支不要随意改名，本地改名也不会同步重命名 GitHub 分支。

旧教程中的 `git checkout -b` 也能建分支。我习惯用 `switch` 切分支、用 `restore` 还原文件，读命令时更容易看出意图。分支名里的 `codex/` 只是这些案例里的前缀，Git 并不要求使用它。

## 06｜提交之前，先看看哪些改动会跟着一起交上去

在图标分支修改并保存文件后，先不要执行 `git add .`。

```bash
git status --short
git diff --stat
git diff -- client/index.html
git diff --check
```

我一般先扫一眼文件名和改动行数。只加了一行图标声明，结果整个文件都变了颜色，多半得先查查换行符。要是还多出一份编辑器配置，也该在提交前把它挑出来。`git diff --check` 可以帮忙找出一部分空白问题。

![VS Code 对比 comments.ts 的两个版本](07-code-diff.png)

*以评论模块为例，左侧红色表示删除，右侧绿色表示新增。审查时也要看改动所在的文件。*

确认后暂存：

```bash
git add -- client/index.html
git diff --staged --name-status
git diff --staged
git diff
```

这时再看最后一条 `git diff`，刚才明明看得见的图标声明，怎么没了？往上翻一行就能在 `git diff --staged` 里找到它。文件已经暂存，工作区和暂存区的内容一样了。

### 同一个文件混进了两件事

假设我顺便把页面标题也改成了自己博客的名字。文件已经整体暂存，可以先把它撤出暂存区，再分块选：

```bash
git restore --staged -- client/index.html
git add -p -- client/index.html
```

交互界面里 `y` 选中当前块，`n` 跳过，`s` 尝试继续拆分，`q` 停止。两行贴得太近拆不开时，我会先把个人标题改回去。选择完分别看 `git diff --staged` 和 `git diff`，确认图标在前者，个人标题在后者。提交前要记住，直接跑测试时读到的通常是整个工作区，包含没暂存的内容。

### 配置文件需要单独检查

```bash
git status --short --untracked-files=all
git check-ignore -v -- .dev.vars
git ls-files -- .dev.vars
```

第二条能告诉我是哪条规则忽略了这个路径，第三条检查它是否已经被跟踪。只在自己机器上使用的忽略规则可以放进 `.git/info/exclude`；团队都需要的规则适合写进 `.gitignore`。已经被跟踪的文件不会因为新增忽略规则就自动退出版本控制。

如果团队明确决定停止跟踪某个本地配置文件，可用 `git rm --cached -- 文件路径`，它会暂存从仓库删除该文件的变更，本机副本留下。提交前要考虑其他人拉取后的影响。凭据若已经公开，应尽快在服务端撤销或轮换，后续删除一行代码无法消除历史暴露。

### 提交前我会跑哪些检查？

先读所处版本的 [贡献指南](https://github.com/openRin/Rin/blob/main/CONTRIBUTING_zh_CN.md) 和根目录 `package.json`。仅在信任的项目副本中准备好对应的 Bun 环境和依赖，再运行当时项目的检查：

```bash
bun install --frozen-lockfile
bun run check
bun run test
```

当时我在 [#593](https://github.com/openRin/Rin/pull/593) 里记下了系统和工具版本，Windows、Bun 1.3.13。后来再查那几个失败的测试，这两项信息就派上了用场。想对照自己的环境，可以记下 `bun --version` 和 `git rev-parse --short HEAD` 的输出。只想看代码差异的话，不用装依赖，也不用连线上数据库。

图标相关的 17 项测试都过了，可一跑完整套测试，还是有三项报错。点开一看，出问题的竟然是 SQL 文件。[中篇接着聊，这三个报错为什么值得单独开一条分支。](/p/2026-12-15-git-rin-2/)
