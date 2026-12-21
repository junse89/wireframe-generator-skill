def read(path, add, notes, *, visuals=None, visual_dir=None):
    from pptx import Presentation
    from .pptx_visuals import collect_pictures

    for index, slide in enumerate(Presentation(path).slides, 1):
        title = slide.shapes.title
        for shape in slide.shapes:
            if shape.has_text_frame:
                add(f"슬라이드 {index}", shape.text,
                    "heading" if title is not None and title.shape_id == shape.shape_id else "text")
            if shape.has_table:
                content = "\n".join(" | ".join(cell.text for cell in row.cells) for row in shape.table.rows)
                add(f"슬라이드 {index} (표)", content, "table")
        if visuals is not None:
            visuals.extend(collect_pictures(slide.shapes, index, visual_dir))
