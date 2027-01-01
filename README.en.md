<p align="center"><img src="docs/logo.svg" alt="" width="68"></p>

<h1 align="center">GitHub Publish</h1>

<p align="center">Publish and update GitHub projects from Codex. Share selected files while keeping the rest of your project and its original commit history on your computer.</p>

<p align="center">
  <a href="#install-in-codex"><img alt="Codex Skill" src="https://img.shields.io/badge/Codex-Skill-156f68"></a>
  <a href="skills/github-publish/references/local.md"><img alt="Python 3.10+" src="https://img.shields.io/badge/Python-3.10%2B-24649b"></a>
  <a href="skills/github-publish/references/github.md"><img alt="Git" src="https://img.shields.io/badge/Git-required-91452c"></a>
  <a href="LICENSE"><img alt="MIT License" src="https://img.shields.io/badge/license-MIT-555c82"></a>
</p>

<p align="center"><a href="README.md">简体中文</a> · <strong>English</strong> · <a href="README.ko.md">한국어</a></p>

<p align="center"><strong><a href="#install-in-codex">Install</a></strong> · <a href="#local-preview">Preview</a> · <a href="#does-the-readme-need-a-demo">Demo options</a> · <a href="skills/github-publish/SKILL.md">Workflow</a> · <a href="https://github.com/iamh90/github-publish-skill/issues">Issues</a></p>

## What you can do

- **Review files before sharing.** Check the file list in a separate copy. The scan flags possible secrets and personal information.
- **Plan the README.** Choose sections for your audience, write examples and setup instructions in each language, and check image and documentation links.
- **Update a repository.** Review added, changed and deleted files against the current branch. Conflicts and possible accidental deletions pause the update for review.
- **Publish a release.** Prepare release notes and check the tag and assets. After publication, verify the files on GitHub and the downloads.

## Local preview

You want to publish a photo renaming script, but the project also contains personal photos and local settings. [Install the skill](#install-in-codex) to preview exactly which files the copy will contain.

> Use $github-publish to preview only README.md and rename.py. Show the file list and scan results. Do not create a repository or upload anything.

**Expected result** The copy contains just `README.md` and `rename.py`. The `photos/` folder and `.env` file stay in the original project.

The scan flags potential problems. It leaves the files unchanged. Read both files for private information before publishing.

[Preview just the README](docs/preview.svg) · [Local checks](skills/github-publish/references/local.md)

## Install in Codex

You need Python 3.10 or later and Git. Review the [skill instructions](skills/github-publish/SKILL.md) in Chinese first. If your version of Codex includes the [skill installer](https://developers.openai.com/codex/skills/), enter this request.

```text
$skill-installer Install https://github.com/iamh90/github-publish-skill/tree/main/skills/github-publish
```

You can also copy the entire [github-publish folder](skills/github-publish) into your skills directory, including the license. Compare any existing installation before replacing it. Restart Codex and type `$github-publish` to select the skill.

For secret scanning, we recommend installing [Gitleaks from its official release](https://github.com/gitleaks/gitleaks/releases/tag/v8.30.1) and making it available on PATH. The repository includes neither the scanner nor GitHub credentials.

## Example requests

**Review a public repository**

> Use $github-publish to check the installation instructions, latest release and download links against the public source. Report any differences without changing anything.

**Get an outline only**

> Use $github-publish to outline a README for developers using this library. Start with a minimal call and its expected output. Return just the outline. Don’t edit or upload files.

**Update the documentation**

> Use $github-publish to update the Chinese and English project descriptions. Keep the current icon, include an example a new user can try and show me a local draft first.

**Sync changes**

> Use $github-publish to sync these changes to the existing repository. Group related changes into commits. Do not publish a release.

## Choose a task

Previews and scans run locally. Creating a repository, pushing commits and publishing a release require authorization and access through GitHub or Git. A read-only review leaves the repository untouched.

[First publication](skills/github-publish/references/local.md) · [Repository updates](skills/github-publish/references/github.md) · [Releases and assets](skills/github-publish/references/release.md)

### Working with Git

For an approved commit, [reviewing the diff](https://git-scm.com/docs/git-diff), [pushing](https://git-scm.com/docs/git-push) and [checking the remote](https://git-scm.com/docs/git-ls-remote) with Git may be enough. Use the skill when you need to share part of a private project or prepare documentation and downloads together. You can keep your existing [Git hooks](https://git-scm.com/docs/githooks) and automation.

## Documentation and demos

New projects use an English README by default and list English before Simplified Chinese. Repeat `--language` during setup to add more languages. Existing languages and links stay in place. The agent translates the text and the script records the language choices. Syncing specific files leaves other documents unchanged.

- For long project names, compare shorter options while keeping the full title. Check GitHub for name collisions and affected links before renaming, then verify redirects and downloads.
- The [repository description review](skills/github-publish/references/showcase.md#仓库简介检查) checks whether the About text alone explains what the project does and what users get. The agent compares it with each README and the current features to flag outdated or overstated claims.
- [Choose sections](skills/github-publish/references/showcase.md#按项目选择首页栏目) to fit the project. Combine, reorder or omit them as needed. For a small tool, a single command and its output can double as the quick start and example. You can also request a review or rewrite of just one section.
- The [project overview](skills/github-publish/references/showcase.md#仓库首页) can include a quick start, an example and a verified [live demo](skills/github-publish/references/showcase.md#在线体验). Building or deploying a demo site requires permission.
- [Local checks](skills/github-publish/references/local.md#首页自动回归检查) block empty READMEs and links that clearly point to missing local guides or images in a complete commit. The agent also checks commands, translations and results.

### Does the README need a demo?

Screenshots show the interface. A short animation can show an interaction. Video works well for a sequence of steps. Ask for a recommendation or a [local preview](skills/github-publish/references/demo.md). Creating and uploading media require separate authorization. A push or release never includes new demo assets automatically.

The browser can capture screenshots and animated WebP. MP4 also requires FFmpeg and FFprobe.

The skill reuses your project icon unless you need a new design. The agent can use available specialist skills or handle the work directly. Research, media creation and uploads each stay within the permissions you grant.

[Reference projects](skills/github-publish/references/benchmarks.md) · [Specialist skills](skills/github-publish/references/showcase.md#选择专业技能) · [Icons](skills/github-publish/references/showcase.md#项目图标) · [Demo formats](skills/github-publish/references/showcase.md#选择展示方式) · [Tool comparisons](skills/github-publish/references/showcase.md#同类工具对比)

## Verify the scripts

Use the [skill selection scenarios](skills/github-publish/tests/skill-selection.md) to check how your agent assigns individual tasks. The following tests cover the local tools separately.

Set `DEMO_WEB_TEST=1` with Node.js, Playwright and Chromium to run the screenshot and animation tests independently. Video tests also need Pillow, a subtitle font, FFmpeg and FFprobe. Set `DEMO_FFMPEG` to the trusted FFmpeg executable’s absolute path. Check for skipped tests.

Run from the repository root. The commit history tests require Gitleaks on PATH. Substitute `python3` if needed.

```sh
python -B skills/github-publish/scripts/publish.py --help
python -B -m unittest discover -s skills/github-publish/tests -v
```

The commands are `init`, `export`, `check` and `record`. Tests use synthetic data and temporary local Git repositories. They require support for hard links and local Git transport. No test pushes to GitHub.

| Result | Meaning |
| --- | --- |
| `local-copy-only` | The selected files were copied locally. Nothing was uploaded. |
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
