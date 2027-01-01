<p align="center"><img src="docs/logo.svg" alt="" width="68"></p>

<h1 align="center">GitHub 项目发布</h1>

<p align="center">在 Codex 中发布和更新 GitHub 项目。你可以只分享选中的文件，把其他资料和原始提交记录留在本机。</p>

<p align="center">
  <a href="#安装到-codex"><img alt="Codex Skill" src="https://img.shields.io/badge/Codex-Skill-156f68"></a>
  <a href="skills/github-publish/references/local.md"><img alt="Python 3.10+" src="https://img.shields.io/badge/Python-3.10%2B-24649b"></a>
  <a href="skills/github-publish/references/github.md"><img alt="Git" src="https://img.shields.io/badge/Git-required-91452c"></a>
  <a href="LICENSE"><img alt="MIT License" src="https://img.shields.io/badge/license-MIT-555c82"></a>
</p>

<p align="center"><strong>简体中文</strong> · <a href="README.en.md">English</a> · <a href="README.ko.md">한국어</a></p>

<p align="center"><strong><a href="#安装到-codex">安装</a></strong> · <a href="#本地预览">本地预览</a> · <a href="#首页需要什么演示">演示素材</a> · <a href="skills/github-publish/SKILL.md">发布流程</a> · <a href="https://github.com/iamh90/github-publish-skill/issues">反馈</a></p>

## 可以用它做什么

- **检查待发布的文件**　生成独立副本，核对文件清单，查找可能泄露的密钥或个人信息。
- **整理项目首页**　按读者需要安排栏目，编写多语言说明和使用示例，核对安装步骤、图片和文档链接。
- **更新已有仓库**　对照 GitHub 上的版本，列出新增、修改和删除的文件。遇到冲突或疑似误删时先暂停同步。
- **发布新版本**　整理发行说明，核对版本标签和附件。发布后，检查访客能下载的文件是否与本地一致。

## 本地预览

