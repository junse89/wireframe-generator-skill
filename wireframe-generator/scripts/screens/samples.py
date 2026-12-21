"""Repeatable, fictional values for review tables."""
from datetime import date, timedelta
import re

VALUES = {
    "name": ("김가람", "이도담", "박새봄", "최해솔", "정나래", "한마루"),
    "department": ("기획팀", "운영팀", "지원팀", "품질팀", "개발팀", "총무팀"),
    "site": ("본사", "공장", "연구소"),
    "status": ("대기", "진행 중", "완료", "보류"),
    "boolean": ("예", "아니요"),
}

PATTERNS = (
    ("email", r"이메일|메일 주소|email"), ("phone", r"전화|연락처|휴대폰|phone|tel\b"),
    ("extension", r"내선|extension"), ("department", r"부서|소속|department|team"),
    ("site", r"사업장|근무지|지역|site|location"), ("date", r"날짜|일자|등록일|신청일|입사일|date|joined"),
    ("status", r"상태|status"), ("amount", r"금액|가격|비용|amount|price|cost"),
    ("count", r"수량|인원|건수|count|quantity|qty"), ("name", r"^이름$|성명|신청자|담당자|작성자|직원명|^name$|assignee"),
    ("code", r"번호|코드|code|^id$"),
)

KINDS = frozenset(VALUES) | {"text", "date", "email", "phone", "extension", "amount", "count", "code"}


def kind_of(column):
    if "kind" in column:
        return column["kind"]
    keys = (column["label"], column["id"].replace("-", " "))
    return next((kind for kind, pattern in PATTERNS
                 if any(re.search(pattern, key, re.IGNORECASE) for key in keys)), "text")


def cell(column, index):
    kind = kind_of(column)
    number = index + 1
    if column.get("choices"):
        values = column["choices"]
        return values[index % len(values)]
    if kind in VALUES:
        values = VALUES[kind]
        return values[index % len(values)]
    if kind == "date":
        return (date(2025, 3, 3) + timedelta(days=index * 2)).isoformat()
    if kind == "email":
        return f"sample{number:02d}@example.com"
    if kind == "phone":
        return f"010-0000-{number:04d}"
    if kind == "extension":
        return str(9000 + number)
    if kind == "amount":
        return f"{12500 * number:,}원"
    if kind == "count":
        return str(number)
    if kind == "code":
        return f"DEMO-{number:03d}"
    return f"{column['label']} 예시 {number:02d}"


def table_rows(block):
    return [{column["id"]: cell(column, index) for column in block["columns"]}
            for index in range(block.get("sampleCount", 6))]
