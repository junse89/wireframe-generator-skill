# 화면 정의 JSON v1

최상위에는 `version: 1`, `id`, `title`, `screens`가 필요하다. 선택 항목은 `titleSource`, `notes`(문자열 배열), `roles`, `layout`이다. ID는 소문자 영문으로 시작하고 소문자 영문·숫자·하이픈으로 구성한다.

- `roles`는 생략하거나 `[]`, `["user"]`, `["admin"]`, `["user", "admin"]` 중 하나를 사용한다. 두 역할이 있을 때만 전환 버튼을 표시한다. `layout`은 `sidebar` 또는 `top-tabs`이며 기본은 `sidebar`다.
- 화면은 `id`, `title`, `blocks`가 필수다. `group`, `roles`, `description`, `modals`는 선택이다. 같은 `group`을 가진 화면은 사이드바의 한 메뉴 그룹이 된다.
- 모달은 `id`, `title`, `blocks`가 필수다. `roles`와 `description`을 선택할 수 있다.
- Description 항목은 `text`, 선택 `target`과 `roles`를 받는다. `target`은 해당 화면 또는 모달의 블록 ID다. 대상이 없으면 No에 대시를 표시한다.
- 모든 블록에 `id`, `type`이 필요하다. `title`, `roles`는 선택이다. 같은 화면에서는 모달과 메인 화면을 통틀어 블록 ID가 고유해야 한다.

블록별 데이터 구조

- `text` → `text` 문자열
- `list`, `timeline`, `metrics`, `detail` → `items` 배열. 각 항목은 `label`과 선택 `value` 문자열
- `tree` → `items` 배열. 각 항목은 `label`과 선택 `value`, `children` 배열
- `table` → `columns` 배열(각 `id`, `label`), `rows` 배열(열 ID를 키로 쓰는 문자열 객체). `searchable`과 `editable`은 선택 불리언. `editableRoles`이 있으면 지정 역할에서만 행 추가·수정·삭제가 가능하다. 실질적으로 읽기 전용인 열이나 모달은 사용자 권한용 별도 블록으로 작성한다.
- `form` → `fields` 배열(각 `id`, `label`, 선택 `type`, `required`, `options`, `value`). 타입은 `text`, `textarea`, `date`, `number`, `select`, `checkbox`. select의 `options`는 문자열 배열. checkbox의 `value`는 불리언, 나머지는 문자열. `submitLabel`을 선택할 수 있다. 입력값은 저장 상태에 반영한다.
- `actions` → `actions` 배열(각 `label`, `kind`, 선택 `roles`). `navigate`의 `target`은 화면 ID, `modal`의 `target`은 현재 화면의 모달 ID다. `notice`는 `message`를 표시한다.

화면 예시는 [장비 대여](../examples/equipment.spec.json)에 있다.
