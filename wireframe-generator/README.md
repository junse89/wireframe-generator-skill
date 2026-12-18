# 범용 와이어프레임 생성 스킬

여러 기획문서와 참고 화면을 검토해 브라우저에서 열 수 있는 단일 HTML 와이어프레임을 만듭니다. 호출한 AI가 자료를 해석하고 화면 정의를 작성하며, Python이 문서 텍스트 추출, 화면 정의 검증, HTML 생성과 수정에 필요한 상태 보존을 담당합니다. 기본 레이아웃은 접이식 좌측 메뉴, 문서 제목, 중앙 화면, 우측 Description과 Comment로 구성됩니다.

공통 디자인은 폴리미래 조직도·연락처 와이어프레임의 흰색 헤더, 남색 제목, 회색 테이블 머리글과 파란 번호 표시를 따릅니다. `기획서 패널 접기`로 작업 영역을 넓힐 수 있으며, 작은 화면에서는 메인 화면 아래에 Description과 Comment를 배치합니다.

## 폴더와 파일

- `SKILL.md`는 AI가 따르는 생성·수정·검증 절차입니다.
- `agents/`에는 Codex에 표시하는 이름과 호출 설정이 있습니다.
- `scripts/`에는 명령 진입점 `main.py`, 문서 추출기 `extractors.py`, 조건·스키마 검증기 `spec.py`, HTML 조립·상태 보존 모듈 `storage.py`가 있습니다.
- `rules/`에는 문서 통합, 권한, 화면 작성, 개인정보, 저장·검증 규칙이 있습니다.
- `schemas/`에는 모델이 생성하는 JSON의 필드와 블록별 입력 규격이 있습니다.
- `templates/`의 `base.html`과 `style.css`는 공통 화면을, `blocks.js`는 화면 유형별 렌더링을, `runtime.js`는 탐색·역할·Comment·저장을 담당합니다.
- `examples/`에는 가상 장비 대여 요구사항, 회의 결정 사항과 그에 대응하는 화면 정의가 있습니다.
- `tests/`에는 생성·수정·검증 테스트와 브라우저 저장·재열기 회귀 테스트가 있습니다.
- `working/`과 `output/`은 사용 시 생성하는 작업 경로 예시입니다. 실제 문서, 중간 화면 정의, 완성 HTML은 사용 프로젝트에 보관합니다.

## 설치와 호출

