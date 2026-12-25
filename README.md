# Ranch’s Planet

基于 Hugo + Stack 主题的个人技术博客，托管于 GitHub Pages。

## 更新日志

- **2026-12-25** 新增每周依赖提醒和手动升级，构建通过后自动创建 PR。标签云排除旧文，收紧目录缩进，Pages CMS 摘要移至正文前。
- **2026-12-22** 首页隐藏「旧文归档」文章。「读书笔记」更名为「眼界认知」，与「旧文归档」互换封面。精简 Pages CMS，修复日期格式。目录仅保留 H2、H3，去掉编号和圆点。
- **2026-12-17** 调整侧栏间距和头像，重整分类，将 2024 年的 11 篇文章归入「旧文归档」。
- **2026-12-16** 将站名改为 Ranch’s Planet，换用笑脸星球图标。
- **2026-12-15** 恢复 Hugo 主题，修复 CMS 字段丢失问题，增加部署前的首页空白检查。
- **2026-12-14** 接入 Pages CMS，部署时排除草稿。升级至 Hugo 0.172.2 和 Stack 4.0.4，引入 Dart Sass。
- **2026-10-18** 修正侧栏头像链接，点击头像即可访问博客源码仓库。
- **2026-10-01** 迁移至 Stack v4，恢复站内搜索，将文章整理为四大类并统一标签。
- **2026-07-04** 在部署流程中加入图片自动压缩，优化阅读时长和更新时间的显示。
- **2026-05-22** 侧栏头像改为自动同步 GitHub 头像。
- **2026-05-21** 将 Hugo 源码迁入本仓库，修复 GitHub Actions 部署权限和主题加载问题。
- **2024-10-18** 创建博客仓库，首次自动部署站点。

## 目录结构

```
├── archetypes/       # 文章模板
├── assets/           # SCSS、JS、图片
│   ├── scss/         # 自定义样式
│   └── img/          # 头像等图片资源
├── content/          # 内容
│   ├── post/         # 博文（按日期分组）
│   └── page/         # 独立页面（关于、友链、留言等）
├── layouts/          # 自定义模板
├── static/           # 静态文件
├── themes/
│   └── hugo-theme-stack/  # 主题（Git 子模块）
└── hugo.yaml         # 站点配置
```

## 环境准备

1. 安装 [Hugo Extended](https://gohugo.io/installation/)（版本 ≥ 0.157.0，建议使用最新稳定版）
2. 克隆仓库并初始化子模块：

```bash
git clone https://github.com/Ranch007/Ranch007.github.io.git
cd Ranch007.github.io
git submodule update --init
```

## 写文章

### 创建新文章

```bash
hugo new post/新文章标题/index.md
```

这会在 `content/post/新文章标题/` 下生成 `index.md`，包含预设的 Front Matter 模板。

### 编辑文章

打开 `content/post/新文章标题/index.md`，编辑内容。Front Matter 示例：

```yaml
---
title: 文章标题
description: 文章摘要
date: 2026-05-22
categories:
  - 零星感悟
tags:
  - blog
image: cover.png    # 文章封面图（放在同目录下）
---
```

文章封面图片直接放在文章目录下（如 `cover.png`），Hugo 会自动处理。

### 本地预览

```bash
hugo server -D
```

浏览器打开 `http://localhost:1313`，支持热更新。

## 部署

推送 `main` 分支即可，GitHub Actions 自动构建并部署到 `gh-pages` 分支，无需手动操作。

```bash
git add content/post/新文章标题/
git commit -m "新文章: XXX"
git push origin main
```

约 1-2 分钟后刷新 `https://ranch007.github.io` 即可看到新文章。

## 依赖更新提醒

[Check blog updates](.github/workflows/check-updates.yml) 每周一北京时间 09:00 检查 Hugo、Stack 和 Dart Sass 的最新稳定版。也可在 GitHub 的 Actions → Check blog updates → Run workflow 中选择 `main` 手动检查。

当前版本取自 [Hugo 和 Dart Sass 版本文件](.github/blog-versions.env) 和 Stack 子模块的 Git 标签。有新版时，工作流在 Issues 中创建或更新「博客依赖更新提醒」，附上发布说明链接。版本不变时保持静默，全部升级后在下次检查时关闭提醒。检查不会修改代码或触发部署。

### 手动升级

1. 在 Actions → [Update blog dependencies](.github/workflows/update-dependencies.yml) → Run workflow 选择 `main`，指定 Hugo、Stack、Dart Sass 或 `all`（全部）。
2. 工作流选择最新稳定版，运行 Hugo 构建并检查首页是否包含文章。没有更新或测试失败时不会创建 PR。若测试期间 `main` 有更新，请重新运行。
3. 在 Pull requests 查看草稿 PR 的版本差异和发布说明。确认页面布局及功能正常后，点击 Ready for review 并手动合并。合并到 `main` 后由现有部署工作流发布。

工作流使用内置 `GITHUB_TOKEN`。仓库 Settings → Actions → General → Workflow permissions 中需允许 GitHub Actions 创建 PR。

## 分类与标签

可选分类有「眼界认知」「日常所思」「零星感悟」「旧文归档」。标签可在 Pages CMS 或文章的 `tags` 字段中自由添加。

文章只要包含「旧文归档」分类，就不会出现在首页列表及其分页中。读者仍可通过归档、分类、标签页、站内搜索、RSS 和原链接访问。

侧栏标签云按非归档文章的篇数排序。新旧文章共用的标签只统计非归档文章，没有符合条件的标签时自动隐藏整个组件。
