# 公开项目的版本和发行说明

## 先识别已有习惯

- 查看版本清单、现有标签、GitHub Releases、贡献指南、更新日志、打包配置及工作流。分清产品版本、构建号、包版本和单独组件版本。用提交指向和内容核对，不能拿日期、标签名或最新日志代替发行证据。
- 已用日历版本、组件独立版本、Changesets、Release Please、semantic-release 或自己的模板，就沿用项目已有约定与唯一负责发版的工具。已有自动流程时在对应步骤接入并跟踪结果，避免二次建标签或发包。不要为一次发布改写历史、引入新服务、强制提交前缀或迁移日志。
- 没有约定时，先找用户指定的版本。没有依据时给出建议并标为待定，不自行宣布正式稳定版。个人开发记录不直接对外发布。首次公开不追溯虚构早期版本。
- 仅上传源码、润色介绍或替换展示素材，保持原标签和版本。若需要发布文档包等独立交付物，按该项目的规则处理。

## 没有既定约定时的建议

1. 有明确公共 API 或兼容性承诺时参考 [语义化版本 2.0.0](https://semver.org/lang/zh-CN/)。稳定版不兼容变更升主版本，兼容新功能或标记弃用升次版本，兼容修复升修订号。应用还要说明文件格式、备份、数据迁移、命令行和最低平台变化。不要按改动大小猜测兼容性。初始开发的 0.x 单独判断。测试版用明确后缀并标记预发布，不抢占稳定版。
2. 新建日志参考 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/)，保留未发布区，已发版本按新到旧排列，用实际发行日期 YYYY-MM-DD。按需采用 Added（新增）、Changed（变更）、Deprecated（弃用）、Removed（移除）、Fixed（修复）、Security（安全），不写空组。发行说明沿用项目明确约定，否则默认提供简体中文和英文，按需增加其他语言。多语言共用同一标签、附件和校验值，不重复发版。同一天允许多个不同版本，不用日历决定增幅。已有其他格式不强改。
3. 比较同一发布线的上一标签和审核提交。对照合并记录、实际差异、测试与公开日志，收录影响使用者的变化，补上升级前提、破坏性变更、迁移、兼容性、已知限制及下载说明。提交和 PR 标题可能泄露私人信息，只作线索。可用 [GitHub 自动生成说明](https://docs.github.com/zh/repositories/releasing-projects-on-github/automatically-generated-release-notes) 起草，公开前复核，不在未审内容上直接自动发布。
4. 移动端按平台规则核对显示版本与单调增长的内部构建号。只承诺实际测试的系统和架构。安装包使用经授权的签名流程。签名私钥、凭据、调试包、真实数据和调试映射不随附。不以源码归档冒充可安装包。

## 从已有日志取材

仅在已有 Markdown 日志的二级标题明确标识版本时，可用以下命令把单个版本提取到独立私有目录。示例使用通用占位符。标签可为实际标签或 `Unreleased` 。脚本不改变版本或日期。段落缺失、重复、为空或来源不清时对照真实变更人工整理，不能拿相似版本凑数。

```sh
python -B SKILL/scripts/notes.py --log CHANGELOG.md --tag TAG --out PRIVATE/draft.md
```

原文可能含内部信息、相对链接和脚注。核实后只保留可公开的说明，用本地检查的 `--text` 绑定最终文案。没有现有日志时不为提取而造一份日志。

## 实际发行

- 核实账号、分支保护、标签规则、已有草稿、同名发布、不可变设置以及标签推送触发的任务。先验证标签合法并确认其解引用后的提交。已存在且一致就复用。同名不同内容暂停，不移动标签，不强推，不删后重建。可复用的草稿逐项对比。已正式发布的内容有误时优先新版本。
- 面向多包工程，明确目标包、发行线、版本文件与基线，锁定标签或提交后在干净副本构建。附件单独放置，核对名称、平台、实际大小、SHA-256、包内内容、签名与启动。构建产物、发行文案和标签注释都要审核。确认本地与 CI 只有一个发行者。
- 无现有自动化且已授权时，用官方连接器、[GitHub CLI](https://cli.github.com/manual/gh_release_create) 或官方 API。仅对确认过的提交创建项目规定的标签，推送该标签前再核对触发效果。优先先创建草稿并核实所有附件和说明，核准后发布。先看本地预览的请求不建远端草稿。
- CLI 示例使用已存在、已验证并推到远端的标签。下列大写参数要替换成实际值，文件路径逐项传入，不用通配符。预发布创建时增加 `--prerelease --latest=false` ，历史维护版本不要无意改成最新版。

```sh
gh release create TAG --repo OWNER/REPO --verify-tag --draft --title TITLE --notes-file NOTES FILE1 FILE2
gh release view TAG --repo OWNER/REPO --json tagName,isDraft,isPrerelease,url,assets
```

附件可省略。仅在符合本次发布意图、草稿无差异且无自动化接管时，使用 `gh release edit TAG --repo OWNER/REPO --draft=false` 。如启用了不可变发行，发布前完成全部附件检查。草稿上传也会发送数据。

## 验收与恢复

- 读回发行状态、预发布标记、标签实际提交、下载入口。分别测试稳定版和当前发布页，不能用 latest 代替指定标签。下载用户实际拿到的附件，逐项比对 SHA-256 和清单并做适用的安装或启动验证。GitHub 自动生成的源码压缩包按解压后的提交内容核对。
- 构建、推送、标签、发行、附件分别报告。已上传源码但草稿或附件失败时，保留已核实的结果，只恢复缺失阶段。禁止默默覆盖已公开附件。若发现敏感内容已泄露，停止扩散，隐去值，说明影响与撤销/轮换建议，历史清理、撤销或删除须在获准范围内执行。
- 参考 [GitHub 发行版](https://docs.github.com/zh/repositories/releasing-projects-on-github/about-releases)、[管理发行版](https://docs.github.com/zh/repositories/releasing-projects-on-github/managing-releases-in-a-repository) 和 [源码存档](https://docs.github.com/zh/repositories/working-with-files/using-files/downloading-source-code-archives)。
