# 범용 와이어프레임 생성 스킬

여러 기획문서와 참고 화면을 검토해 브라우저에서 열 수 있는 단일 HTML 와이어프레임을 만듭니다. 호출한 AI가 자료를 해석하고 화면 정의를 작성하며, Python이 문서 텍스트 추출, 화면 정의 검증, HTML 생성과 수정에 필요한 상태 보존을 담당합니다. 기본 레이아웃은 접이식 좌측 메뉴, 문서 제목, 중앙 화면, 우측 Description과 Comment로 구성됩니다.

공통 디자인은 폴리미래 조직도·연락처 와이어프레임의 흰색 헤더, 남색 제목, 회색 테이블 머리글과 파란 번호 표시를 따릅니다. `기획서 패널 접기`로 작업 영역을 넓힐 수 있으며, 작은 화면에서는 메인 화면 아래에 Description과 Comment를 배치합니다.

표 헤더와 숫자·날짜 값은 가운데에, 텍스트 값은 왼쪽에 정렬합니다. 페이지 이동은 표 아래 가운데에 배치하며 전체 건수는 생략합니다. 검색 항목명과 입력칸은 나란히 유지하고, 줄바꿈은 항목 단위로 이루어집니다. 화면에는 별도 기획 확인 사항 영역을 표시하지 않습니다.

헤더에는 기획 범위에 정의된 역할별 화면으로 전환하는 버튼을 표시합니다. 사용자·관리자·업체 화면이 있다면 세 버튼이 표시됩니다. 역할이 하나이거나 구분이 없으면 전환 버튼을 생략합니다. 기능과 권한은 기획문서의 최종 범위를 따릅니다.

기존 사이트 화면은 변경 대상과 새 기능을 이해하는 데 필요한 맥락을 중심으로 반영합니다. Excel·이미지·PDF 등 업무용 다운로드는 버튼으로 표시합니다. 공통 `다른 이름으로 저장`은 Comment와 검토 상태를 포함한 HTML 파일을 다운로드합니다.

## 폴더와 파일

- `SKILL.md`는 AI가 따르는 생성·수정·검증 절차입니다.
- `agents/`에는 Codex에 표시하는 이름과 호출 설정이 있습니다.
- `scripts/main.py`는 분석·생성·수정·검증의 진입점입니다. `storage.py`는 기존 HTML의 화면 정의 및 저장 상태를 읽고 수정본에 필요한 상태를 유지합니다.
- `scripts/extractors/`는 Word, PDF, Excel, PowerPoint, 텍스트·CSV를 형식별로 추출합니다. `scripts/analyzers/`는 제목·메뉴·권한·화면·범위 후보를 출처와 함께 정리합니다. 모델이 후보를 원문과 대조해 최종 화면을 정의합니다.
- `rules/`에는 공통 기획 분석, 테이블 데이터·레이아웃, 버튼·팝업·등록 연결 규칙이 있습니다.
- `schemas/`에는 JSON 스키마와 필드 설명이 있습니다. `scripts/spec.py`는 대상 연결, 중복 ID, 권한과 폼 필드 관계를 검증합니다.
- `scripts/screens/`는 테이블 열 형식과 샘플 행, 폼 표시 방식을 준비합니다. `scripts/renderers/html.py`가 템플릿과 데이터를 단일 HTML로 조립하고, `scripts/validators/html.py`가 생성 결과를 검사합니다.
- `templates/`는 HTML 기본 틀과 CSS를, `templates/components/`는 헤더·기획 패널·공통 DOM 도구·버튼을, `templates/screens/`는 표·폼·트리·목록 등의 표시 및 상호작용을 담당합니다. `runtime.js`와 `modal.js`가 탐색, 저장, 팝업과 검토 상태를 연결합니다.
- `examples/`에는 가상 장비 대여와 업무 요청 등 화면 정의가 있습니다. 업무 요청 예제에는 자동 샘플, 정렬, 상태 필터, 페이지 구분과 등록 동작이 포함되어 있습니다.
- `tests/`에는 생성·수정·검증 테스트와 브라우저 저장·재열기 회귀 테스트가 있습니다.
- `working/`과 `output/`은 사용 시 생성하는 작업 경로 예시입니다. 실제 문서, 중간 화면 정의, 완성 HTML은 사용 프로젝트에 보관합니다.

