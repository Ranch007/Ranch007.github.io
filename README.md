# Ranch’s Planet

基于 Hugo + Stack 主题的个人技术博客，托管于 GitHub Pages。

## 更新日志

- **2026-12-16** 将站名改为 Ranch’s Planet，换用像素星球图标。
- **2026-12-15** 发布《写给新手的 Git 实战指南》上、中、下三篇。
- **2026-12-15** 恢复 Hugo 主题，修复 CMS 字段丢失问题，增加部署前的首页空白检查。
- **2026-12-14** 接入 Pages CMS，支持在线编辑文章和站点配置，部署时排除草稿。
- **2026-12-14** 升级至 Hugo 0.172.2 和 Stack 4.0.4，引入 Dart Sass。
- **2026-10-18** 修正侧栏头像链接，点击头像即可访问博客源码仓库。
- **2026-10-01** 迁移至 Stack v4，恢复站内搜索，将文章整理为四大类并统一标签。
- **2026-07-04** 在部署流程中加入图片自动压缩，优化阅读时长和更新时间的显示。
- **2026-05-28** 发布《PowerShell PROFILE 实用手册》。
- **2026-05-22** 头像改用 GitHub 头像，在 README 中补充博客发布流程。
- **2026-05-21** 将 Hugo 源码迁入本仓库，修复 GitHub Actions 部署权限和主题加载问题。
- **2024-11-19** 发布 Burp Suite 与 MuMu 模拟器抓包教程。
- **2024-11-13** 发布 GNS3 安装部署教程。
- **2024-11-12** 发布两篇 HCIA 笔记，介绍数通网络基础与五层协议架构。
- **2024-11-09** 新增 VS Code 配置 C/C++ 环境和 Scoop 使用教程。
- **2024-11-08** 发布 Windows 11 上的 Docker 部署指南。
- **2024-11-02** 发布 WSL2 安装与使用教程。
- **2024-10-22** 发布 jEnv for Windows 安装与配置指南。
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
  - 环境部署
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

## 分类与标签

**分类**（4 个）：网络工程、网络安全、环境部署、博客与建站

**标签**：在 Front Matter 中自由添加，已有标签会自动聚合。
