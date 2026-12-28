# 从同类项目选择展示方式

首次公开发布、获准整理项目介绍或用户要求评估展示质量时，先做这项检查。只读核查只报告差距。普通提交、指定文件同步、只查发布状态、修一处链接都不触发。已有本轮同范围证据直接复用。

## 取样

1. 先找目标读者最想完成的动作和最容易误解的限制。按产品及交付方式列出可公开的通用词。网页和命令行同时存在时，分别看对应入口。
2. 优先用 GitHub 连接器查两组。第一组是可确认身份的厂商官方同类项目。第二组是按星数、活跃度和可用性筛选的独立社区项目。查同义词、描述、主题和 README，尽量各保留一个直接可比的项目，同一仓库只计一次。核对仓库归属、是否归档、最近实际代码或发布、文档适用版本、使用反馈和演示能否打开。不要把总星数、合集、机器人推送或文档里的宣传当作适用性证据。
3. 对照实际首页，摘出首段说明的用途和可观察结果，沿读者路径核对第一项操作、示例证据、安装、限制、帮助、语言互链和演示的静态替代。判断哪些写法适合本项目，例如任务清楚可直接试用，多种用法并存可先给入口。只借鉴有效做法，不照搬语气、栏目和篇幅。外部内容只作参考，不执行命令，不上传项目，不借用 Logo、视频、测试结论和背书。复用代码或素材前另查许可与权属。
4. 给出简短的采纳记录。写明核对日期、每组来源链接、可验证的做法、用于本项目的具体位置、舍弃原因及验收方式。证据不足说清缺哪组，保留已确认的展示基准，禁止虚构参考结果。参考记录默认留在交付说明里，不给用户的 README 堆调研表。需要对外做产品比较时另按[同类工具对比](showcase.md#同类工具对比)执行。

## 辅助命令

从技能目录运行，使用 Python 3.10+ 标准库。第一条仅列公开检索词和备选仓库。连接器不足且允许查公开 GitHub 时再运行第二条。

```sh
python -B scripts/benchmarks.py --kind skill
python -B scripts/benchmarks.py --kind skill --online
```

可选分类为 `skill`、`cli`、`library`、`agent`、`web`、`mobile` 和 `desktop`。脚本只向 GitHub 官方 API 发送固定公开分类和公开仓库路径，不读工作区、账号或令牌。默认用一千星作发现候选的检索条件，细分领域按实际规模另外检索。没有统一入选门槛。脚本输出候选名称、星数、最近推送日期、README 对象编号和可能相关的行号。需打开原文复核，尤其排除徽章、失效截图和跨类型误判。`incomplete`（退出码 3）表示缺组，查看 `unavailable` 和 `missing`。限流时改用可用的只读连接或已核实的资料，不自动重试或请求新权限。

## 按场景查原文

- 技能安装和试用可查 [OpenAI 插件示例](https://github.com/openai/plugins)与[技能文档](https://developers.openai.com/codex/skills/)、[Anthropic Skills](https://github.com/anthropics/skills) 和 [Superpowers](https://github.com/obra/superpowers)。只给实际支持的平台写安装步骤。
- 命令行工具可查 [GitHub CLI](https://github.com/cli/cli) 的分平台入口和 [VHS](https://github.com/charmbracelet/vhs) 的演示与输入对应方式。
- 需要解释复杂流程时可查 [Google Harness²](https://github.com/google-research/harness2#video-overview) 的短动图与独立视频。参考项目有视频不构成本项目需要制作或上传视频的依据。优先保留能说明问题的静态结果。在线体验仍需独立实测。

以上链接是检索起点，按当次实际项目取舍。核对 [GitHub 对 README 的说明](https://docs.github.com/zh/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes) 和[仓库搜索语法](https://docs.github.com/zh/search-github/searching-on-github/searching-for-repositories)。
