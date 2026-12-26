# GitHub 项目发布 · github-publish

简体中文 · [English](README.en.md)

一个 Codex 技能，帮你检查待公开的文件、同步变更，并验证 GitHub 上的实际结果。日常更新沿用现有仓库和发布副本。体验站和正式发版按需处理。

**第一次用，建议先试一句话**

> 请用 $github-publish 只在本地预览本项目。只选 README.md 和我指定的源文件，列出要上传的文件、排除项和需要我核实的风险。不要创建仓库或上传任何内容。

本地预览会生成独立副本。只想先看已有仓库的情况时，可以说「只读检查 GitHub 上的发布情况，核对源码、版本和下载入口，不改任何内容」。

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

如果产品有图形界面，技能会检查 README 中的截图。缺图或旧图与当前界面不符时，会[建议展示哪些页面](skills/github-publish/references/showcase.md#截图建议)，并说明理由。未经授权不会截图或上传，也不会因此暂停同步。

Python 脚本只处理本地文件和 Git 对象。实际创建仓库、推送或发版需要单独授权，由有权限的 GitHub 连接或 Git 完成。

## 常用请求

> 用 $github-publish 把这次修改同步到已有仓库，按实际用途分组提交，不发新版。

> 用 $github-publish 整理项目介绍。在中文、英文基础上增加韩文，先在本地给我看。

首次发布或整理介绍时，默认准备简体中文和英文，保留已有语言及入口。新配置可用 `--language ko` 等参数增加语言。翻译由 Codex 处理，脚本只记录选择。仅同步指定文件不会改写其他文档。

## 验证脚本

在仓库根目录运行。系统将 Python 3 命名为 `python3` 时，替换命令中的 `python`。

```sh
python -B skills/github-publish/scripts/publish.py --help
python -B -m unittest discover -s skills/github-publish/tests -v
```

帮助页列出 `init`、`export`、`check`、`record` 四个命令。测试使用虚构内容、临时目录和本地 Git 仓库，不向 GitHub 推送。运行环境需要允许创建硬链接和本地 Git 传输。

例如，按[本地核对步骤](skills/github-publish/references/local.md)只导出一个 README.md 时，导出结果包含 `"files": 1` 和 `"result": "local-copy-only"`。不给检查命令传入提交基线时，结果是 `preview-only`。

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

本项目采用 [MIT 许可证](LICENSE)。
