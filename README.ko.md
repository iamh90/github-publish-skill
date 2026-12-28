<p align="center"><img src="docs/logo.svg" alt="" width="68"></p>

<h1 align="center">GitHub 프로젝트 게시</h1>

<p align="center">GitHub에 도구를 올릴 때 개인 파일까지 함께 올라갈까 걱정되시나요?</p>

<p align="center">
  <a href="#codex에-설치하기"><img alt="Codex Skill" src="https://img.shields.io/badge/Codex-Skill-156f68"></a>
  <a href="skills/github-publish/references/local.md"><img alt="Python 3.10+" src="https://img.shields.io/badge/Python-3.10%2B-24649b"></a>
  <a href="skills/github-publish/references/github.md"><img alt="Git" src="https://img.shields.io/badge/Git-required-91452c"></a>
  <a href="LICENSE"><img alt="MIT License" src="https://img.shields.io/badge/license-MIT-555c82"></a>
</p>

<p align="center"><a href="README.md">简体中文</a> · <a href="README.en.md">English</a> · <strong>한국어</strong></p>

<p align="center"><strong><a href="#codex에-설치하기">설치</a></strong> · <a href="#로컬-미리보기">미리보기</a> · <a href="#데모가-필요한-경우">데모</a> · <a href="skills/github-publish/SKILL.md">게시 절차</a> · <a href="https://github.com/iamh90/github-publish-skill/issues">문의</a></p>

Codex에서 선택한 파일만 별도 폴더에 복사합니다. 업로드 전에 파일 목록과 민감한 정보 검사 결과를 확인할 수 있습니다.

## 로컬 미리보기

사진 이름을 한꺼번에 바꾸는 도구를 공유한다고 가정해 보세요. **공유용 폴더에는 설명서와 스크립트만 들어가고, 원본 사진과 개인 설정은 내 컴퓨터에 남습니다.**

