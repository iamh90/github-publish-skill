<p align="center"><img src="docs/logo.svg" alt="" width="68"></p>

<h1 align="center">GitHub Publish</h1>

<p align="center">Publish the parts of your project you want to share. Check the files in Codex before uploading and verify what visitors can actually see on GitHub.</p>

<p align="center">
  <a href="#install-in-codex"><img alt="Codex Skill" src="https://img.shields.io/badge/Codex-Skill-156f68"></a>
  <a href="skills/github-publish/references/local.md"><img alt="Python 3.10+" src="https://img.shields.io/badge/Python-3.10%2B-24649b"></a>
  <a href="skills/github-publish/references/github.md"><img alt="Git" src="https://img.shields.io/badge/Git-required-91452c"></a>
  <a href="LICENSE"><img alt="MIT License" src="https://img.shields.io/badge/license-MIT-555c82"></a>
</p>

<p align="center"><a href="README.md">简体中文</a> · <strong>English</strong></p>

<p align="center"><strong><a href="#install-in-codex">Install</a></strong> · <a href="#local-preview">Preview</a> · <a href="#does-the-readme-need-a-demo">Demo options</a> · <a href="skills/github-publish/SKILL.md">Workflow</a> · <a href="https://github.com/iamh90/github-publish-skill/issues">Issues</a></p>

## What the skill helps you publish

- **Part of a private project.** Export only the files you select to a clean copy, leaving private commit history behind. Review the scan results before sharing anything.
- **Give visitors a reason to try your project.** Lead with the most useful benefit. Show it in a familiar task and keep the conditions that matter in every language.
- **An update you can verify.** Compare changes with the current GitHub branch, publish only what you authorize and check the resulting files. Verify download links separately for releases.

## Local preview

**How do you share a tool and keep your photos private?** Imagine a photo renaming project with a guide (`README.md`), a script (`rename.py`), original photos (`photos/`) and local settings (`.env`). Preview the guide on its own first. After [installation](#install-in-codex), try this in any project with a README.

> Use $github-publish to preview the current project locally. Include only README.md. List the files and risks. Do not create a repository or upload anything.

[See the local preview steps](docs/preview.svg)

The export creates a local copy containing just one file (`local-copy-only`). Checking that copy without a commit baseline returns `preview-only`. Nothing has been uploaded. Review the contents and confirm the scope before publishing.

To include the script, preview `README.md` and `rename.py` together in a fresh directory. Review both files and check that `photos/` and `.env` stayed out of the copy before deciding whether to publish.

**Existing repository.** Check what visitors can see without making changes.

> Use $github-publish to review this project’s public GitHub page in read-only mode. Compare setup instructions, the latest release and download links with the public source. Report any discrepancies.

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

Review the [skill instructions](skills/github-publish/SKILL.md) and [local checks](skills/github-publish/references/local.md) first. These internal instructions are in Chinese. In Codex with the [skill installer](https://developers.openai.com/codex/skills/), ask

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

Publication checks and demo creation run locally. Optional research reads public information only when permitted. Creating repositories, pushing changes or publishing releases requires authorization and a suitable GitHub connection or Git.

### Who creates the content?

For icons, videos, screenshots, copy editing and translation, your agent selects [specialist skills](skills/github-publish/references/showcase.md#选择专业技能) available in the current session. When none fits, the agent handles that step itself. You can also ask it to handle a specific step directly. No extra skills are required.

For example, a translation skill can draft the English guide while the agent checks filenames, links and the instruction to keep the preview local. A review alone creates no assets. Finding a skill grants no permission to spend money, send files to a service or publish results.

### How the README is organized

For first public releases and README reviews, compare [official and highly starred community projects](skills/github-publish/references/benchmarks.md) in the same category. Check setup, first-run examples and limitations. Explain the choices that fit this project. Routine file syncs skip research.

The [README guide](skills/github-publish/references/showcase.md#仓库首页) puts **the main benefit first, then ease of reading**. Explain who the project helps, what changes and why the reader can trust that claim. Prove it with a [familiar task](skills/github-publish/references/showcase.md#选择案例), such as sharing a guide while keeping the original photos on your computer. Show the result before the steps. When two examples make the point equally well, use the shorter one. Use fictional data and leave out private routines and internal work. Before publishing, [check each language](skills/github-publish/references/showcase.md#读者检查) against the actual version, including requirements and demo results.

**Catch README regressions before publishing.** If you delete a local image but leave its link in the README, the [local check](skills/github-publish/references/local.md#首页自动回归检查) stops the release. When a translation uses different wording, the agent checks whether readers can still follow the instructions. Show requirements and warnings before the action. Put the expected result and how to verify it right after the command. Once the result is clear, you can [collapse optional logs](skills/github-publish/references/showcase.md#哪些内容可以折叠) and keep your own wording.

For a first publication or an authorized README update, the assistant reuses the [project icon](skills/github-publish/references/showcase.md#项目图标). For a missing icon or a requested redesign, the design reflects the project’s core function. If no suitable icon skill is available, the agent draws it directly in SVG code. All languages use the same icon. You can ask to review the design first. A read-only check only flags a missing icon. Previews stay local.

When publishing a public project for the first time or updating its overview, the skill adds a [live demo link](skills/github-publish/references/showcase.md#在线体验) to each README by default if visitors can try a core feature in a browser. It verifies the demo as a visitor before linking. Building or deploying a demo requires authorization.

Add a [tool comparison](skills/github-publish/references/showcase.md#同类工具对比) when it helps readers choose. A routine file sync leaves it alone.

### Does the README need a demo?

The skill [chooses a format](skills/github-publish/references/showcase.md#选择展示方式) by asking **what would be harder to understand or verify without this visual?** Skip a report screenshot if all it adds is a version number. A side-by-side image can show layout differences across devices. A short animation can show two screens responding to one drag. Use video when viewers need to pause and check a sequence of actions. Review existing visuals too, keeping useful alt text, copyable commands and warnings.

Ask for a recommendation alone or let the skill choose and [make a local preview](skills/github-publish/references/demo.md). Creation and publication require separate authorization. Syncing a repository, editing the README or cutting a release never automatically includes demo assets.

**No video encoder?** The browser can capture screenshots and animated WebP directly. MP4 requires FFmpeg and FFprobe. If the script cannot find them, it reports the missing tools. You can still choose a screenshot or an animation.

## Example requests

> Use $github-publish to draft a README comparison with a common alternative. Compare the same task, cite sources and explain when to use each tool. Show me the draft only.

> Use $github-publish to sync this change to the existing repository. Group related changes into commits. Do not publish a release.

> Use $github-publish to revise the overview in each language. Pick a task a new user can try, explain what to do and what to expect, and show me the draft locally first.

New project overviews default to Simplified Chinese and English. Preserve existing languages and links. Repeat `--language` during profile initialization to add more languages. The agent handles each target language separately. The script records language choices and checks existing guides without adding or deleting translations. A scoped file sync leaves unrelated documentation alone.

## Verify the scripts

Use the [skill selection scenarios](skills/github-publish/tests/skill-selection.md) to check how your agent assigns individual tasks. The following tests cover the local tools separately.

Set `DEMO_WEB_TEST=1` with Node.js, Playwright and Chromium to run the screenshot and animation tests independently. Video tests also need Pillow, a subtitle font, FFmpeg and FFprobe. Set `DEMO_FFMPEG` to the trusted FFmpeg executable’s absolute path. Check for skipped tests.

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
