def read(path, add, notes):
    from pypdf import PdfReader

    for index, page in enumerate(PdfReader(path).pages, 1):
        content = page.extract_text()
        add(f"페이지 {index}", content)
        if not content or not content.strip():
            notes.append(f"페이지 {index}에서 텍스트를 읽지 못했습니다. 이미지를 확인하세요.")