[스킬 설치](#codex에-설치하기) 후 예제 프로젝트에서 Codex에 다음과 같이 요청하세요.

> $github-publish 스킬로 README.md와 rename.py만 골라 로컬에서 미리 보여 줘. 파일 목록과 주의할 점을 알려 줘. 저장소를 만들거나 업로드하지 마.

복사본에 `README.md`와 `rename.py`만 있고 `photos/` 폴더와 `.env` 파일은 없는지 확인하세요. 내보내기 결과가 `local-copy-only`이면 로컬 복사본만 만든 것입니다. 기준 커밋을 지정하지 않으면 검사 결과는 `preview-only`(미리보기)입니다.

**공개 전에 두 파일의 내용도 확인하세요.** 검사 과정에서 스크립트에 적힌 키나 개인정보가 자동으로 지워지지는 않습니다. 내용을 확인한 뒤 게시 여부를 결정하세요.

설명서만 있다면 [README.md 하나로 미리보기](docs/preview.svg)를 따라 해 보세요.

## 이 스킬로 할 수 있는 일

- **공개 범위 선택**　선택한 파일을 별도 폴더로 내보냅니다. 원본 프로젝트와 비공개 커밋 기록은 내 컴퓨터에 남습니다.
- **프로젝트 소개**　방문자가 가장 걱정하는 문제를 짧은 예시 하나로 설명합니다. 어떤 언어로 읽어도 필요한 조건을 확인할 수 있습니다.
- **게시 결과 확인**　승인한 변경 사항을 올린 뒤 GitHub에서 커밋과 파일을 다시 확인합니다. 릴리스는 다운로드 경로도 따로 확인합니다.

**이미 공개한 저장소**　방문자에게 보이는 내용만 점검할 수도 있습니다.

> $github-publish 스킬로 이 프로젝트의 GitHub 첫 화면을 읽기 전용으로 확인해 줘. 설치 안내와 최신 릴리스, 다운로드 링크가 공개된 소스와 일치하는지 알려 줘. 아무것도 수정하지 마.

## 언제 이 스킬을 쓰면 좋을까요?

**검토가 끝난 커밋만 올릴 때는 Git을 직접 사용하는 편이 간단합니다.** 비공개 프로젝트의 일부를 처음 공개한다면 Codex에서 다음 작업을 도울 수 있습니다.

| Git을 직접 사용할 때 | Git과 [게시 스킬](skills/github-publish/SKILL.md)을 함께 사용할 때 |
| --- | --- |
| 새 저장소를 만들고 파일을 하나씩 선택 | 지정한 파일만 내보내고 기존 비공개 이력은 제외 |
| [커밋할 변경 사항](https://git-scm.com/docs/git-diff)을 확인하고 필요한 검사 도구를 설정 | 기본 규칙으로 민감한 내용을 확인하고 사용 가능한 경우 Gitleaks도 실행 |
| README를 직접 작성하고 번역 | 기본으로 중국어와 영어 안내문을 작성하고 예시와 링크를 점검 |
| 커밋과 브랜치를 지정해 [푸시](https://git-scm.com/docs/git-push) | 검토한 내용과 일치하는지 확인하고 승인 후 푸시 |
| [원격 커밋](https://git-scm.com/docs/git-ls-remote)과 첫 화면을 직접 확인 | 게시된 커밋과 파일, 첫 화면을 확인한 다음 결과 기록 |

이미 [Git 훅](https://git-scm.com/docs/githooks)이나 자동화 절차가 있다면 일부 검사는 겹칠 수 있습니다. 어떤 파일을 공개해도 되는지는 두 경우 모두 사용자가 결정합니다.

## Codex에 설치하기

먼저 중국어로 된 [스킬 설명](skills/github-publish/SKILL.md)과 [로컬 검사 방법](skills/github-publish/references/local.md)을 읽어 보세요. [스킬 설치 도구](https://developers.openai.com/codex/skills/)를 지원하는 Codex에서 다음과 같이 요청하세요.

```text
$skill-installer https://github.com/iamh90/github-publish-skill/tree/main/skills/github-publish 에서 이 스킬을 설치해 줘.
```

직접 설치하려면 라이선스를 포함한 [github-publish 폴더](skills/github-publish) 전체를 이름 그대로 스킬 디렉터리에 복사하세요. 같은 이름의 스킬이 있다면 먼저 변경 사항을 비교하세요. Codex를 다시 시작한 뒤 `$github-publish`로 호출합니다.

Python 3.10 이상과 Git이 필요합니다. [Gitleaks 공식 릴리스](https://github.com/gitleaks/gitleaks/releases/tag/v8.30.1)에서 검사 도구를 받아 PATH에서 찾을 수 있도록 설정하는 것을 권장합니다. 저장소에 검사 도구와 GitHub 로그인 정보는 포함되어 있지 않습니다.

## 작업별 확인 범위

| 하려는 작업 | 확인하는 내용 |
| --- | --- |
| [기존 저장소 점검](skills/github-publish/references/github.md) | 계정, 공개 범위, 기본 브랜치, 커밋, 태그, 릴리스, 첨부 파일과 자동화 |
| [처음 공개하기](skills/github-publish/references/local.md) | 지정한 파일만 별도 폴더에 복사하고 기존 Git 이력을 제외한 상태에서 내용과 커밋 확인 |
| [변경 사항 동기화](skills/github-publish/references/github.md) | 실제 브랜치와 차이를 비교하고 유효한 검사 결과를 재사용하며 삭제나 충돌 여부 확인 |
| [프로젝트 소개 작성](skills/github-publish/references/showcase.md) | 기본으로 중국어와 영어를 제공하고 필요하면 언어 추가. 설치 절차, 예시와 링크 확인 |
| [릴리스 게시](skills/github-publish/references/release.md) | 버전, 릴리스 설명, 태그가 가리키는 커밋과 첨부 파일 검증. 게시 후 다운로드 확인 |

게시 전 검사와 데모 제작은 로컬에서 실행됩니다. 참고할 공개 자료도 허용된 경우에만 찾아봅니다. 저장소 생성, 푸시, 릴리스 게시에는 각각 권한이 필요하며 GitHub 연결이나 Git을 사용합니다.

### 게시 자료는 누가 만드나요?

아이콘, 동영상, 화면 캡처, 문구 편집과 번역은 현재 세션에서 사용할 수 있는 [전문 스킬](skills/github-publish/references/showcase.md#选择专业技能)을 작업별로 선택합니다. 알맞은 스킬이 없으면 에이전트가 직접 처리합니다. 특정 단계를 직접 처리하도록 요청할 수도 있습니다. 다른 스킬을 꼭 설치할 필요는 없습니다.

예를 들어 번역 스킬이 영어 안내문을 작성하면 에이전트가 파일명, 링크, 업로드 금지 조건을 확인합니다. 점검만 요청하면 자료를 만들지 않습니다. 스킬을 찾았다고 해서 결제, 파일 외부 전송, 결과 게시 권한까지 생기지는 않습니다.

### 프로젝트 첫 화면 구성

처음 공개하거나 소개를 다듬을 때는 같은 분야의 [공식 프로젝트와 평가가 높은 커뮤니티 프로젝트](skills/github-publish/references/benchmarks.md)를 참고합니다. 설치 방법, 첫 사용 예시와 제약을 어떻게 소개하는지 살펴보고 무엇을 반영했는지 설명합니다. 단순 파일 동기화에는 이 과정이 없습니다.

[첫 화면 작성 지침](skills/github-publish/references/showcase.md#仓库首页)에 따라 독자가 가장 걱정하는 문제를 먼저 짚고 [짧은 예시 하나](skills/github-publish/references/showcase.md#选择案例)로 답합니다. 사진이 유출될까 걱정하는 사람에게는 클릭 횟수보다 공유 폴더에 실제로 어떤 파일이 들어갔는지가 중요합니다. 결과를 먼저 보여 주고 따라 하는 방법은 뒤에 둡니다. 같은 효과를 보여 줄 수 있다면 더 간단한 예시를 고릅니다. 가상의 자료를 사용하고 개인 경험이나 내부 업무는 제외합니다. 게시 전에는 [언어별로 확인](skills/github-publish/references/showcase.md#读者检查)해 안내한 조건과 결과가 실제 버전과 일치하는지 봅니다.

**게시 전에 첫 화면을 다시 검사합니다.** 로컬 이미지를 지우고 README에 링크만 남기면 [게시 전 검사](skills/github-publish/references/local.md#首页自动回归检查)에서 중단합니다. 번역 표현이 달라도 독자가 필요한 작업을 수행할 수 있는지 확인합니다. 조건과 주의 사항은 명령 앞에, 예상 결과와 확인 방법은 바로 뒤에 적습니다. 결과가 명확하면 [선택 사항인 긴 로그](skills/github-publish/references/showcase.md#哪些内容可以折叠)는 접어 둘 수 있습니다.

처음 게시하거나 첫 화면을 다듬을 때는 기존 [프로젝트 아이콘](skills/github-publish/references/showcase.md#项目图标)을 우선 사용합니다. 아이콘이 없거나 새 디자인을 요청하면 핵심 기능을 반영해 제작합니다. 알맞은 스킬이 없으면 에이전트가 SVG 코드로 직접 그립니다. 모든 언어에서 같은 아이콘을 사용합니다. 점검만 요청하면 누락 사실만 알려 주며 미리보기는 로컬에 남습니다.

브라우저에서 핵심 기능을 체험할 수 있는 프로젝트라면 각 언어의 소개에 [체험 링크](skills/github-publish/references/showcase.md#在线体验)를 넣기 전에 방문자 권한으로 확인합니다. 체험 사이트를 만들거나 배포하려면 별도로 승인해야 합니다.

독자의 선택에 도움이 되면 [유사 도구 비교](skills/github-publish/references/showcase.md#同类工具对比)를 넣을 수 있습니다. 단순 동기화에서는 추가하지 않습니다.

### 데모가 필요한 경우

[표현 방식](skills/github-publish/references/showcase.md#选择展示方式)을 고를 때는 **자료를 빼면 핵심 기능을 이해하거나 결과를 확인하기 어려워지는지** 살펴봅니다. 버전 번호만 더 보여 주는 보고서 이미지는 생략할 수 있습니다. 화면 크기에 따른 배치 차이는 비교 이미지 한 장, 드래그에 따라 두 화면이 연동되는 모습은 짧은 애니메이션이 적합합니다. 여러 단계를 멈춰 가며 봐야 한다면 동영상을 고려합니다. 기존 자료도 다시 살펴보고 필요한 대체 텍스트와 복사 가능한 명령, 주의 사항을 유지합니다.

추천만 받거나 [로컬에서 미리보기 제작](skills/github-publish/references/demo.md)을 요청할 수 있습니다. 제작과 업로드는 별도 승인이 필요합니다. 저장소 동기화, 소개 수정, 릴리스 게시만으로는 데모 자료까지 업로드하지 않습니다.

**동영상 인코더가 없어도 되나요?** 브라우저에서 화면 캡처와 움직이는 WebP를 직접 만들 수 있습니다. MP4 제작에는 FFmpeg와 FFprobe가 필요합니다. 도구가 없으면 누락된 항목을 알려 주며 이미지나 애니메이션을 대신 선택할 수 있습니다.

## 요청 예시

> $github-publish 스킬로 이 프로젝트와 자주 쓰는 대안 하나를 README에서 비교해 줘. 같은 작업을 기준으로 누구에게 적합한지 근거와 함께 초안만 보여 줘.

> $github-publish 스킬로 이번 변경을 기존 저장소에 동기화해 줘. 관련 변경은 한 커밋으로 묶고 새 릴리스는 만들지 마.

> $github-publish 스킬로 각 언어의 프로젝트 소개를 다듬어 줘. 사용자가 가장 걱정하는 문제를 짧은 예시 하나로 설명하고 확인 방법도 적어 줘. 먼저 로컬에서 초안만 보여 줘.

새 프로젝트의 기본 언어는 중국어 간체와 영어입니다. 기존에 제공하던 언어와 링크는 유지합니다. 설정을 초기화할 때 `--language`를 여러 번 지정해 언어를 추가할 수 있습니다. 에이전트는 각 언어에 맞게 번역합니다. 스크립트는 선택한 언어를 기록하고 기존 안내문을 확인합니다. 번역 파일을 자동으로 추가하거나 삭제하지 않습니다. 지정 파일만 동기화할 때는 다른 문서를 그대로 둡니다.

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
