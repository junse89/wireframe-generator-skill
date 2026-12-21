"""Prepare form layout details without pre-filling user-entered fields."""


def prepare_form(block):
    wide = [field["id"] for field in block["fields"] if field.get("type") == "textarea"]
    return {"wideFields": wide}
