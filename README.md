<p align="center"><img src="docs/logo.svg" alt="" width="68"></p>

<h1 align="center">GitHub 项目发布</h1>

<p align="center">想公开项目，又怕把私有文件一起传上去？用 Codex 先在本地核对要分享的内容，发布后再检查访客能看到什么。</p>

<p align="center">
  <a href="#安装到-codex"><img alt="Codex Skill" src="https://img.shields.io/badge/Codex-Skill-156f68"></a>
  <a href="skills/github-publish/references/local.md"><img alt="Python 3.10+" src="https://img.shields.io/badge/Python-3.10%2B-24649b"></a>
  <a href="skills/github-publish/references/github.md"><img alt="Git" src="https://img.shields.io/badge/Git-required-91452c"></a>
  <a href="LICENSE"><img alt="MIT License" src="https://img.shields.io/badge/license-MIT-555c82"></a>
</p>

<p align="center"><strong>简体中文</strong> · <a href="README.en.md">English</a></p>

<p align="center"><strong><a href="#安装到-codex">安装</a></strong> · <a href="#本地预览">本地预览</a> · <a href="#首页需要什么演示">演示素材</a> · <a href="skills/github-publish/SKILL.md">发布流程</a> · <a href="https://github.com/iamh90/github-publish-skill/issues">反馈</a></p>

## 可以帮你做什么

- **从私人项目里选出能公开的部分。** 按清单生成独立副本，保留原项目，不带入私人提交历史。上传前先看敏感信息检查结果。
- **让访客看懂项目为什么值得用。** 先讲清最有用的地方，再用常见任务展示实际效果。每种语言都保留影响试用的条件。
- **核对实际发布结果。** 对照远端分支检查差异，按授权同步后回读文件。发布新版本时，另外核验下载入口。

## 本地预览

