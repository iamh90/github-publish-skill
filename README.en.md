<p align="center"><img src="docs/logo.svg" alt="" width="68"></p>

<h1 align="center">GitHub Publish</h1>

<p align="center">Check files locally with Codex, publish what you approve and verify what reached GitHub.</p>

<p align="center">
  <a href="#install-in-codex"><img alt="Codex Skill" src="https://img.shields.io/badge/Codex-Skill-156f68"></a>
  <a href="skills/github-publish/references/local.md"><img alt="Python 3.10+" src="https://img.shields.io/badge/Python-3.10%2B-24649b"></a>
  <a href="skills/github-publish/references/github.md"><img alt="Git" src="https://img.shields.io/badge/Git-required-91452c"></a>
  <a href="LICENSE"><img alt="MIT License" src="https://img.shields.io/badge/license-MIT-555c82"></a>
</p>

<p align="center"><a href="README.md">简体中文</a> · <strong>English</strong></p>

<p align="center"><strong><a href="#install-in-codex">Install</a></strong> · <a href="#local-preview">Local&nbsp;preview</a> · <a href="skills/github-publish/SKILL.md">How&nbsp;it&nbsp;works</a> · <a href="https://github.com/iamh90/github-publish-skill/issues">Issues</a></p>

[![A local run blocks .env, exports only README.md, then checks the preview.](docs/demo.webp)](docs/demo.mp4?raw=1)

<p align="center"><a href="docs/demo.mp4?raw=1">Download the 14-second MP4</a> · <a href="docs/preview.svg">Static walkthrough</a> · <a href="#make-a-demo-video">Make a demo</a></p>

<p align="center">The demo replays actual results with synthetic files and Chinese captions. Command arguments are abbreviated. No sample files are uploaded.</p>

## Local preview

After installation, try this in Codex.

> Use $github-publish to preview the current project locally. Include only README.md. List the files and risks. Do not create a repository or upload anything.

With just README.md selected, the export reports `local-copy-only` and a file count of 1. Checking this copy without a commit baseline returns `preview-only`. Both results describe local operations. Review the files and scope before publishing.

For a read-only check, ask Codex to inspect the existing GitHub repository, versions and download links without changing anything.

## When to use the skill

**For a reviewed commit, pushing directly with Git is simpler.** If you want to publish part of a private project for the first time, here’s how Codex can help.

