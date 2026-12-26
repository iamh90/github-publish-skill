# 本地副本与提交核验

## 工具边界

使用 Python 3.10+ 标准库和 Git。优先复用可信的宿主 Python。工作目录选在可信位置，避免把待审核项目加入 PATH 或 PYTHONPATH。下文 SKILL 代表本技能目录，PRIVATE 是原项目、发布副本、云同步及共享目录之外的私有工作位置。大写参数是占位符，替换为已确认的值，路径有空格时分别加引号。脚本不执行 GitHub 写入，不读取账号令牌，不替你判断授权。

`scripts/publish.py` 的输出只供本地审核，文件名也可能涉及隐私。仅向用户报告必要的、已脱敏的结论。命令返回 0 时核对 result。返回 3 表示等待内容复核，2 或任何其他异常均需阻止发布并诊断。预览结果、检查指纹、本地配置都不等于发布授权或远端证据。

## 1. 复用本地配置

优先读取本项目已有私有配置，核对源目录、仓库和发布范围。按用户的私有存储约定维护，一仓一份。没有现成位置时可在本机用户私有数据目录按仓库归类，别放在技能包、原仓库、发布目录、公共文档或项目备份中。只读检查不创建配置。

```sh
python -B SKILL/scripts/publish.py init --state PRIVATE/project.json --source SOURCE --repo OWNER/REPO --visibility public --scope source
```

- `public` 与 `private` 必须依据用户选择。`source` 表示公开范围包含源码或私有协作源码。`product` 仅在独立展示仓库提交已审文档与图片视频，二进制另作附件。可见性与使用许可分别核实。
- 填写 `include` 和 `exclude` ，值为相对原项目的文件或目录数组，路径用正斜线，不接受通配符、根目录及重叠选择。初始 include 为空，避免意外全选。目录会递归带入新增文件，包括隐藏文件，优先选择具体路径。不自动信任 .gitignore。product 只列单个文件。原项目没有可直接公开材料时，在独立空目录新写介绍，跳过 export。
- `languages` 、`license` 、`presentation` 和 `release` 只记录该项目已确定的语言、许可、展示风格、有效入口、构建和发版习惯。禁止记录口令、凭据、客户内容、持久授权或可自动执行的任意命令。下次根据真实状态重新核实。`last` 和 `last_release` 由核实后的 record 维护，只有可信本地主体可写配置。
- 首次接管已有仓库时先读真实基线，不把未知情况当首次建仓。配置丢失可从已核实的公开 HEAD 重新核对。不要用手工伪造的历史记录跳过检查。配置读写冲突时先重读，不并发改同一份。

## 2. 选择和预览

```sh
python -B SKILL/scripts/publish.py export --state PRIVATE/project.json --tree NEW_DIRECTORY
python -B SKILL/scripts/publish.py check --state PRIVATE/project.json --tree NEW_DIRECTORY
```

export 只创建不存在的目标，拒绝越界、重解析点、硬链接、特殊文件及明显私密文件。失败时视为不完整，不能把残留当成可用副本。它不自动删除或改写用户内容。副本尚未脱敏，只能存本地。续发时从该副本按差异带入远端基线的独立检出，不能把它作为整树覆盖指令。

check 未给 `--base` 只做 preview-only。无 Git 的展示稿也可查。对生成素材、真实姓名、账号、交易组合、路径、调试输出、隐藏备注、导出件、测试夹具和版权逐项审核。在隔离树中以合成数据替换真实数据，保留正常运行能力。不能只打码单个字段或把密钥改几个字符。切勿用在线工具扫描未公开内容。

可组合使用以下参数，复核、发给远端前和本地登记时保持一致。

| 参数 | 作用 |
|---|---|
| `--terms PRIVATE/terms.txt` | 可选本地禁发短语，每行一个字面量，不区分大小写。使用已有受保护清单或仅限本次的临时文件，避免直接把私人信息写入命令、日志和状态。 |
| `--assets ASSETS` | 核对单独目录内本次确实要发的平铺附件，记录各文件的 SHA-256。不要混入日志和未发布包。 |
| `--tag TAG` | 绑定实际发行标签，需配合提交基线。不是发版指令。 |
| `--text PRIVATE/draft.md` | 核对最终文案并记摘要。多处文案合并成带位置说明的审核稿，逐项核实真实发送内容。 |
| `--require-scanner` | Gitleaks 缺失时也拦截。可用时默认以自带规则、脱敏输出扫描目录，不采用项目提供的忽略规则。 |

