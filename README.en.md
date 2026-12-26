# GitHub project publishing · github-publish

[简体中文](README.md) · English

One Codex skill for checking files before sharing, syncing changes and verifying what reached GitHub. Routine updates reuse an existing repository and clean publishing copy. Live demos and releases are handled on request.

**Try a local preview first**

> Use $github-publish to preview this project locally. Include only README.md and the source files I specify. Show me the proposed files, exclusions and unresolved risks. Do not create a repository or upload anything.

A local preview creates a separate copy. For a read-only check, ask Codex to inspect the existing GitHub repository, versions and download links without changing anything.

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

For products with a graphical interface, the skill checks the README for missing or outdated screenshots. It [suggests which screens to show](skills/github-publish/references/showcase.md#截图建议) and explains why. The suggestion never blocks a sync. Capturing and publishing images each require authorization.

The Python scripts work locally. Creating repositories, pushing changes or publishing releases requires authorization and a suitable GitHub connection or Git.

## Example requests

> Use $github-publish to sync this change to the existing repository. Group related changes into commits. Do not publish a release.

> Use $github-publish to prepare a project overview in Chinese and English, add Korean and show me the result locally first.

New project overviews default to Simplified Chinese and English. Preserve existing languages and links. Add languages during profile initialization with repeatable options such as `--language ko`. Codex prepares translations. The script records language choices. A scoped file sync leaves unrelated documentation alone.

## Verify the scripts

Run from the repository root. Substitute `python3` if needed.

```sh
python -B skills/github-publish/scripts/publish.py --help
python -B -m unittest discover -s skills/github-publish/tests -v
```

The commands are `init`, `export`, `check` and `record`. Tests use synthetic data and temporary local Git repositories. They require support for hard links and local Git transport. No test pushes to GitHub.

Following the [local checks](skills/github-publish/references/local.md) with only README.md selected produces `"files": 1` and `"result": "local-copy-only"`. Checking without a commit baseline yields `preview-only`.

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

Released under the [MIT license](LICENSE).