| Git alone | Git + [skill](skills/github-publish/SKILL.md) |
| --- | --- |
| Start a clean repo and stage each file | Export selected files without private history |
| Review the [staged diff](https://git-scm.com/docs/git-diff) and add a scanner if needed | Run built-in checks and use Gitleaks when available |
| Write and translate the README | Draft Chinese and English READMEs and check examples and links |
| [Push](https://git-scm.com/docs/git-push) a chosen commit to a branch | Verify the reviewed content is unchanged and push with approval |
| Compare [remote commit IDs](https://git-scm.com/docs/git-ls-remote) and open the README | Check the commit, files and README before recording the result |

Existing [Git hooks](https://git-scm.com/docs/githooks) or automation may already cover some checks. In both workflows, you decide what is safe to share.

## Install in Codex

Review the [skill instructions](skills/github-publish/SKILL.md) and [local checks](skills/github-publish/references/local.md) first. These internal instructions are in Chinese. In Codex with the [skill installer](https://github.com/openai/skills/blob/main/skills/.system/skill-installer/SKILL.md), ask

```text
$skill-installer Install https://github.com/iamh90/github-publish-skill/tree/main/skills/github-publish
```

Alternatively, copy the entire [github-publish directory](skills/github-publish) into your skills directory, including its license. Compare any existing installation before updating it. Restart Codex and invoke `$github-publish`.

The scripts use Python 3.10+ and Git. Install [Gitleaks from a trusted release](https://github.com/gitleaks/gitleaks/releases/tag/v8.30.1) on PATH. Neither the scanner nor GitHub credentials are bundled.

## Choose a task

| Request | Scope |
| --- | --- |
| [Inspect a repository](skills/github-publish/references/github.md) | Check ownership, visibility, branch, commits, releases, attachments and automation. |
| [Prepare a first publication](skills/github-publish/references/local.md) | Export an explicit allowlist to a separate local directory without importing private Git history. |
| [Sync changes](skills/github-publish/references/github.md) | Compare with the actual branch, reuse verified checks, flag deletions and conflicting changes. |
| [Prepare documentation](skills/github-publish/references/showcase.md) | Provide Chinese and English by default. Verify setup instructions, media and links. |
| [Publish a release](skills/github-publish/references/release.md) | Review versions, notes, tag targets and attachments, then verify downloads. |

Publication checks and video production run locally. Optional research reads public information only when permitted. Creating repositories, pushing changes or publishing releases requires authorization and a suitable GitHub connection or Git.

### How the README is organized

For first public releases and README reviews, compare [official and highly starred community projects](skills/github-publish/references/benchmarks.md) in the same category. Check setup, first-run examples and limitations. Explain the choices that fit this project. Routine file syncs skip research.

The [default layout](skills/github-publish/references/showcase.md#仓库首页) follows [Device Preview](https://github.com/iamh90/device-preview). A project mark, a short description and verified badges lead into language links, a download or installation link and a working example.

When publishing a public project for the first time or updating its overview, the skill adds a [live demo link](skills/github-publish/references/showcase.md#在线体验) to each README by default if visitors can try a core feature in a browser. It verifies the demo as a visitor before linking. Building or deploying a demo requires authorization.

For graphical apps, the skill recommends a short demo with still images. If screenshots are missing or outdated, it [suggests specific screens](skills/github-publish/references/showcase.md#截图建议) and explains why. Suggestions never block a sync. Capturing and publishing images each require authorization. For skills and command-line tools, show a reproducible input and its output.

Add a [tool comparison](skills/github-publish/references/showcase.md#同类工具对比) when it helps readers choose. A routine file sync leaves it alone.

## Make a demo video

> Use $github-publish to plan a short walkthrough, capture a real action using synthetic data and prepare a captioned MP4, animated preview and cover. Review locally without uploading.

Record a self-contained offline web page with per-step assertions, or trim reviewed MP4/WebM clips and combine them with screenshots and real terminal output. The result is a silent H.264 video. Keep inputs and review records private. See the [storyboard and review guide](skills/github-publish/references/demo.md).

Only media tasks require Pillow, FFmpeg with libx264, FFprobe alongside it and a suitable font. Browser capture additionally requires Node.js, Playwright and Chromium. From the repository root, replace PRIVATE with an existing private folder outside the repository. Use a new preview folder.

```sh
python -B skills/github-publish/scripts/demo.py sample --lang en --out PRIVATE/preview
python -B skills/github-publish/scripts/demo.py verify --out PRIVATE/preview
```

Review the frames, captions and publishing scope before sharing. Add an animated preview, video download, still and text alternative when authorized.

## Example requests

> Use $github-publish to draft a README comparison with a common alternative. Compare the same task, cite sources and explain when to use each tool. Show me the draft only.

> Use $github-publish to sync this change to the existing repository. Group related changes into commits. Do not publish a release.

> Use $github-publish to prepare a project overview in Chinese and English, add Korean and show me the result locally first.

New project overviews default to Simplified Chinese and English. Preserve existing languages and links. Add languages during profile initialization with repeatable options such as `--language ko`. Codex prepares translations. The script records language choices. A scoped file sync leaves unrelated documentation alone.

## Verify the scripts

To include media tests, set `DEMO_FFMPEG` to the trusted executable’s absolute path and `DEMO_WEB_TEST=1` for browser tests. Check for skips when dependencies are missing.

Run from the repository root. Substitute `python3` if needed.

```sh
python -B skills/github-publish/scripts/publish.py --help
python -B -m unittest discover -s skills/github-publish/tests -v
```

The commands are `init`, `export`, `check` and `record`. Tests use synthetic data and temporary local Git repositories. They require support for hard links and local Git transport. No test pushes to GitHub.

| Result | Meaning |
| --- | --- |
| `preview-only` | Review the selected files, sensitive content and scope locally. |
| `review-needed` | Exit code 3. Inspect commits, changes, warnings and fingerprint before proceeding. |
| `matched` | The candidate matches the reviewed fingerprint. Check authorization and the current branch before writing. |
| `blocked` | Stop, resolve the issue locally and check again. |

## Safety

- A copy may still contain private data. Keep profiles, blocked phrases, drafts and reports outside source and publishing directories. Scanning does not remove sensitive content.
- Use `--require-scanner` when first sharing sensitive projects. Review history, binaries, images and metadata separately. Merge histories, submodules and Git LFS require dedicated checks.
- Use `--linear` to check a batch of consecutive commits with Gitleaks, including earlier messages and files deleted before the final commit. Every file is hashed again. Only unchanged paths and contents on the verified baseline can reuse built-in checks. Use `--full` for a fresh review.
- Attachments are checked independently. APK resource names differing only by case require trusted Android SDK Build Tools and Java to verify the signature and resource table. Case conflicts in ordinary ZIP files are blocked.
- Verify what reached GitHub before recording results. Local state never grants permission.
- Report problems with synthetic examples and redacted errors. Keep tokens, private file names, personal data and raw scan reports out of public discussions.

[Changelog (Chinese)](docs/CHANGELOG.md) · [MIT license](LICENSE)
