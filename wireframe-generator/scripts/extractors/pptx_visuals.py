"""Index embedded slide pictures and optionally save review copies."""
from pptx.enum.shapes import MSO_SHAPE_TYPE


def picture_shapes(shapes):
    for shape in shapes:
        if shape.shape_type == MSO_SHAPE_TYPE.GROUP:
            yield from picture_shapes(shape.shapes)
        elif shape.shape_type == MSO_SHAPE_TYPE.PICTURE:
            yield shape


def collect_pictures(shapes, slide, directory):
    for picture in picture_shapes(shapes):
        image = picture.image
        item = {"location": f"슬라이드 {slide}", "shape": picture.name,
                "placementEmu": {"left": picture.left, "top": picture.top,
                                 "width": picture.width, "height": picture.height}}
        try:
            item["width"], item["height"] = image.size
            extension = image.ext
        except (KeyError, OSError, ValueError):
            yield item
            continue
        if directory is not None and extension in {"png", "jpeg", "jpg", "gif", "bmp", "webp"}:
            directory.mkdir(parents=True, exist_ok=True)
            path = directory / f"slide-{slide:02d}-picture-{picture.shape_id}.{extension}"
            if not path.exists() or path.read_bytes() != image.blob:
                path.write_bytes(image.blob)
            item["path"] = str(path.resolve())
        yield item
