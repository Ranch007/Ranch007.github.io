---
title: "写给新手的 Git 实战指南（中篇）｜从两个 Bug 到三个 Pull Request"
slug: "2026-12-15-git-rin-2"
description: "修网站图标时遇到 Windows 测试失败，如何切换任务、分开提交、处理 PR 更新与冲突。"
date: "2026-12-15T08:01:00+08:00"
hidden: false
draft: false
categories: ["博客与建站"]
tags: ["Git", "GitHub", "Rin", "开源协作"]
---

> 系列导航 · [上篇](/p/2026-12-15-git-rin/) · **中篇** · [下篇](/p/2026-12-15-git-rin-3/)

[上篇](/p/2026-12-15-git-rin/)最后留了个疑问。我给博客改了个图标，怎么就把数据库迁移测试弄坏了？

其实，这句话里有个我当时还没法确定的地方。测试确实是在我改完图标以后跑的，可报错是从什么时候开始的呢？

## 07｜我改的是网站图标，为什么 SQL 迁移测试会失败？ {#task}

翻开 [#594 的验证记录](https://github.com/openRin/Rin/pull/594)，图标相关的 17 项测试全部通过。再往下看，全量测试有 483 项通过，3 项失败。报错的地方都在 `feeds.top` 的迁移测试里。

最直接的办法，是找出修改图标之前的那份官方代码，在同一台电脑上，用同一个版本的 Bun 再跑一次。如果那三个错误照样出现，就有理由把它们单独拿出来查了。

### 方法一，临时收好现场再切分支

![用 stash 保存进度，切换分支提交测试修复，回到原分支后恢复修改](diagram-stash-switch.png)

这时手边有两件事要处理。图标的代码还得留着，跑测试时又得把它排除在外。偶尔碰到这种情况，用 `stash` 就很方便。

先看看有哪些文件改过，哪些已经暂存，再给这次临时保存写个自己能认出来的说明。

```bash
git status -sb
git diff --staged --stat
git stash push -u -m "WIP: favicon display before Windows test"
git stash list
git stash show --stat --include-untracked 'stash@{0}'
git status --short
```

为什么不直接切分支？因为 Git 有时会把还没提交的修改一起带过去。只要切换时不会覆盖这些内容，它就可能允许切换。看见终端提示已经换了分支，手头那几行图标代码说不定还在。

所以，最后一次 `git status --short` 的输出很重要。确认工作区干净、`git stash list` 里也有刚才那条记录，就可以从修复前的官方提交 `a1b0c503` 新建分支了。这里沿用 [#593](https://github.com/openRin/Rin/pull/593) 的分支名。

```bash
git switch -c codex/fix-windows-migration-test a1b0c503
git status --short
git rev-parse --short HEAD
bun test ./scripts/__tests__/feeds-top-migration.test.ts
```

平时开新分支，我希望官方代码越新越好。这一次恰好相反。要查清当时的报错，就得用当时的版本，否则上游后来的一次改动也可能影响结果。

### SQL 文件明明存在，为什么会报 ENOENT？

在当时的 Windows 环境里，三项测试依然失败。错误信息指向 `0000.sql`、`0011.sql` 和 `0012.sql`，说找不到文件。可用 Git 查一下，三个文件都在仓库里。下面第一条命令列出它们。要看第二条命令里的历史差异，本地得先有 #593 的提交 `54b6d20a`，取回方法见[上篇第 2 节](/p/2026-12-15-git-rin/)。

```bash
git ls-files -- server/sql/0000.sql server/sql/0011.sql server/sql/0012.sql
git diff a1b0c503 54b6d20a -- scripts/__tests__/feeds-top-migration.test.ts
```

问题出在了路径上。原来的代码从文件 URL 中取出 `.pathname`，在 Windows 上会得到类似 `/C:/.../server/sql/` 的字符串。仔细看，盘符前多了一个斜杠。用 `fileURLToPath` 把 URL 转成本机路径，就能读到文件了。

![PR #593 的 SQL 目录路径修复](09-windows-fix.png)

*在 [#593 的文件差异](https://github.com/openRin/Rin/pull/593/files) 里，改动都集中在测试文件，三个 SQL 文件原封未动。*

```diff
+import { fileURLToPath } from "node:url";
-const SQL_DIR = new URL("../../server/sql/", import.meta.url).pathname;
+const SQL_DIR = fileURLToPath(new URL("../../server/sql/", import.meta.url));
```

像这种问题，我喜欢先跑刚才报错的那组测试。它们过了，再看项目里其他地方有没有受到影响。

```bash
git diff --stat
bun test ./scripts/__tests__/feeds-top-migration.test.ts
bun run test
bun run check
```

当时在 Windows 上用 Bun 1.3.13 跑出来的结果如下。

| 对照项 | 官方基线 | 只应用 #593 的修复 |
|---|---|---|
| 迁移测试 | 3 通过、3 失败 | 6 项全通过 |
| 全量测试 | 未单独记录总数 | 483 项全通过 |
| SQL 与测试断言 | 原有版本 | 保持不变 |

这里还有个容易误读的数字。#594 是 483 项通过、3 项失败，怎么到了 #593，483 项通过就算全过了？把两个 PR 放在一起看就明白了。#594 里还有图标测试的改动，两边跑的测试总数本来就不同。要判断路径修复有没有用，最清楚的证据在表格第一行，**同样的六项迁移测试，从只过三项变成了全部通过**。

### 做完支线，怎样回到刚才写了一半的页面？

确认修复有效后，先把测试文件的修改提交在这条分支上。下一节会用它讲一次完整的提交过程。等工作区干净了，就可以回去接着改图标。

```bash
git switch codex/fix-favicon-display
git stash list
git stash apply --index 'stash@{0}'
git status -sb
git diff --staged
git diff
```

这里假设刚才的记录仍在第一条。`--index` 会尝试恢复原来的暂存状态。确认文件和暂存内容都回来了，再用 `git stash drop 'stash@{0}'` 删除已核对的这一条。stash 列表由同一仓库的工作分支共享，编号会随新增和删除变化，操作前重新看一次。

`git stash pop` 也能恢复进度，成功后还会顺手删掉那条记录。对刚刚切了几次分支的我来说，先 `apply`，等看过文件再删，心里更有底。恢复时遇到冲突，保留这条记录，处理方法见第 12 节。

### 方法二，同时打开两份代码

如果两个版本要来回看好几次，每次都收起修改、切分支、再恢复，多少有点麻烦。这时可以用 `git worktree` 把两份代码放在相邻的目录里，同时打开。下面是另一种做法，直接在原仓库根目录执行就行。

```bash
git worktree add -b review/windows-baseline ../Rin-windows a1b0c503
git worktree list
git -C ../Rin-windows status -sb
```

现在原目录保留我尚未完成的图标修改，旁边的 `Rin-windows` 有自己的工作区、暂存区和当前分支。两边共享对象和分支历史，不必重新克隆。新目录需要单独准备依赖；忽略的本机配置不会自动复制过去。

完成工作并保存提交后，先检查 `git -C ../Rin-windows status --short`，还要确认没有需要留下的本地配置，再从原目录运行 `git worktree remove ../Rin-windows`。移除工作目录不会顺便删除 `review/windows-baseline` 分支。

还有一种更简单的情况。有时手上的代码已经写到可以单独说明的程度，只是暂时不想发出去。那就留在自己的功能分支上，先做一次本地提交。GitHub 上的 PR 要等我推送后才会更新。

## 08｜从本地提交到第一次推送

回到刚才那份 Windows 测试修复。我要是把改动交给另一个人看，最希望他一眼就能确认两件事：这次只改了测试文件，原来的断言也都还在。

```bash
git branch --show-current
git status --short
git add -- scripts/__tests__/feeds-top-migration.test.ts
git diff --staged --name-only
git diff --staged --check
git diff --staged
```

文件清单里应该只有 `feeds-top-migration.test.ts`。要是在这里看到了 `client/index.html`，那就得回头看看，刚才切换任务时是不是把图标的改动也带过来了。确认无误，再提交。

```bash
git commit -m "test: 修复 Windows 下 feeds.top 迁移测试的 SQL 文件路径"
git show --stat --oneline HEAD
git status -sb
git diff --exit-code 54b6d20a HEAD
```

最后一条是我回头核对 #593 时用的，日常提交可以省略。即便两个人从同一个版本出发，写出一模一样的代码，提交时间、作者不同，哈希通常也会不同。`git diff --exit-code 54b6d20a HEAD` 比较的是两个版本里的文件内容。如果没有输出，紧接着在 PowerShell 里看 `$LASTEXITCODE` 也是 0，就说明两份代码一致。

### 为什么一个写 test，另一个写 fix？

#593 改了测试如何找到文件，产品的 SQL 和业务逻辑都没有动。#594 改变了用户打开页面和上传图标后的行为。根据 [Rin 贡献指南](https://github.com/openRin/Rin/blob/main/CONTRIBUTING_zh_CN.md)，我会按改动目的挑选前缀，例如新增功能用 `feat`、修复行为用 `fix`、测试用 `test`、文档用 `docs`。一个提交能不能用一句话解释，往往比它改了多少行更能说明问题。

### 第一次发布新分支

到这一步，修复还只在电脑里。下面借 #593 的分支说明第一次推送的过程。带 `--dry-run` 的那一行可以预览推送目标。确认仓库地址和分支名都对了，再执行 `git push -u`。

```bash
git remote get-url --push origin
git branch --show-current
git log --oneline upstream/main..HEAD
git push --dry-run origin codex/fix-windows-migration-test
git push -u origin codex/fix-windows-migration-test
git branch -vv
```

有个细节值得留意。这里在 `git push` 后面写明了分支名，Git 就会去推那条分支，哪怕我刚才查看的是另一条。所以预览时，我会把它和 `git branch --show-current` 的结果对一下。

第一次推送加上 `-u`，本地分支就和个人 Fork 上的同名分支建立了跟踪关系。看最后一条 `git branch -vv` 的输出，分支名旁边应该多了一个带 `origin/` 的名字。以后在这条分支上继续改，通常直接 `git push` 就够了。

## 09｜提交 PR 前，我先站在审核者的位置看一遍

刚才用 `git show` 看过了，最近一次提交只改了一个文件。那 GitHub 上的 PR 也只会有这一个文件吗？还真不一定。上篇提到过的个人页脚，哪怕是一个月前改的，只要这次分支把它一起带了过来，审核者就可能看到它。

在准备提交的分支上运行：

```bash
git fetch upstream
git status -sb
git log --oneline upstream/main..HEAD
git diff --stat upstream/main...HEAD
git diff upstream/main...HEAD
```

我先读提交标题，再读文件清单，最后看逐行变化。这里的 HEAD 只包含已提交内容，GitHub 还只能看到已经推上去的版本。推送后可再用 `git fetch origin` 和 `git rev-list --left-right --count 'HEAD...@{u}'` 核对同名跟踪分支。两列均为 0，才说明刚才检查的版本和跟踪目标相同。

### GitHub 页面上最容易选反的两个位置

进入官方仓库，选择 **Pull requests → New pull request → compare across forks**。以 #594 为例：

| 页面字段 | 当时选择的值 |
|---|---|
| base repository | `openRin/Rin` |
| base | `main` |
| head repository | `Ranch007/Rin` |
| compare | `codex/fix-favicon-display` |

选好以后，我习惯把页面上的两个分支连起来读一遍。拿 #594 来说，就是把我 Fork 里的 `codex/fix-favicon-display` 合到官方的 `main`。再点开 **Files changed**，要是看到了 Windows 迁移测试的文件，先别发 PR，回去查查分支是从哪里建的。

![跨仓库创建拉取请求](10-create-pr.png)

*图中右侧选的是个人 main。要提交上表的 #594，应把最右侧的比较分支换成 codex/fix-favicon-display。*

### 让别人能复现，也能判断我没有验证什么

[我在 #594 里写的说明](https://github.com/openRin/Rin/pull/594)包括下面几件事。其中有一项，写完代码以后特别容易漏掉。

> **如何复现**  
> 打开首页，检查初始 HTML 中是否已有图标声明。上传同格式的另一张图标，观察当前标签页是否还在使用旧链接。
>
> **这次改了什么**  
> 首页提前声明原图地址。上传成功后给图标链接加版本参数；上传失败保留原链接。原图接口允许重新验证，没有原图时回退到已有图标。
>
> **验证结果**  
> 17 项图标相关测试通过，构建产物里能找到图标声明。全量测试 483 项通过，3 项 Windows 迁移测试失败，在未修改基线上也能复现，另见 #593。
>
> **还没覆盖的部分**  
> 不同真实浏览器的缓存行为仍需要手动验证。

最后那句“还没在浏览器里验证”，对看这个 PR 的人很有用。打开构建出来的 HTML，能找到图标链接，这件事已经确认了。可用户刚换完图片，眼前这个标签页会不会立刻跟着变，还需要有人打开浏览器看一看。

![PR #594 的问题描述、修改与验证](11-pull-request.png)

*验证部分单独列出了图标测试、全量测试和仍待浏览器验证的行为。*

如果关联已有 Issue，可写 `Refs #编号` 说明关联；确实会解决该 Issue 并希望合并后联动关闭时，再使用 `Closes #编号`。相关 PR 之间像 #594 引用 #593 一样直接互相引用即可。

### 检查失败和收到审核意见之后

先在 PR 的 Checks 中打开失败的任务，找第一条有意义的错误、执行命令和运行环境，别只摘最后一句退出码。用相同命令在当前修改和干净基线上对照。#594 的本地测试记录只能说明当时本机的情况，不能替代 GitHub 上实际的检查结果。

![PR #594 的 Checks 页面](12-pr-checks.png)

*页面显示本次工作流没有执行任务，上一张图也提示部分检查等待批准。不能据此认定 CI 已通过或测试失败。*

如果维护者看完后，希望补一条“上传失败时仍然保留原链接”的测试，接下来就回到原来那条分支，补上测试、提交、推送。再打开同一个 PR，新的提交已经在 Commits 里了。回复时告诉对方改了哪里、怎么验证的，就可以接着讨论。

[Rin 的贡献指南](https://github.com/openRin/Rin/blob/main/CONTRIBUTING_zh_CN.md)也建议进入审核后少做强制推送。保留前一轮的提交，维护者下次就能只看后来补的部分。

## 10｜同样是换了图标不生效，为什么分成两个 PR？

假如刚把网站图标从一张 JPG 换成 PNG，浏览器里还是旧图。可能是标签页根本没重新请求，也可能是请求发出去了，服务器挑出来的却还是那张 JPG。后一种情况，就算把浏览器缓存清空，拿到的还是旧图。再看 RSS，问题也可能跟着出现。

![三个同时开放的拉取请求](13-pr-list.png)

*从下往上依次是 Windows 测试、图标显示、图标存储。它们可以分别审核。*

| | [#594 显示与刷新](https://github.com/openRin/Rin/pull/594/files) | [#595 存储与读取](https://github.com/openRin/Rin/pull/595/files) |
|---|---|---|
| 如何触发 | 打开首页，或换一张同格式图标 | 先传 JPG，再上传内容不同的 PNG |
| 观察哪里 | 初始 HTML、当前标签页引用的 URL | 原图接口、重新生成的 RSS |
| 失败时关心什么 | 上传失败别刷新成错误地址 | 转换失败别丢掉上次可用的原图 |
| 验证重点 | 何时请求图片 | 最终选中了哪张图片 |

这两个问题再加上 Windows 测试，最后各有一个 PR。它们之间有没有谁依赖谁的关系？除了看文件，还可以直接看每次提交的父提交。本地缺少这几次提交时，可以先按上篇第 2 节的方法取回 PR 记录。

```bash
git show -s --format="%h %p %s" 54b6d20a efc988dc 5cb753d0
git merge-base efc988dc 5cb753d0
git log --oneline a1b0c503..efc988dc
git diff --name-only a1b0c503 efc988dc
git diff --name-only a1b0c503 5cb753d0
```

第一条命令里的 `%p` 会打印父提交。三个结果放在一起，关系就很清楚了。

![从同一基线出发，分别修复测试路径、图标显示与存储问题](diagram-pr-branches.png)

三个提交各自从同一个起点出发。如果我从 #594 的头提交创建 #595，后者就会继承前者。在 #594 进入主分支之前，审核 #595 的人可能得再读一遍 #594。

再对照最后两份文件清单，还有个有意思的地方。两条分支各自从官方版本出发，却都改到了 `server/src/services/favicon.ts` 和 `server/src/services/__tests__/favicon.test.ts`。所以，哪怕两个 PR 可以分开审核，等其中一个合并后，另一个仍然要检查有没有冲突，还得把显示和存储放到一起测一遍。

### 我已经把修改写在一起了，还能拆吗？

如果两件事已分别提交，可以把所需提交应用到干净分支。例如，想把 #593 的测试修复带到另一个尚未包含该修复的维护分支，可以先切到那个分支，检查工作区，再执行 `git cherry-pick 54b6d20a`。

`cherry-pick` 把指定提交引入的修改应用到当前分支，原分支仍然保留。遇到冲突时解决后 `git add` 再 `git cherry-pick --continue`，决定放弃则用 `git cherry-pick --abort`。

如果两件事挤在同一个提交中，直接 cherry-pick 会把两件事一起带过来。在独立、干净的分支可用 `git cherry-pick -n 提交号` 先不提交，再用 `git restore --staged -- .` 撤出暂存区，按文件或 `git add -p` 区分。提交了第一件事后，剩下的改动仍然留在工作区。先保存它们再切换，不要用一次整体还原把第二件事丢了。

## 11｜PR 还没合并，官方又更新了

看到 GitHub 提示分支落后了几个提交，我得先看看这几个提交改的是什么。

```bash
git fetch upstream
git branch --show-current
git rev-list --left-right --count upstream/main...HEAD
git log --oneline HEAD..upstream/main
git diff --name-only HEAD...upstream/main
```

最后一条有意把官方放在右边，我关心的是两边分开后官方动过哪些文件。如果刚合并了另一份图标修复，我会优先看两份共同改过的文件。若上游只改了无关文档，项目也没要求更新到最新基线，可以继续等待审核。

### 方案一，合并官方更新

假设我已经切到待更新的个人功能分支，确认工作区干净、提交已保存：

```bash
git merge upstream/main
git log --graph --oneline --decorate -10
```

假设我和官方都从 B 开始改。官方走到了 C，我在自己的分支上提交了 D。现在把 C 合进来，就得到图中上半部分的 M。

![Merge 保留分叉并新增合并提交，Rebase 把 D 重放为 D′](diagram-merge-rebase.png)

M 有两个父提交。原来的 D 还在，其他人基于 D 做的工作容易接续。检查并通过测试后，按原来的跟踪关系普通推送即可。

### 方案二，把自己的提交重放到新基线

再回到合并前，想想另一种做法。假如 D 还只在我电脑上，可以把它带来的修改放到 C 后面重新应用一次。图中下半部分的 D′ 就是这样来的。

```bash
git branch backup/before-rebase HEAD
git rebase upstream/main
git log --oneline upstream/main..HEAD
git diff --stat upstream/main...HEAD
```

```text
A ── B ── C ── D′   当前分支
      ╲    ↑
       D   upstream/main
       ↑
       backup/before-rebase
```

即使补丁相同，D′ 的父提交变了，哈希也会变。可以用 `git range-diff upstream/main..backup/before-rebase upstream/main..HEAD` 比较整理前后的补丁序列。遇到疑问时先保留备份分支。

### 为什么普通 push 被拒绝？

如果远端还指向 D，新历史 D′ 不再包含 D，普通推送会被拒绝。这能提醒我停下来确认有没有人的工作会被覆盖。对于共享分支或已进入审核的 PR，我优先保留现有历史，并遵守项目约定。

只有当我拥有这个功能分支、核对过远端旧提交、确认团队允许重写时，才会考虑带显式期望值的 lease。下面是 **PowerShell 原理示例**，分支名是占位符。先在 rebase **之前**取回并审阅远端，记录我愿意替换的确切版本：

```powershell
$branch = "my-private-topic"
git fetch origin
git branch --show-current
git log --oneline "HEAD..origin/$branch"
$expected = git rev-parse "refs/remotes/origin/$branch"
```

如果当前分支不符、命令失败或日志里有未经整合的提交，停下来。确认无误并完成 rebase、复查和测试之后，才可能执行：

```powershell
git push "--force-with-lease=refs/heads/${branch}:$expected" origin "HEAD:refs/heads/$branch"
```

远端分支如果已经离开记录的那个提交，推送会失败。此时重新调查，不要只刷新变量再重试。`--force` 没有这层指定旧值的检查。日常同步个人 main 不需要这条命令。

## 12｜冲突出现时，我怎样判断应该保留哪一边？

#594 和 #595 都改到图标服务和测试文件。改到同一个文件并不必然冲突，Git 可能自动合并不同位置的改动。即便它能合并，也可能出现一种情况：前端发出了新的请求，服务端却仍然返回旧文件。因此我会把文本冲突和最终功能分开检查。

### 先看哪些文件还没有处理完

```bash
git status
git diff --name-only --diff-filter=U
git diff
```

第一条说明当前操作，第二条只列还未解决的路径。打开冲突文件，默认格式中 `<<<<<<<` 到 `=======` 之间是当前一侧的内容，分隔线到 `>>>>>>>` 是另一侧。先看两边分别想改变什么，再编辑出最后应该保留的版本，删掉冲突标记。VS Code 的合并编辑器可以并排查看双方和结果，保存前尤其要注意重复声明和被覆盖的条件分支。

如果需要看完整上下文，可以在暂存之前读取 Git 索引中的三个版本。以下以图标服务的路径为例，只有对应路径确实冲突且相应版本存在时才适用。

```bash
git show :1:server/src/services/favicon.ts
git show :2:server/src/services/favicon.ts
git show :3:server/src/services/favicon.ts
```

它们分别是共同基线、当前一侧和另一侧。文件被一边删除等情况可能缺少某个版本。确认合并结果后，只暂存已经解决的文件：

```bash
git add -- server/src/services/favicon.ts
git diff --staged --check
git diff --staged
git status
```

此时 `git add` 也表示我已处理这个路径。所有冲突都消失后，再根据 status 提示继续。

### 看清楚自己正在做哪种操作

| 当前操作 | 解决并暂存后 | 想放弃时 |
|---|---|---|
| merge | `git merge --continue` | `git merge --abort` |
| rebase | `git rebase --continue`，可能再遇到下一次冲突 | `git rebase --abort` |
| cherry-pick | `git cherry-pick --continue` | `git cherry-pick --abort` |
| stash apply / pop | 解决后 `git add`，按需要继续编辑 | 没有 `git stash --abort`，先保留现场和 stash |

Rebase 是把我的提交一个个重放到新基线上，界面里的“当前”和“传入”可能跟直觉相反。先读 `git status`，再用 `git rebase --show-current-patch` 看正在重放什么。不要用 `--skip` 消除报错，它会跳过当前补丁。

stash 恢复有冲突时先看 `git stash list`，保留原记录，解决后确认没有遗漏再删除。如果原工作区一开始就有其他未保存内容，abort 也未必能完整恢复它们，这就是我喜欢从干净状态开始的原因。

回到 Rin 的例子，哪怕图标服务的代码已经顺利合到了一起，还是得试试先上传 JPG 再换成 PNG，分别看看标签页、原图接口和 RSS 拿到的是哪张图。Git 能告诉我哪些行已经合并，最后显示的图片对不对，还得看实际结果。

等我再去看自己的 Fork，光是名字里带 `favicon` 的分支就有三条。有一条对应的 PR 早已关闭，另外两条还开着。[下篇就从这三条名字很像的分支说起。](/p/2026-12-15-git-rin-3/)
