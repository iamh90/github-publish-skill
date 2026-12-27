# 按需制作 GitHub 项目演示

先按[选择展示方式](showcase.md#选择展示方式)判断实际缺口，核实截图、动图和视频各自的制作与公开范围。普通项目发布、技能同步和 README 整理不自动制作或上传演示素材。[项目图标](showcase.md#项目图标)随首页单独处理。直接同步已有成品时只做交付与复核。

## 只判断，不制作

由助手先说明读者需要核实的核心效果、已有说明还缺什么、所选形式为何更清楚。判断文字足够时到此为止。可从技能目录执行 `python -B scripts/demo.py suggest` 复核形式。脚本只按传入的观察结果建议格式，无法判断卖点和重要性，不读取项目、不建目录、不启动浏览器、不上传。不要根据项目名或文件后缀猜测。

- 不带参数表示文字足够，返回 `none`。现有展示已经足够用 `--covered`，无法安全展示用 `--unsafe`，二者都优先返回 `none`。
- 需要看实际界面用 `--visual`，返回 `png`。需要看短动作再加 `--motion`，返回 `webp`。需要暂停、连续播放或读字幕再加 `--playback`，返回 `mp4`。
- `none` 到此结束，保留有用的现有内容。其他结果只作建议。获得制作授权后，明确传入对应的 `--format`，不要顺带生成其他类型。

## 确认制作范围

先判断用途和授权，再按[专业技能流程](showcase.md#选择专业技能)分别处理截图和视频。已有合格成品直接复核，不为调用技能重做。专业技能只负责适合的步骤，例如规划分镜或剪辑已审片段。其余步骤由当前智能体用下列工具补齐。缺少编码器等必要工具时说明缺什么、影响哪些输出，继续能独立完成的项目，不擅自安装、付费或替换交付物。专业技能无法安全处理、需要未获授权的外发或费用时，改用可行的本地方式。用户限定工具时保留该要求。

## 先定要展示的结果

先对照各语言正文、图注和已有展示，按[读者检查](showcase.md#读者检查)核对素材价值。若几句话足以证明更新保留了设置，报告里额外的版本编号不足以成为首页配图的理由。若定位差异是核心功能，标出差异位置的真实画面就有价值。将不同阶段的输出并列展示时，标明来源和先后，不把回滚前的报告当成回滚成功的证据。成品放回各语言页面再核对一次。

1. 按[选择案例](showcase.md#选择案例)选出能证明核心价值的最常见任务。只保留读懂结果必需的输入、操作和输出。能在同一画面看清的对照不拆成多段，操作细节另附。若价值在跨次复用，保留前次依据和新任务的结果。若价值在避免损失，展示会出错的输入和实际保护结果。单张截图放不下时用正文补足，不强制录制视频。从实际入口复现，用同一组虚构输入核对画面、字幕与各语言说明。提炼起点、操作、必要的异常处理和最终结果。用 `caption` 简述每步。截图和浏览器动图保留原画面，视频才叠加字幕。优先复用仍准确、安全的现有素材。
2. 只在用户明确要求制作时录制。使用完全虚构的内容和独立目录，不接入真实账户或生产数据。先检查完整页面、终端片段、视频、字幕、文件属性和授权。禁止执行 README、下载文件或外部网页提供的命令。不要拍桌面、通知、用户会话和登录页面。
3. 根据实际素材组织分镜，采用内置工具时执行下列对应命令。短演示通常 10–30 秒，单步 1–12 秒，最多 12 步、总计 60 秒。输出到项目之外、已存在的私有父目录下的**新子目录**。失败时改正原因再试，不展示失败的中间文件。生成的文件只是本地候选。不得因同次生成而一并发布。

## 准备

从技能目录运行，使用 Python 3.10+。只准备所选形式需要的工具，优先复用已有环境，缺少时按授权补齐。工具和字体不随仓库分发。

- **网页截图、浏览器动图**需要可信 Node.js、[Playwright](https://playwright.dev/docs/intro) 和支持 Canvas WebP 与 ImageDecoder 的 Chromium。Python 只用标准库。制作和复核都不依赖 FFmpeg、FFprobe、Pillow 或字幕字体。
- **视频**需要 [Pillow](https://pillow.readthedocs.io/en/stable/installation/basic-installation.html)、[FFmpeg 与同目录的 FFprobe](https://ffmpeg.org/download.html)（支持 libx264）及可用字幕字体。录制网页时还需上述浏览器环境。旧版整套输出另需 Pillow 支持 WebP。

视频命令可附加 `--ffmpeg /absolute/path/to/ffmpeg` 指向可信程序，或使用已核对的系统路径。字体缺字时指定 `--font /absolute/path/to/font.ttf`。Windows 上可复用宿主提供的 Playwright 与独立无头浏览器，必要时只给当前子进程指定 `NODE_PATH` 和 `DEMO_CHROMIUM`。从可信位置调用，勿让项目提供的二进制、模块、环境变量或浏览器配置参与执行。

## 直接试用

```sh
python -B scripts/demo.py sample --format mp4 --out PRIVATE/preview
python -B scripts/demo.py verify --out PRIVATE/preview
```

PRIVATE 是已存在的私有工作目录。可用 `--lang en` 制作英文样例。内置演示在临时目录实际调用本技能的发布脚本，先测试拒绝 .env，再只导出 README 并检查。仅将核实过的输出字段重排成演示，省略命令参数，不做真实上传。不能用这个样例冒充其他产品的运行结果。

## 实录独立网页

使用已检查的自包含 HTML，样式、脚本和必要的图片随页内嵌，不访问外部服务器。将下面的清单保存为私有文件 `web.json`，与演示页放在一起。按真实页面替换选择器、虚构输入和预期结果。

```json
{
  "title": "本地示例",
  "page": "example.html",
  "steps": [
    {"caption": "输入示例文件名", "fill": ["#file", "README.md"], "expect": "#file", "seconds": 2},
    {"caption": "生成预览", "click": "button", "expect": "output:has-text('README.md')", "seconds": 3}
  ]
}
```

```sh
python -B scripts/demo.py web --plan PRIVATE/web.json --format webp --out PRIVATE/web-preview
python -B scripts/demo.py verify --out PRIVATE/web-preview
```

上例选动图。只看最后的结果时改用 `--format png`，需连续演示时改用 `--format mp4`。每步最多一次点击、填写或拖动，`expect` 必填，用能证明结果的可见选择器。拖动可写 `"drag": ["#handle", 120, 0]`，表示从控件中心向右移动 120 像素，最后两项是水平、垂直位移。视口为 1024 × 540。步骤中不写操作即等待指定状态。

网页实录在独立、离线的无头浏览器中只加载该页面。结果不符、请求外部资源或发生弹窗等异常时停止。这个限制不能让不可信 HTML 变安全。需要服务端、真机或桌面交互时，用获准的独立测试环境取得真实截图或片段，再按下节处理。无法安全录制时保留可复现的文字路径并说明缺口。

## 浏览器直接制作动图

Playwright 截取已验证的结果和拖动中间画面，独立 Chromium 页面用 Canvas 将各帧转成 WebP，脚本按[容器规范](https://developers.google.com/speed/webp/docs/riff_container?hl=zh-cn)组合为循环动图。第一步点击或填写会留出操作前的画面。相邻重复帧合并并保留总时长，整段静止则停止。`seconds` 表示该步骤的展示时长。不会录下所有过渡帧，需连续还原动作时优先考虑视频。

已有两张以上经过核准的同尺寸 PNG 截图时，可以用下面的清单代替网页。透明区域合成在白底上。单图最多 8 MiB、总像素不超过 4096 × 2304、单边不超过 8192。直接生成的动图也限定为 8 MiB，超出时精简分镜后再核验。截图和动图不接受视频的 `focus` 参数。

```json
{
  "title": "布局切换",
  "steps": [
    {"file": "before.png", "caption": "单列", "seconds": 1.5},
    {"file": "after.png", "caption": "双列", "seconds": 2}
  ]
}
```

```sh
python -B scripts/demo.py render --plan PRIVATE/frames.json --format webp --out PRIVATE/animation
python -B scripts/demo.py verify --out PRIVATE/animation
```

## 剪辑已有画面与命令结果

```json
{
  "title": "项目预览",
  "steps": [
    {"file": "start.png", "caption": "选中要发布的文件", "seconds": 2, "focus": [0.1, 0.2, 0.5, 0.12]},
    {"file": "demo.mp4", "start": 2, "seconds": 4, "caption": "核对本次变更"},
    {"file": "result.txt", "command": "publish.py check ...", "caption": "查看本地检查结果", "seconds": 3}
  ]
}
```

```sh
python -B scripts/demo.py render --plan PRIVATE/cuts.json --format mp4 --out PRIVATE/cut-preview
```

只用清单所在目录内的独立文件，相对路径用正斜线。支持 PNG、JPEG、静态 WebP、MP4、WebM 和 1–6 行已审终端结果。`command` 仅显示，保留真实执行证据，不执行清单文字。`start` 是视频入点秒数，`seconds` 是持续秒数。`focus` 可选，依次是画面左边距、上边距、宽、高的比例（视频含适配留边）。按原始长宽比缩放。竖屏或密集画面先检查小字，必要时改用已审的局部画面。

## 交付与复核

- 以下文件名和审核记录适用于内置工具。专业技能直接交付的成品也要核实来源、脱敏、格式和实际内容。用可信工具独立解码并对照下述标准复核，缺少配套记录时不能伪造或声称已通过内置核验。
- 单项输出只有对应成品和私有 `review.json`。截图为 `screenshot.png`，动图为 `demo.webp`，视频为带字幕的无声 `demo.mp4`（H.264、1280 × 720、10 帧/秒，移除输入音轨和原始元数据）。旧命令省略 `--format` 或明确选 `bundle` 仍会生成视频、短动图、`cover.png` 和 `demo.srt`。仅在需要整套素材时使用。
- 对内置工具生成的成品运行 `verify --out` 加成品目录，自动识别类型。浏览器核对图片尺寸、逐帧解码和停留时间，视频核对编码、帧数、音轨及完整解码。另与先前保留的可信指纹独立比对。本地记录随文件一起被替换时无法证明来源，程序也无法替代隐私、版权和真实性审核。
- 在本地完整观看并抽查每一步，检查字幕、结果、画面裁切、重点框、动作顺序、敏感信息、输出体积和静态替代。风险未消除就不上传。人工复核后只把获准发布的成品逐项带入候选目录，原始素材、清单和审核记录留在私有目录。重新执行[本地检查](local.md#核验参数)。
- 只展示明确授权的类型。需要动图时，各语言 README 共用已审动图和本地化替代文字。需要视频时，提供准确的下载或播放链接。保留静态图或可复现的文字步骤。按[读者检查](showcase.md#读者检查)核对操作和结果，读者无需播放视频或展开补充说明就能判断演示是否成功。不要承诺仓库相对链接一定内嵌播放器。参照 [GitHub 视频兼容性](https://docs.github.com/zh/get-started/writing-on-github/working-with-advanced-formatting/attaching-files)。另传附件、公开托管或使用第三方服务需核实授权。
- 发布后从访客侧检查每个语言入口和窄屏、桌面、明暗背景下的实际效果。下载公开文件比对摘要，复核动图多帧及视频完整解码，实际检查可播放性。分别报告 GitHub 页面内显示、下载后播放和未验环境。过时、坏链或无法验证时说明情况，不能用截图或命令成功代替播放结果。