내려받은 전체 폴더를 Codex의 사용자 스킬 디렉터리 `~/.agents/skills/wireframe-generator/` 또는 프로젝트의 `.agents/skills/wireframe-generator/`에 배치합니다. 폴더 바로 아래에 `SKILL.md`와 `scripts/` 등이 있어야 합니다. 목록에 표시되지 않으면 Codex를 다시 실행합니다. [Codex 공식 스킬 안내](https://learn.chatgpt.com/docs/build-skills)

GitHub에서 Codex 설치 기능으로 내려받을 때는 저장소 안에 `wireframe-generator/` 폴더를 두고, `$skill-installer`에 저장소 주소와 스킬 경로 `wireframe-generator`를 전달합니다. 저장소 루트에 `SKILL.md`를 두는 구성이라면 ZIP 다운로드나 코드 복제로 폴더를 받은 뒤 위 경로에 배치할 수 있습니다.

기획문서와 회의록을 함께 첨부하고 다음처럼 호출합니다.

> $wireframe-generator 첨부한 기획서와 확정 회의록으로 와이어프레임을 만들어줘. 문서에 있는 메뉴 그룹과 역할을 적용하고, 파일을 output에 저장해줘.

이 패키지는 Codex 호출용 설정과 공통 Python 명령을 제공합니다. Claude·Gemini에서 활용하려면 해당 환경에서 스킬 리소스를 전달하고 Python 실행을 지원하는지 확인해야 합니다. Python을 실행할 수 없는 환경에서는 모델이 화면 정의를 만든 뒤 그 JSON을 Python이 있는 환경에 전달할 수 있습니다.

## 실행 환경

Python 3.10 이상이 필요합니다. JSON에서 HTML을 생성하거나 검사하는 작업은 표준 라이브러리로 동작합니다. Word·PDF·Excel·PowerPoint 추출 기능을 쓸 때는 다음 명령으로 추가 패키지를 설치합니다.

```sh
python -m pip install -r requirements.txt
```

Codex가 제공하는 번들 Python이 있으면 해당 실행기의 경로를 사용할 수 있습니다. Node.js를 설치하면 HTML 검증에 JavaScript 문법 검사가 포함됩니다.

## 명령과 옵션

아래 예시는 스킬 폴더에서 실행합니다. 다른 작업 폴더에서 실행할 때는 `scripts/main.py`의 절대 경로를 지정하고 입력·출력 경로를 작업 폴더 기준으로 지정합니다.

```sh
python scripts/main.py extract examples/equipment-requirements.md examples/equipment-decisions.txt --output working/sources.json
python scripts/main.py generate examples/equipment.spec.json --output output/equipment.html
python scripts/main.py validate output/equipment.html --require-node
python scripts/main.py inspect output/equipment.html --output working/equipment.spec.local.json
python scripts/main.py revise output/equipment.html working/equipment.spec.local.json --output output/equipment-v2.html
```

- `extract`는 나열한 파일마다 텍스트, 위치, 추출 제한을 JSON으로 기록합니다. 실패한 파일도 목록과 원인을 남깁니다.
- `generate`는 모델이나 사람이 작성한 화면 정의 JSON으로 HTML을 생성합니다.
- `inspect`는 HTML에 포함된 화면 정의를 JSON으로 꺼냅니다.
- `revise`는 기존 검토본에 수정된 화면 정의를 적용합니다. ID가 유지된 화면·역할·모달의 Comment와 호환되는 표·폼 입력값을 보존합니다. 화면이나 역할을 삭제하면 그 조합의 상태도 제거되므로 기존 검토본을 보관하세요. 이미 편집된 표는 저장본 행을 우선 적용합니다.
- `validate`는 화면 정의, 상태 JSON, 중복 ID와 JavaScript 문법을 검사합니다. 브라우저 실행 시험은 별도로 실시합니다.
- `--output FILE`은 결과 파일 전체 경로입니다. `--force`를 지정하면 다른 경로에 있는 기존 출력 파일을 덮어쓸 수 있습니다.
- `--layout auto|sidebar|top-tabs`는 생성·수정 시 메뉴 배치를 선택합니다. `auto`는 화면 정의의 값을 따르며 값이 없으면 `sidebar`입니다.
- `--role auto|none|user|admin|both`는 생성·수정 시 적용합니다. `auto`는 화면 정의를 따르며, 수정할 때는 기존에 설정한 역할 미리보기 제한도 유지합니다. `none`은 권한 없는 정의에서, `both`는 두 역할이 정의된 경우에 사용합니다. `user`와 `admin`은 이미 정의된 역할로 미리보기를 고정합니다. 역할 숨김은 화면 검토용이며 HTML에는 원본 화면 정의가 포함됩니다.
- `--require-node`를 주면 Node.js 문법 검사까지 통과해야 성공합니다. 각 명령의 `--help`에서 옵션을 확인할 수 있습니다.

### 지원 자료와 화면

텍스트 추출은 UTF-8 Markdown·TXT·CSV·TSV 및 DOCX·PDF·XLSX·PPTX를 지원합니다. 스캔 PDF와 참고 이미지의 텍스트 및 배치는 호출한 AI가 원본을 검토합니다. 문서 간 충돌이나 추론 사항은 화면 정의의 `notes`에 기록할 수 있습니다.

표, 목록, 폼, 상세, 트리, 지표, 타임라인, 텍스트, 이동·모달·안내 동작을 조합할 수 있습니다. 실제 업무 흐름은 문서에 맞춰 모델이 조립합니다. API 키나 별도 AI 연결 옵션이 필요하지 않습니다. 가명 데이터 사용도 화면 정의 작성 단계에서 적용합니다.

### 결과와 수정

최종 HTML 하나를 공유할 수 있습니다. 화면이나 역할을 옮겨도 Comment가 유지되며 모달 Comment는 별도로 기록됩니다. 상단 **다른 이름으로 저장**에서 파일명을 입력하면 현재 Comment와 표·폼의 입력 데이터가 포함된 HTML을 브라우저가 다운로드합니다. 저장 경로와 중복 파일명 처리에는 브라우저 설정이 적용됩니다.

수정 요청에는 되도록 Comment와 데이터가 들어 있는 최신 검토본을 첨부합니다. 스킬 도입 전에 만든 HTML을 그대로 읽어 수정하려면 먼저 화면 구조를 새 화면 정의로 변환해야 합니다.

## 테스트

```sh
python -m unittest discover -s tests -v
node tests/browser.cjs output/equipment.html
```

브라우저 테스트는 Node.js, Playwright와 실행 가능한 Chromium을 사용합니다. 환경 변수 `WIREFRAME_BROWSER`에 브라우저 실행 파일을, 필요하면 `WIREFRAME_PLAYWRIGHT`에 설치된 Playwright 모듈 경로를 지정합니다. 테스트는 임시 폴더에 다운로드를 만들고 종료 시 정리합니다.

## GitHub에 올릴 파일

이 폴더의 코드, 템플릿, 규칙, 가상 예제를 올립니다. 기획문서 원본, 고객 자료, 화면 정의 초안, 코멘트가 포함된 검토본 등은 작업 프로젝트에 보관하세요. `.gitignore`는 예시 작업 경로와 캐시를 제외합니다.
