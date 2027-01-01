<p align="center"><img src="docs/logo.svg" alt="" width="68"></p>

<h1 align="center">GitHub 프로젝트 게시</h1>

<p align="center">Codex에서 GitHub 프로젝트를 게시하고 업데이트하세요. 선택한 파일만 공유하고 나머지 자료와 원래 커밋 이력은 내 컴퓨터에 보관할 수 있습니다.</p>

<p align="center">
  <a href="#codex에-설치하기"><img alt="Codex Skill" src="https://img.shields.io/badge/Codex-Skill-156f68"></a>
  <a href="skills/github-publish/references/local.md"><img alt="Python 3.10+" src="https://img.shields.io/badge/Python-3.10%2B-24649b"></a>
  <a href="skills/github-publish/references/github.md"><img alt="Git" src="https://img.shields.io/badge/Git-required-91452c"></a>
  <a href="LICENSE"><img alt="MIT License" src="https://img.shields.io/badge/license-MIT-555c82"></a>
</p>

<p align="center"><a href="README.md">简体中文</a> · <a href="README.en.md">English</a> · <strong>한국어</strong></p>

<p align="center"><strong><a href="#codex에-설치하기">설치</a></strong> · <a href="#로컬-미리보기">미리보기</a> · <a href="#데모가-필요한-경우">데모</a> · <a href="skills/github-publish/SKILL.md">게시 절차</a> · <a href="https://github.com/iamh90/github-publish-skill/issues">문의</a></p>

## 이 스킬로 할 수 있는 일

- **게시할 파일 확인**　선택한 파일을 별도 폴더에 복사합니다. 업로드 전에 파일 목록과 검사 결과를 검토해 키나 개인정보가 포함되어 있는지 확인할 수 있습니다.
- **프로젝트 소개 작성**　독자에게 필요한 항목을 고르고 설치 방법과 사용 예시를 여러 언어로 작성합니다. 이미지와 문서 링크도 확인합니다.
- **기존 저장소 업데이트**　GitHub에 있는 버전과 비교해 추가·수정·삭제할 파일을 보여 줍니다. 충돌이나 의도하지 않은 삭제가 의심되면 동기화를 멈추고 확인합니다.
- **새 버전 게시**　릴리스 노트를 작성하고 태그와 첨부 파일을 확인합니다. 게시 후에는 GitHub에 올라간 파일과 다운로드 파일도 검증합니다.

## 로컬 미리보기