你想公开一个照片改名脚本，项目里却还有私人照片和本地配置。[安装技能](#安装到-codex)后，可以先在本机确认哪些文件会放进分享副本。

> 用 $github-publish 只在本地预览 README.md 和 rename.py，列出检查结果，不建仓、不上传。

**预览结果**　副本里只有 `README.md` 和 `rename.py` 。照片目录 `photos/` 和配置文件 `.env` 都留在原项目里。

扫描会提示风险，文件内容保持原样。发布前，请确认说明和脚本里没有私人信息或密钥。

[查看只导出说明文件的步骤图](docs/preview.svg) · [本地检查方法](skills/github-publish/references/local.md)

## 安装到 Codex

需要 Python 3.10 或更高版本和 Git。先阅读[技能说明](skills/github-publish/SKILL.md)。如果 Codex 提供[技能安装器](https://developers.openai.com/codex/skills/)，可用下面的指令安装。

```text
$skill-installer 请从 https://github.com/iamh90/github-publish-skill/tree/main/skills/github-publish 安装这个技能。
```

也可以把 [github-publish 文件夹](skills/github-publish)连同许可证一起复制到技能目录。已有同名技能时，先核对差异。重启 Codex 后，输入 `$github-publish` 即可选择这个技能。

建议从 [Gitleaks 官方发行页](https://github.com/gitleaks/gitleaks/releases/tag/v8.30.1) 获取敏感信息扫描工具，并确保能从 PATH 找到它。仓库不含扫描工具或 GitHub 登录凭据。

## 常用请求

**检查已有仓库**

> 用 $github-publish 只读检查这个仓库的安装说明、最新版本和下载链接，告诉我哪些地方和公开源码不一致。

**只看首页提纲**

> 用 $github-publish 给这个库列一份面向开发者的首页提纲。先讲怎样调用和能得到什么结果。只给提纲，不改文件、不上传。

**整理项目说明**

> 用 $github-publish 更新中英文项目介绍，沿用现有图标，给新用户一个能直接试的例子。先给我看本地草稿。

**同步一次更新**

> 用 $github-publish 把这次改动同步到现有仓库。按用途分组提交，不发新版。

## 选择操作范围

预览和扫描在本机完成。创建仓库、推送改动和发布版本需要相应授权及可用的 GitHub 连接或 Git。仅要求检查时，仓库内容保持不变。

[首次公开](skills/github-publish/references/local.md) · [同步仓库](skills/github-publish/references/github.md) · [发行版与附件](skills/github-publish/references/release.md)

### 和 Git 一起使用

提交已经审核完毕时，可以直接用 Git [查看差异](https://git-scm.com/docs/git-diff/zh_HANS-CN)、[推送](https://git-scm.com/docs/git-push/zh_HANS-CN)和[核对远端](https://git-scm.com/docs/git-ls-remote/zh_HANS-CN)。需要挑选公开文件、整理文档或准备下载包时，可以交给 Codex 处理。已有的 [Git 钩子](https://git-scm.com/book/zh/v2/自定义-Git-Git-钩子)或自动化流程可以继续使用。

## 项目说明与演示

新项目默认以英文为首页，语言入口按英文、简体中文排列。初始化时可多次传入 `--language` 添加其他语言。已有项目保留原有语种和链接。脚本记录选择，智能体负责翻译。只同步指定文件时，其他文档保持原样。

- 项目名称较长时，可评估简称并保留正式全名。改名前核对 GitHub 同名项目和受影响的入口，改后检查旧链接和下载。
- [仓库简介检查](skills/github-publish/references/showcase.md#仓库简介检查)会先看侧栏短句能否独立说清用途和结果，再对照各语言首页和当前功能，找出过时或夸大的说法。
- [首页栏目](skills/github-publish/references/showcase.md#按项目选择首页栏目)可以合并、调序或省略。小工具用一条命令和输出就能讲清用法时，示例和快速开始可以合在一起。也可以单独评审或改写指定栏目。
- [项目介绍](skills/github-publish/references/showcase.md#仓库首页)可包含快速开始、使用示例和已验证的[在线体验](skills/github-publish/references/showcase.md#在线体验)。新建或部署体验站需要授权。
- [本地检查](skills/github-publish/references/local.md#首页自动回归检查)会拦截空白说明。核对完整提交时，如果说明里引用的本地图片或文档明确缺失，发布也会暂停。智能体会另行核对安装命令、译文和实际效果。

### 首页需要什么演示

截图可以展示界面，动图可以演示短操作。需要逐步讲解时可以制作视频。你可以只要建议，或要求[制作本地预览](skills/github-publish/references/demo.md)。制作和上传分别授权。同步仓库或发版不会自动上传演示素材。

网页截图和 WebP 动图可由浏览器生成。制作 MP4 视频还需要 FFmpeg 和 FFprobe。

已有图标会保留。缺少图标或需要重绘时，智能体可以调用合适的设计技能，也可以直接绘制。查阅公开资料、制作素材和上传文件分别遵守你的授权范围。

[参考项目](skills/github-publish/references/benchmarks.md) · [专业技能分工](skills/github-publish/references/showcase.md#选择专业技能) · [图标](skills/github-publish/references/showcase.md#项目图标) · [展示方式](skills/github-publish/references/showcase.md#选择展示方式) · [同类工具对比](skills/github-publish/references/showcase.md#同类工具对比)

## 验证脚本

可用[技能选择用例](skills/github-publish/tests/skill-selection.md)检查当前智能体怎样分工。以下脚本测试单独验证本地工具。

设置 `DEMO_WEB_TEST=1` 并准备 Node.js、Playwright 与 Chromium 可单独测试截图和动图。视频用例还需 Pillow、字幕字体、FFmpeg 和 FFprobe，将 `DEMO_FFMPEG` 设为可信 FFmpeg 绝对路径。缺少相应环境时检查跳过项。

在仓库根目录运行以下命令。提交历史测试需要在 PATH 中找到 Gitleaks。系统将 Python 3 命名为 `python3` 时，替换命令中的 `python`。

```sh
python -B skills/github-publish/scripts/publish.py --help
python -B -m unittest discover -s skills/github-publish/tests -v
```

发布脚本帮助页列出 `init`、`export`、`check`、`record` 四个命令。测试使用虚构内容、临时目录和本地 Git 仓库，不向 GitHub 推送。运行环境需要允许创建硬链接和本地 Git 传输。

| 检查结果 | 下一步 |
| --- | --- |
| `local-copy-only` | 只在本机生成了选中的文件副本，尚未上传 |
| `preview-only` | 仅预览。逐项检查文件、敏感内容和授权范围 |
| `review-needed` | 退出码 3。核对提交、变更、提示和指纹，不能自动放行 |
| `matched` | 当前内容与已复核指纹匹配。写入远端前仍需核实权限和目标分支 |
| `blocked` | 停止发布，在本地处理问题后重新检查 |

## 安全说明

- 自动扫描不会替你删除敏感信息。任何独立副本在人工核对前都可能仍含私人内容。配置文件、禁发词、草稿和报告要放在项目及发布目录之外。
- 首次公开敏感项目时，使用 `--require-scanner` 强制执行目录扫描，另查 Git 历史、二进制、截图和元数据。合并历史、子模块和 Git LFS 需要专项核验。
- 一批连续提交可用 `--linear` 一次核对，要求 Gitleaks。已在中途删除的文件、早期提交说明也在检查范围。再次同步仍核对每个文件的摘要，仅复用同一基线、相同路径和内容的内置检查。可用 `--full` 强制重查。
- 附件单独检查。APK 的资源短名只差大小写时，须提供可信 Android SDK Build Tools 及 Java，验证签名和资源表。普通压缩包的大小写冲突仍然阻止发布。
- 本地记录只用于比对。向远端写入后，须从 GitHub 读回实际结果，再登记发布记录。
- 反馈问题时只附最小虚构示例和脱敏后的错误。请勿在公开讨论里粘贴令牌、私人文件名、真实数据或完整扫描报告。

[更新日志](docs/CHANGELOG.md) · [MIT 许可证](LICENSE)