**想分享照片改名工具，又怕把原图一起传上去？** 假设说明 `README.md` 、脚本 `rename.py` 、原图目录 `photos/` 和本地配置 `.env` 都在一个项目里。先试试只选说明文件。[安装技能](#安装到-codex)后，在有 README.md 的项目里向 Codex 提出下面的请求。

> 用 $github-publish 在本地预览当前项目，只选 README.md。列出准备上传的文件和风险，不要建仓或上传。

[查看本地预览的步骤图](docs/preview.svg)

导出结果（ `local-copy-only` ）应当只有 `README.md` 这 1 个文件。没有指定提交基线时，检查结果为仅预览（ `preview-only` ）。这两步都不会上传文件。

准备把脚本也分享出去时，把清单改为 `README.md` 和 `rename.py` ，在新目录再预览一次。核对这两个文件的内容，确认副本中没有 `photos/` 和 `.env` ，再决定是否发布。

**已有公开仓库**　也可以只核对访客看到的内容。

> 用 $github-publish 只读检查当前项目的 GitHub 首页。核对安装说明、最新发行版和下载链接，列出与公开源码不一致的地方，不做修改。

## 什么时候需要发布技能

**只同步已经审核的提交，直接用 Git 更省事。** 第一次公开私人项目中的部分文件时，可以让 Codex 帮你整理、检查和发布。

| 直接用 Git | Git + [发布技能](skills/github-publish/SKILL.md) |
| --- | --- |
| 建新仓库，逐项暂存文件 | 按清单导出文件，不带入原提交历史 |
| 查看[暂存差异](https://git-scm.com/docs/git-diff/zh_HANS-CN)，可另配扫描器 | 用内置规则检查敏感内容，Gitleaks 可用时自动运行 |
| 自行编写和翻译 README | 默认起草中英文说明，核对示例和链接 |
| 指定提交和分支后[推送](https://git-scm.com/docs/git-push/zh_HANS-CN) | 复查内容与已审版本是否一致，获授权后推送 |
| 比对[远端提交](https://git-scm.com/docs/git-ls-remote/zh_HANS-CN)，查看首页 | 核对提交、文件和首页，确认后登记 |

已有 [Git 钩子](https://git-scm.com/book/zh/v2/自定义-Git-Git-钩子)或自动化流程时，部分检查可能已经覆盖。两种方式都需要你判断哪些内容可以公开。

## 安装到 Codex

先阅读 [技能说明](skills/github-publish/SKILL.md) 和 [本地检查方法](skills/github-publish/references/local.md)。在提供 [技能安装器](https://developers.openai.com/codex/skills/) 的 Codex 中输入

```text
$skill-installer 请从 https://github.com/iamh90/github-publish-skill/tree/main/skills/github-publish 安装这个技能。
```

也可以将 [github-publish 文件夹](skills/github-publish) 整个复制到宿主的技能目录，保留同名目录和其中的许可证。已有同名技能时先核对差异。重启 Codex 后用 `$github-publish` 调用。

脚本使用 Python 3.10 或更高版本和 Git。建议从 [Gitleaks 官方发行页](https://github.com/gitleaks/gitleaks/releases/tag/v8.30.1) 获取可信的扫描工具，并确保能从 PATH 找到它。仓库不包含扫描器或 GitHub 登录凭据。

## 选择操作范围

| 你想做什么 | 技能会核对什么 |
| --- | --- |
| [检查已有仓库](skills/github-publish/references/github.md) | 账号和可见性、默认分支、公开提交、标签、发行版、附件与自动化 |
| [准备首次公开](skills/github-publish/references/local.md) | 仅复制清单内的文件，在独立目录检查内容与提交，不带入原 Git 历史 |
| [同步改动](skills/github-publish/references/github.md) | 核对实际分支与改动，复用已审文件的检查结果，提醒误删和远端冲突 |
| [整理项目首页](skills/github-publish/references/showcase.md) | 默认提供中英文说明，按需增加其他语言。核对安装步骤、素材与链接 |
| [发布版本](skills/github-publish/references/release.md) | 检查版本、发行说明、标签对应的提交和附件摘要，发布后复核下载物 |

发布检查和演示制作在本地运行。参考项目检索仅在允许时读取公开资料。实际创建仓库、推送或发版需要单独授权，由有权限的 GitHub 连接或 Git 完成。

### 谁来制作发布内容

图标设计、视频制作、截图、文案优化和翻译都由当前智能体按需处理。它会从当前会话能用的[专业技能](skills/github-publish/references/showcase.md#选择专业技能)里逐项选用，没有合适的就自己完成。你可以指定某一步由智能体直接做，无需另外安装技能。

例如，翻译技能负责英文说明，当前智能体核对示例中的文件名、链接和“不上传”这一限制。只要求检查时不会制作素材，也不会因为发现某个技能就付费、外发文件或上传结果。

### 项目首页怎么排

首次公开发布或整理首页时，按项目类型查阅[厂商官方和高星社区项目](skills/github-publish/references/benchmarks.md)。核实同类产品如何展示安装、第一次使用和限制，说明采纳了哪些做法。日常文件同步保持原样。

按[首页写作指引](skills/github-publish/references/showcase.md#仓库首页)，**先讲清核心卖点，再降低阅读成本。** 读者在看案例前就能知道项目解决谁的难题、有什么好处、为什么可信。用[常见任务](skills/github-publish/references/showcase.md#选择案例)证明效果，比如只分享说明文件，原图留在本机。先给结果，再给复现步骤。能同样证明效果时，选更短的例子。演示用虚构数据，避开私人经历和内部业务。发布前[逐个语言核对](skills/github-publish/references/showcase.md#读者检查)卖点、条件和演示是否符合实际版本。

**发布前自动复查首页。** 比如一份译文把预期输出藏在折叠区里，或删掉配图却忘了改引用，[本地检查](skills/github-publish/references/local.md#首页自动回归检查)发现后会拦住有问题的提交。换了说法、拿不准是否漏译时，由智能体对照原文和实际页面复核。必要条件和风险放在操作前，预期结果和核对方法紧跟命令。可以[折叠可选的长日志](skills/github-publish/references/showcase.md#哪些内容可以折叠)。

首次发布项目或整理首页时，助手会沿用已有的[项目图标](skills/github-publish/references/showcase.md#项目图标)。缺图或你要求重绘时，按项目核心功能设计并在后台定稿。没有合适的图标技能时，当前智能体会直接编写 SVG 矢量代码。各语言共用一枚，无需逐稿确认。只检查时仅报告缺项，只预览时保留在本地。

首次公开发布或整理首页时，适合在浏览器中试用的项目默认在各语言首页提供[在线体验入口](skills/github-publish/references/showcase.md#在线体验)。先以访客身份试用，再放链接。新建或部署体验站需要相应授权。

整理首页时，可以按需加入[同类工具对比](skills/github-publish/references/showcase.md#同类工具对比)，说明各自适合什么场景。日常同步不会自动添加。

### 首页需要什么演示

技能会按项目[选择展示方式](skills/github-publish/references/showcase.md#选择展示方式)。**拿掉这项素材，访客会更难理解或验证产品最有用的地方吗？** 只多了版本编号的报告截图可以省去。要看手机和电脑的布局差异，用一张对照图。要看拖动时两屏如何联动，用短动图。需要暂停核对多步操作时，再选视频。已有内容也会复查，保留必要的替代文字、命令和风险提示。

可以只要建议，也可以让技能选好后[在本地制作](skills/github-publish/references/demo.md)。制作和上传分别授权，更新仓库、整理首页或发版都不会自动附带演示素材。

**没有视频编码器也能做什么？** 网页截图和 WebP 动图由浏览器直接生成。制作 MP4 视频才需要 FFmpeg 和 FFprobe。脚本找不到这两个工具时会提示缺少的依赖，可以先用静态图或动图。

## 常用请求

> 用 $github-publish 为 README 比较本项目和常用替代工具。用同一个任务说明各自适合谁，附上依据，只给我看草稿。

> 用 $github-publish 把这次修改同步到已有仓库，按实际用途分组提交，不发新版。

> 用 $github-publish 整理各语言的项目介绍。挑一个新用户能照着做的例子，写清操作和预期结果，先在本地给我看。

首次发布或整理介绍时，默认准备简体中文和英文，保留已有语言及入口。新配置可重复使用 `--language` 指定其他语言。翻译按目标语言分别处理。脚本记录语言选择并检查现有说明，不自动增删译文。仅同步指定文件时保留其他文档。

## 验证脚本

可用[技能选择用例](skills/github-publish/tests/skill-selection.md)检查当前智能体怎样分工。以下脚本测试单独验证本地工具。

在仓库根目录运行。系统将 Python 3 命名为 `python3` 时，替换命令中的 `python`。

```sh
python -B skills/github-publish/scripts/publish.py --help
python -B -m unittest discover -s skills/github-publish/tests -v
```

设置 `DEMO_WEB_TEST=1` 并准备 Node.js、Playwright 与 Chromium 可单独测试截图和动图。视频用例还需 Pillow、字幕字体、FFmpeg 和 FFprobe，将 `DEMO_FFMPEG` 设为可信 FFmpeg 绝对路径。缺少相应环境时检查跳过项。

发布脚本帮助页列出 `init`、`export`、`check`、`record` 四个命令。测试使用虚构内容、临时目录和本地 Git 仓库，不向 GitHub 推送。运行环境需要允许创建硬链接和本地 Git 传输。

| 检查结果 | 下一步 |
| --- | --- |
| `preview-only` | 仅预览。逐项检查文件、敏感内容和授权范围 |
| `review-needed` | 退出码 3。核对提交、变更、提示和指纹，不能自动放行 |
| `matched` | 当前内容与已复核指纹匹配。写入远端前仍需核实权限和目标分支 |
| `blocked` | 停止发布，在本地处理问题后重新检查 |

## 安全边界

- 自动扫描不会替你删除敏感信息。任何独立副本在人工核对前都可能仍含私人内容。配置文件、禁发词、草稿和报告要放在项目及发布目录之外。
- 首次公开敏感项目时，使用 `--require-scanner` 强制执行目录扫描，另查 Git 历史、二进制、截图和元数据。合并历史、子模块和 Git LFS 需要专项核验。
- 一批连续提交可用 `--linear` 一次核对，要求 Gitleaks。已在中途删除的文件、早期提交说明也在检查范围。再次同步仍核对每个文件的摘要，仅复用同一基线、相同路径和内容的内置检查。可用 `--full` 强制重查。
- 附件单独检查。APK 的资源短名只差大小写时，须提供可信 Android SDK Build Tools 及 Java，验证签名和资源表。普通压缩包的大小写冲突仍然阻止发布。
- 本地记录只用于比对。向远端写入后，须从 GitHub 读回实际结果，再登记发布记录。
- 反馈问题时只附最小虚构示例和脱敏后的错误。请勿在公开讨论里粘贴令牌、私人文件名、真实数据或完整扫描报告。

[更新日志](docs/CHANGELOG.md) · [MIT 许可证](LICENSE)