사진 이름을 바꾸는 스크립트를 공개하려는데 같은 폴더에 개인 사진과 로컬 설정 파일도 있습니다. [스킬 설치](#codex에-설치하기) 후 공유할 사본에 어떤 파일이 들어가는지 먼저 확인하세요.

> $github-publish 스킬로 README.md와 rename.py만 골라 미리 보여 줘. 파일 목록과 검사 결과를 알려 줘. 저장소를 만들거나 업로드하지 마.

**예상 결과**　공유할 폴더에는 `README.md`와 `rename.py`만 들어갑니다. `photos/` 폴더와 `.env` 파일은 원래 프로젝트에 남습니다.

검사는 주의할 부분을 알려 줍니다. 민감한 내용이 자동으로 지워지지는 않으므로 공개 전에 두 파일의 내용을 직접 확인하세요.

[설명서만 내보내는 예시](docs/preview.svg) · [로컬 검사 방법](skills/github-publish/references/local.md)

## Codex에 설치하기

Python 3.10 이상과 Git이 필요합니다. 먼저 중국어로 된 [스킬 설명](skills/github-publish/SKILL.md)을 읽어 보세요. [스킬 설치 도구](https://developers.openai.com/codex/skills/)를 지원하는 Codex에서는 다음과 같이 요청하세요.

```text
$skill-installer https://github.com/iamh90/github-publish-skill/tree/main/skills/github-publish 에서 이 스킬을 설치해 줘.
```

직접 설치하려면 라이선스를 포함한 [github-publish 폴더](skills/github-publish) 전체를 이름 그대로 스킬 디렉터리에 복사하세요. 같은 이름의 스킬이 있다면 먼저 차이를 확인하세요. Codex를 다시 시작한 뒤 `$github-publish`를 입력해 스킬을 선택하세요.

민감한 정보를 검사하려면 [Gitleaks 공식 릴리스](https://github.com/gitleaks/gitleaks/releases/tag/v8.30.1)에서 도구를 받아 PATH에서 찾을 수 있도록 설정하는 것을 권장합니다. 저장소에는 검사 도구와 GitHub 로그인 정보가 포함되어 있지 않습니다.

## 요청 예시

**공개 저장소 점검**

> $github-publish 스킬로 이 프로젝트의 설치 안내와 최신 릴리스, 다운로드 링크를 공개 소스와 비교해 줘. 아무것도 바꾸지 말고 차이만 알려 줘.

**목차만 제안받기**

> $github-publish 스킬로 이 라이브러리를 처음 쓰는 개발자를 위한 README 목차를 제안해 줘. 간단한 호출 예시와 예상 결과를 먼저 다뤄 줘. 목차만 보여 주고 파일을 수정하거나 업로드하지 마.

**프로젝트 소개 수정**

> $github-publish 스킬로 중국어와 영어 소개를 다듬어 줘. 기존 아이콘을 유지하고 처음 쓰는 사람이 따라 할 수 있는 예시를 넣어 줘. 먼저 로컬에서 초안만 보여 줘.

**변경 사항 동기화**

> $github-publish 스킬로 이번 변경을 기존 저장소에 동기화해 줘. 관련 변경은 한 커밋으로 묶고 새 릴리스는 만들지 마.

## 작업별 확인 범위

미리보기와 검사는 로컬에서 실행됩니다. 저장소 생성, 푸시, 릴리스 게시에는 각각 승인과 GitHub 또는 Git을 통한 접근 권한이 필요합니다. 점검만 요청하면 저장소를 변경하지 않습니다.

[처음 공개하기](skills/github-publish/references/local.md) · [저장소 업데이트](skills/github-publish/references/github.md) · [릴리스와 첨부 파일](skills/github-publish/references/release.md)

### Git과 함께 사용하기

검토가 끝난 커밋만 올린다면 Git에서 직접 [차이를 확인](https://git-scm.com/docs/git-diff)하고 [푸시](https://git-scm.com/docs/git-push)한 뒤 [원격 저장소를 확인](https://git-scm.com/docs/git-ls-remote)하면 됩니다. 비공개 프로젝트의 일부를 공유하거나 문서와 배포 파일을 함께 준비할 때는 이 스킬을 활용하세요. 기존 [Git 훅](https://git-scm.com/docs/githooks)이나 자동화 절차도 계속 사용할 수 있습니다.

## 프로젝트 소개와 데모

새 프로젝트의 기본 안내문은 영어로 작성하며 언어 링크는 영어, 중국어 간체 순으로 표시합니다. 초기 설정에서 `--language`를 여러 번 지정해 언어를 추가할 수 있습니다. 기존 언어와 링크는 유지합니다. 번역은 에이전트가 맡고 스크립트는 선택한 언어를 기록합니다. 지정한 파일만 동기화할 때는 다른 문서를 그대로 둡니다.

- 프로젝트 이름이 길면 정식 명칭을 유지하면서 약칭을 검토합니다. 이름을 바꾸기 전에 GitHub에서 같은 이름과 영향을 받는 링크를 확인하고, 변경 후에는 기존 링크와 다운로드를 검증합니다.
- [저장소 소개 검토](skills/github-publish/references/showcase.md#仓库简介检查)에서는 사이드바의 짧은 소개만 읽어도 프로젝트의 용도와 결과를 알 수 있는지 확인합니다. 각 언어의 안내문과 현재 기능을 대조해 오래되거나 과장된 설명을 찾습니다.
- 프로젝트에 맞게 [소개 항목](skills/github-publish/references/showcase.md#按项目选择首页栏目)을 합치거나 순서를 바꾸거나 생략할 수 있습니다. 작은 도구라면 명령 한 줄과 실행 결과로 빠른 시작과 사용 예시를 함께 보여 줄 수 있습니다. 특정 항목만 검토하거나 다시 써 달라고 요청해도 됩니다.
- [프로젝트 소개](skills/github-publish/references/showcase.md#仓库首页)에 빠른 시작 안내, 사용 예시, 검증된 [체험 링크](skills/github-publish/references/showcase.md#在线体验)를 넣을 수 있습니다. 체험 사이트 제작이나 배포에는 승인이 필요합니다.
- [로컬 검사](skills/github-publish/references/local.md#首页自动回归检查)는 README가 비어 있거나 커밋에 포함되지 않은 로컬 이미지나 안내 문서로 연결되는 링크가 명확히 확인되면 게시를 중단합니다. 명령, 번역과 실제 결과는 에이전트가 별도로 확인합니다.

### 데모가 필요한 경우

화면 구성은 스크린샷으로, 짧은 동작은 애니메이션으로 보여 줄 수 있습니다. 여러 단계를 차례로 설명할 때는 동영상이 유용합니다. 추천만 받거나 [로컬 미리보기 제작](skills/github-publish/references/demo.md)을 요청할 수 있습니다. 제작과 업로드에는 별도 승인이 필요합니다. 동기화나 릴리스 게시만으로 데모가 자동 업로드되지는 않습니다.

브라우저에서 스크린샷과 움직이는 WebP를 만들 수 있습니다. MP4 동영상에는 FFmpeg와 FFprobe도 필요합니다.

기존 아이콘은 그대로 사용하며 새 디자인이 필요하면 제작할 수 있습니다. 에이전트는 사용 가능한 전문 스킬을 선택하거나 직접 작업합니다. 공개 자료 검색, 데모 제작과 업로드는 각각 허용된 범위 안에서만 진행합니다.

[참고 프로젝트](skills/github-publish/references/benchmarks.md) · [전문 스킬 선택](skills/github-publish/references/showcase.md#选择专业技能) · [아이콘](skills/github-publish/references/showcase.md#项目图标) · [데모 형식](skills/github-publish/references/showcase.md#选择展示方式) · [도구 비교](skills/github-publish/references/showcase.md#同类工具对比)

## 스크립트 검증

[스킬 선택 예시](skills/github-publish/tests/skill-selection.md)로 에이전트가 작업을 어떻게 나누는지 확인할 수 있습니다. 아래 테스트는 로컬 도구를 따로 검증합니다.

화면 캡처와 애니메이션 테스트에는 Node.js, Playwright, Chromium과 `DEMO_WEB_TEST=1` 설정이 필요합니다. 동영상 테스트에는 Pillow, 자막용 글꼴, FFmpeg와 FFprobe도 필요합니다. `DEMO_FFMPEG`에 신뢰할 수 있는 FFmpeg 실행 파일의 절대 경로를 지정하세요. 실행 후 건너뛴 항목이 있는지 확인하세요.

저장소 최상위 폴더에서 실행하세요. 커밋 이력 테스트에는 PATH에서 찾을 수 있는 Gitleaks가 필요합니다. 환경에 따라 `python` 대신 `python3`을 사용하세요.

```sh
python -B skills/github-publish/scripts/publish.py --help
python -B -m unittest discover -s skills/github-publish/tests -v
```

도움말에는 `init`, `export`, `check`, `record` 네 가지 명령이 표시됩니다. 테스트는 가상 자료와 임시 로컬 Git 저장소를 사용하며 GitHub에 푸시하지 않습니다. 하드 링크와 로컬 Git 전송이 가능한 환경이 필요합니다.

| 결과 | 다음 단계 |
| --- | --- |
| `local-copy-only` | 선택한 파일만 로컬에 복사했으며 업로드하지 않았습니다. |
| `preview-only` | 로컬 미리보기입니다. 선택한 파일, 민감한 내용과 승인 범위를 확인합니다. |
| `review-needed` | 종료 코드 3입니다. 커밋, 변경 사항, 경고와 검토용 해시를 확인합니다. 자동으로 승인하지 않습니다. |
| `matched` | 검토한 내용과 일치합니다. 원격 저장소를 수정하기 전에 권한과 브랜치를 다시 확인합니다. |
| `blocked` | 게시를 중단하고 로컬에서 원인을 해결한 뒤 다시 검사합니다. |

## 안전하게 사용하기

- 자동 검사만으로 민감한 정보가 삭제되지는 않습니다. 설정, 금지 문구, 초안과 보고서는 원본 및 게시 폴더 밖에 보관하세요.
- 민감한 프로젝트를 처음 공개할 때는 `--require-scanner`로 검사를 필수로 설정하세요. Git 이력, 바이너리, 이미지와 메타데이터는 별도로 확인하세요. 병합 이력, 서브모듈과 Git LFS는 추가 검토가 필요합니다.
- 여러 커밋을 순서대로 검사하려면 Gitleaks와 `--linear`를 사용하세요. 중간에 삭제한 파일과 이전 커밋 메시지도 검사합니다. 매번 파일 해시를 확인하며 검증된 기준에서 경로와 내용이 그대로인 파일만 기존 검사 결과를 재사용할 수 있습니다. `--full`로 모두 다시 검사할 수 있습니다.
- 첨부 파일은 별도로 확인합니다. APK 리소스 이름이 대소문자만 다를 때는 신뢰할 수 있는 Android SDK Build Tools와 Java로 서명과 리소스 표를 검증해야 합니다. 일반 ZIP 파일의 대소문자 충돌은 게시를 중단시킵니다.
- 실제 게시 결과를 GitHub에서 다시 확인한 뒤에만 기록합니다. 로컬 기록은 게시 권한을 부여하지 않습니다.
- 문제를 신고할 때는 최소한의 가상 예시와 민감한 정보를 제거한 오류 메시지만 첨부하세요. 토큰, 개인 파일명, 실제 데이터와 검사 보고서 원문은 공개 게시판에 올리지 마세요.

[변경 기록(중국어)](docs/CHANGELOG.md) · [MIT 라이선스](LICENSE)