内置扫描只识别部分凭据、个人信息线索与文件名。单文件超过 8 MiB、非 UTF-8、含零字节、图片、嵌套归档等不能靠它判断。常见 ZIP、APK、JAR 等会额外检查条目名和可读小文件，最多 1 万个条目、128 MiB 解压检查量。其余情况需独立检查包清单、内容、元数据及大文件，未能判断的不能上传。保留已审原始文件，确认链接、LFS、子模块等特殊对象的真实去向。内置流程拒绝不支持的对象，不能靠忽略检查通过。

对可能含私人或生产数据的项目、敏感历史首次公开等，必须有专用扫描。优先使用可信的 [Gitleaks](https://github.com/gitleaks/gitleaks) 8.30.1 或支持同等参数的版本并启用 `--require-scanner` 。也可在项目已有等效工具下独立完成并如实记录差异。未安装时按宿主规则选可信版本及核验摘要，不默默安装或降级。脚本只对目录调用它，Git 历史另查。缺少必要工具、扫描异常、二进制未知或存在未解决的命中时，报告具体缺口，不得把“复核”当作跳过按钮。

在 Windows 下，安装于 `CODEX_HOME/skills/github-publish` 时可使用宿主私有的 `CODEX_HOME/../tools/github-publish/gitleaks.exe` 。只认已核实的官方 Windows x64 8.30.1 文件摘要，不符即停。其他情况从可信 PATH 寻找 Gitleaks。不把本机二进制打入可分享技能目录，不修改系统 PATH。配置目录外的运行依赖换机要另验。

## 3. 在对外写入前绑定提交

先按 [核查与传输](github.md) 在单独仓库准备一个本地提交，确保提交者身份、提交说明、存在的签名和外发文本可公开。适用场景为新根提交、目标分支头的一个直接子提交，或复用已确认的目标头。BASE 是本次从目标分支核实的完整提交号，新建无历史仓库才用 `new` 。使用与已审提交字节相同的干净检出，转换换行时先核查实际 blob，不改全局 Git 配置。

```sh
python -B SKILL/scripts/publish.py check --state PRIVATE/project.json --tree CANDIDATE --base BASE
python -B SKILL/scripts/publish.py check --state PRIVATE/project.json --tree CANDIDATE --base BASE --reviewed FINGERPRINT
```

1. 首次返回 review-needed 及指纹。看全量路径和相对上次记录的 delta，也对照真实远端差异。首次没有记录会列为全新增。特别检查移除项、未跟踪项、基线变化及 review 里的全部项目。改过的内容重新提交、扫描和复验。
2. 在已完成人工判断、解决所有问题、明确用户授权和目标后才可传入该次指纹。禁止把第一次输出自动串给第二次调用。只有 matched 才表示本地复查一致。脚本不证明不存在隐私问题，不验证授权，不锁住远端。不得边检查边改副本。
3. 再核实远端身份、分支与 BASE，发布精确审核 SHA，附件按审核哈希核对。重复执行先查目标是否已存在。协议、仓库身份、可见性、内容或工作流改变时回到对应步骤。

## 4. 远端确认后登记

从真实连接器或官方接口独立读取仓库、可见性、目标分支和已解析的标签目标，核实下载物。不要把预期值当成实测值。记录命令只比较调用方提供的证据，不能探测远端。

```sh
python -B SKILL/scripts/publish.py record --state PRIVATE/project.json --tree CANDIDATE --base BASE --reviewed FINGERPRINT --observed-repo ACTUAL_OWNER/ACTUAL_REPO --observed-visibility ACTUAL_VISIBILITY --observed ACTUAL_COMMIT
```

附加前两次 check 使用的同组可选参数。发版登记另加 `--observed-tag ACTUAL_TAG --observed-target ACTUAL_TAG_COMMIT` 。只有源码同步成功时，单独核验该步骤并仅记录源码，不把草稿、失败的构建或待合并 PR 记为已发行。若已审核的内容被改变或状态落后，重新从远端确证后再记，不能靠覆盖配置消除差异。结束后仅清理本次可安全丢弃的临时副本和敏感词文件，保留用户要求查看的预览、明确要保留的独立发布副本与本地配置。
