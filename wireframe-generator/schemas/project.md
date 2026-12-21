# 화면 정의 JSON v1

최상위에는 `version: 1`, `id`, `title`, `screens`가 필요하다. 선택 항목은 `titleSource`, `notes`(화면에 표시되지 않는 문자열 배열), `roles`, `roleLabels`, `layout`이다. ID는 소문자 영문으로 시작하고 소문자 영문·숫자·하이픈으로 구성한다.

- `roles`는 기획된 역할 ID의 배열이며 전환 버튼의 순서를 정한다. 역할이 둘 이상이면 전환 버튼을 표시한다. `roleLabels`는 역할 ID와 버튼 이름의 대응표다. 예를 들어 `roles: ["user", "admin", "vendor"]`와 `roleLabels: {"vendor": "업체 화면"}`을 함께 쓴다. `user`와 `admin`은 기본 이름으로 `사용자 화면`과 `관리자 화면`을 사용하며, 추가 역할은 이름이 필요하다. `auto`, `all`, `none`, `both`, `default`는 예약된 역할 ID다. `layout`은 `sidebar` 또는 `top-tabs`이며 기본은 `sidebar`다.
- 화면은 `id`, `title`, `blocks`가 필수다. `group`, `roles`, `description`, `modals`는 선택이다. 같은 `group`을 가진 화면은 사이드바의 한 메뉴 그룹이 된다.
- 모달은 `id`, `title`, `blocks`가 필수다. `roles`와 `description`을 선택할 수 있다.
- Description 항목은 `text`, 선택 `target`과 `roles`를 받는다. `target`은 해당 화면 또는 모달의 블록 ID다. 대상이 없으면 No에 대시를 표시한다.
- 모든 블록에 `id`, `type`이 필요하다. `title`, `roles`는 선택이다. 같은 화면에서는 모달과 메인 화면을 통틀어 블록 ID가 고유해야 한다.

블록별 데이터 구조

- `text` → `text` 문자열
- `context-tabs` → `tabs` 배열(각 `id`, `label`)과 현재 화면을 가리키는 `current` ID. 목록 순서대로 탭 모양을 표시한다. 현재 위치를 강조하며 이 블록의 탭에는 이동을 연결하지 않는다.
- `list`, `timeline`, `metrics`, `detail` → `items` 배열. 각 항목은 `label`과 선택 `value` 문자열
- `tree` → `items` 배열. 각 항목은 `label`과 선택 `value`, `children` 배열
- `table` → `columns` 배열(각 `id`, `label`)과 선택 `rows`(열 ID를 키로 쓰는 문자열 객체 배열). `searchable`, `editable`, `sortable`로 기능을 켠다. `editableRoles`은 편집 역할 목록이다. `filterColumns`는 필터 대상 열 ID 배열, `pageSize`는 페이지당 행 수(0~100, 0은 페이지 구분 없음)다.
- 테이블 열의 `kind`는 `text`, `name`, `department`, `site`, `status`, `boolean`, `date`, `email`, `phone`, `extension`, `amount`, `count`, `code` 중 선택한다. `choices`는 자동 샘플에 사용할 값 배열이다. 헤더는 가운데에 정렬하고, 본문 기본값은 텍스트 왼쪽, 숫자와 날짜 가운데 정렬이다. 본문을 지정하려면 `align`에 `left`, `center`, `right` 중 하나를 사용한다.
- 행이 없는 테이블에는 기본 6개 샘플을 표시한다. `sampleCount`(0~30)로 개수를 조정하고, `sampleData: false` 또는 `sampleCount: 0`으로 빈 표를 표시한다. 정의된 행과 저장본의 편집 데이터가 우선한다.
- `form` → `fields` 배열(각 `id`, `label`, 선택 `type`, `required`, `options`, `value`). 타입은 `text`, `textarea`, `date`, `number`, `select`, `checkbox`. select의 `options`는 문자열 배열. checkbox의 `value`는 불리언, 나머지는 문자열. `submitLabel`을 선택할 수 있다. `submitTo: {"target": "테이블-ID", "mapping": {"열-ID": "필드-ID"}}`를 지정하면 제출 시 같은 화면의 표에 행을 추가한다.
- `actions` → `actions` 배열(각 `label`, `kind`, 선택 `roles`, `variant`). `navigate`는 화면 ID, `modal`은 현재 화면의 모달 ID를 `target`으로 받는다. `notice`는 `message`를 표시하고 `close`는 현재 팝업을 닫는다. `preview`는 버튼 모양만 표시하며 업무용 다운로드에 사용한다. `variant`는 `default`, `primary`, `danger` 중 하나다.

편집기에서 읽는 [JSON 스키마](project.schema.json)와 [업무 요청 화면 예시](../examples/requests.spec.json)를 함께 참조한다. 중복 ID, 역할 관계, 필드 연결 상태는 Python의 검증 명령이 추가로 확인한다.