좌측 메뉴와 상단 탭은 `base.html`을 공유합니다. 테스트용 문서는 `tests/test_extractors.py`가 실행 시 임시 생성합니다.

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
python scripts/main.py analyze examples/equipment-requirements.md examples/equipment-decisions.txt --output working/evidence.json
python scripts/main.py generate examples/equipment.spec.json --output output/equipment.html
python scripts/main.py validate output/equipment.html --require-node
python scripts/main.py inspect output/equipment.html --output working/equipment.spec.local.json
python scripts/main.py revise output/equipment.html working/equipment.spec.local.json --output output/equipment-v2.html
```

- `extract`는 나열한 파일마다 텍스트, 위치, 추출 제한을 JSON으로 기록합니다. 실패한 파일도 목록과 원인을 남깁니다.
- `analyze`는 제목, 메뉴, 역할, 화면, 범위와 관련된 원문 후보를 뽑아 검토용 JSON을 만듭니다. 문서의 충돌 해석과 화면 선택은 호출한 모델이 원문을 읽고 결정합니다.
- `extract`와 `analyze`에 `--visual-dir working/references`를 추가하면 PPTX의 지원되는 내장 그림을 문서별 폴더에 추출하고 슬라이드 번호와 경로를 기록합니다. 모델이 원본과 추출 이미지를 함께 보며 기존 화면의 메뉴, 탭, 카드와 검색 필드를 확인합니다. [기존 화면 구성 규칙](rules/reference-ui.md)
- `generate`는 모델이나 사람이 작성한 화면 정의 JSON으로 HTML을 생성합니다.
- `inspect`는 HTML에 포함된 화면 정의를 JSON으로 꺼냅니다.
- `revise`는 기존 검토본에 수정된 화면 정의를 적용합니다. ID가 유지된 화면·역할·모달의 Comment와 호환되는 표·폼 입력값을 보존합니다. 화면이나 역할을 삭제하면 그 조합의 상태도 제거되므로 기존 검토본을 보관하세요. 이미 편집된 표는 저장본 행을 우선 적용합니다.
- `validate`는 화면 정의, 상태 JSON, 중복 ID와 JavaScript 문법을 검사합니다. 브라우저 실행 시험은 별도로 실시합니다.
- `--output FILE`은 결과 파일 전체 경로입니다. `--force`를 지정하면 다른 경로에 있는 기존 출력 파일을 덮어쓸 수 있습니다.
- `--layout auto|sidebar|top-tabs`는 생성·수정 시 메뉴 배치를 선택합니다. `auto`는 화면 정의의 값을 따르며 값이 없으면 `sidebar`입니다.
- `--role`은 생성·수정 시 적용합니다. `auto`는 화면 정의를 따르며 수정 시 기존 미리보기 제한도 유지합니다. `all`은 제한을 해제하고 정의된 화면을 모두 표시합니다. `none`은 역할이 없는 정의에서, `both`는 `user`와 `admin`만 있는 기존 정의에서 사용합니다. `vendor`처럼 정의된 역할 ID를 지정하면 해당 역할로 미리보기를 고정합니다. HTML에는 원본 화면 정의가 포함됩니다.
- `--require-node`를 주면 Node.js 문법 검사까지 통과해야 성공합니다. 각 명령의 `--help`에서 옵션을 확인할 수 있습니다.

### 지원 자료와 화면

텍스트 추출은 UTF-8 Markdown·TXT·CSV·TSV 및 DOCX·PDF·XLSX·PPTX를 지원합니다. 스캔 PDF와 참고 이미지의 텍스트 및 배치는 호출한 AI가 원본을 검토합니다. 문서 간 충돌이나 추론 사항은 화면 정의의 `notes`에 기록할 수 있습니다.

표, 목록, 폼, 상세, 트리, 지표, 타임라인, 텍스트, 이동·모달·안내 동작을 조합할 수 있습니다. 실제 업무 흐름은 문서에 맞춰 모델이 조립합니다. API 키나 별도 AI 연결 옵션이 필요하지 않습니다. 가명 데이터 사용도 화면 정의 작성 단계에서 적용합니다.

행이 없는 표에는 이름, 부서, 날짜, 상태, 금액 등 열 유형에 맞춰 기본 6건의 가상 데이터를 채웁니다. 기존 행은 유지됩니다. `sampleCount`로 개수를 정하고 `sampleData: false`로 빈 화면을 지정합니다. 전체 옵션과 실제 연결 예시는 [화면 정의](schemas/project.md)와 [업무 요청 예제](examples/requests.spec.json)를 참고하세요.

### 결과와 수정

최종 HTML 하나를 공유할 수 있습니다. 화면이나 역할을 옮겨도 Comment가 유지됩니다. 팝업은 배경을 어둡게 하지 않고 작업 영역에 표시됩니다. 오른쪽 기획서 패널이 팝업의 Description과 별도 Comment를 표시하며, 닫으면 원래 화면의 설명과 의견으로 돌아갑니다. 상단 **다른 이름으로 저장**에서 파일명을 입력하면 현재 Comment와 표·폼의 입력 데이터가 포함된 HTML을 브라우저가 다운로드합니다. 저장 경로와 중복 파일명 처리에는 브라우저 설정이 적용됩니다.

수정 요청에는 되도록 Comment와 데이터가 들어 있는 최신 검토본을 첨부합니다. 스킬 도입 전에 만든 HTML을 그대로 읽어 수정하려면 먼저 화면 구조를 새 화면 정의로 변환해야 합니다.

## 테스트

```sh
python -m unittest discover -s tests -v
python scripts/main.py generate examples/event.spec.json --output output/event.html
python scripts/main.py generate examples/requests.spec.json --output output/requests.html
node tests/browser.cjs output/equipment.html output/event.html output/requests.html
```

브라우저 테스트는 Node.js, Playwright와 실행 가능한 Chromium을 사용합니다. 환경 변수 `WIREFRAME_BROWSER`에 브라우저 실행 파일을, 필요하면 `WIREFRAME_PLAYWRIGHT`에 설치된 Playwright 모듈 경로를 지정합니다. 테스트는 임시 폴더에 다운로드를 만들고 종료 시 정리합니다.

## GitHub에 올릴 파일

이 폴더의 코드, 템플릿, 규칙, 가상 예제를 올립니다. 기획문서 원본, 고객 자료, 화면 정의 초안, 코멘트가 포함된 검토본 등은 작업 프로젝트에 보관하세요. `.gitignore`는 예시 작업 경로와 캐시를 제외합니다.
