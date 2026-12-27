<p align="center"><img src="docs/logo.svg" alt="" width="68"></p>

<h1 align="center">GitHub 项目发布</h1>

<p align="center">用 Codex 在本地检查待上传的文件，确认发布范围后同步到 GitHub，再逐项核对。</p>

<p align="center">
  <a href="#安装到-codex"><img alt="Codex Skill" src="https://img.shields.io/badge/Codex-Skill-156f68"></a>
  <a href="skills/github-publish/references/local.md"><img alt="Python 3.10+" src="https://img.shields.io/badge/Python-3.10%2B-24649b"></a>
  <a href="skills/github-publish/references/github.md"><img alt="Git" src="https://img.shields.io/badge/Git-required-91452c"></a>
  <a href="LICENSE"><img alt="MIT License" src="https://img.shields.io/badge/license-MIT-555c82"></a>
</p>

<p align="center"><strong>简体中文</strong> · <a href="README.en.md">English</a></p>

<p align="center"><strong><a href="#安装到-codex">安装技能</a></strong> · <a href="#本地预览">本地预览</a> · <a href="skills/github-publish/SKILL.md">查看发布流程</a> · <a href="https://github.com/iamh90/github-publish-skill/issues">反馈问题</a></p>

[![实测演示。拦截 .env，移除后只导出 README.md，最后完成本地预览。](docs/demo.webp)](docs/demo.mp4?raw=1)

<p align="center"><a href="docs/demo.mp4?raw=1">下载 14 秒演示视频（MP4）</a> · <a href="docs/preview.svg">查看静态流程图</a> · <a href="#制作演示视频">制作自己的演示</a></p>

<p align="center">视频用虚构文件重放脚本的实际结果，省略了命令参数。全程在本地完成，没有上传示例文件。</p>

## 本地预览

安装后，在 Codex 中试试这句话。

> 用 $github-publish 在本地预览当前项目，只选 README.md。列出准备上传的文件和风险，不要建仓或上传。

在只选中一份 README.md 的示例里，导出结果为 `local-copy-only`，文件数为 1。接着运行不带提交基线的检查，结果为 `preview-only`。这两个结果都只描述本地操作，仍需核对实际内容和授权范围。

如果只想看线上现状，可以说「只读检查 GitHub 上的发布情况，核对源码、版本和下载入口，不改任何内容」。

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

先阅读 [技能说明](skills/github-publish/SKILL.md) 和 [本地检查方法](skills/github-publish/references/local.md)。在提供 [技能安装器](https://github.com/openai/skills/blob/main/skills/.system/skill-installer/SKILL.md) 的 Codex 中输入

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

发布检查和视频生成在本地运行。参考项目检索仅在允许时读取公开资料。实际创建仓库、推送或发版需要单独授权，由有权限的 GitHub 连接或 Git 完成。

### 项目首页怎么排

首次公开发布或整理首页时，按项目类型查阅[厂商官方和高星社区项目](skills/github-publish/references/benchmarks.md)。核实同类产品如何展示安装、第一次使用和限制，说明采纳了哪些做法。日常文件同步保持原样。

默认参考[多端尺寸预览](https://github.com/iamh90/device-preview/blob/main/README.zh-CN.md)的[展示顺序](skills/github-publish/references/showcase.md#仓库首页)。先用项目标识、一句用途和可核实的徽章介绍产品，再放语言切换、下载或安装入口和实际示例。

首次公开发布或整理首页时，适合在浏览器中试用的项目默认在各语言首页提供[在线体验入口](skills/github-publish/references/showcase.md#在线体验)。先以访客身份试用，再放链接。新建或部署体验站需要相应授权。

有界面的产品优先建议短演示和可放大的静态截图。截图缺失或过时时，会[建议具体页面](skills/github-publish/references/showcase.md#截图建议)并说明理由。未经授权不会截图或上传，提醒也不会阻塞同步。技能和命令行工具则展示可以照做的输入和结果。

整理首页时，可以按需加入[同类工具对比](skills/github-publish/references/showcase.md#同类工具对比)，说明各自适合什么场景。日常同步不会自动添加。

## 制作演示视频

> 用 $github-publish 为这个项目制作一段演示。挑选最能说明用途的操作，用虚构数据录制，生成字幕、动图、封面和 MP4。先本地验片，不上传。

支持自动操作独立离线网页，也可以剪辑已审的 MP4、WebM、截图和真实终端输出。网页录制会核对每步的预期结果。视频为无声 H.264，原始素材和审核记录留在本地。详见[分镜、剪辑与验片](skills/github-publish/references/demo.md)。

只在制作视频时需要 Pillow、支持 libx264 的 FFmpeg、同目录的 FFprobe 和合适的字体。网页实录另需 Node.js、Playwright 和 Chromium。在仓库根目录运行以下命令可复现上面的演示。将 PRIVATE 替换为项目之外已有的私有目录，preview 应为新目录。

```sh
python -B skills/github-publish/scripts/demo.py sample --out PRIVATE/preview
python -B skills/github-publish/scripts/demo.py verify --out PRIVATE/preview
```

技术检查通过后，仍要核查画面、字幕和公开范围。整理首页时可按授权加入动图、视频链接、静态图和文字说明。

## 常用请求

> 用 $github-publish 为 README 比较本项目和常用替代工具。用同一个任务说明各自适合谁，附上依据，只给我看草稿。

> 用 $github-publish 把这次修改同步到已有仓库，按实际用途分组提交，不发新版。

> 用 $github-publish 整理项目介绍。在中文、英文基础上增加韩文，先在本地给我看。

首次发布或整理介绍时，默认准备简体中文和英文，保留已有语言及入口。新配置可用 `--language ko` 等参数增加语言。翻译由 Codex 处理，脚本只记录选择。仅同步指定文件时保留其他文档。

## 验证脚本

在仓库根目录运行。系统将 Python 3 命名为 `python3` 时，替换命令中的 `python`。

```sh
python -B skills/github-publish/scripts/publish.py --help
python -B -m unittest discover -s skills/github-publish/tests -v
```

指定环境变量 `DEMO_FFMPEG` 为可信编码器绝对路径，再设置 `DEMO_WEB_TEST=1` 可运行可选的视频和网页用例。缺少相应环境时会列出跳过项，不能视为完整通过。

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
