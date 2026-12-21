"""Compile view-specific presentation options for the browser renderer."""
from .forms import prepare_form
from .tables import prepare_table

PREPARERS = {"table": prepare_table, "form": prepare_form}


def prepare_screens(project):
    prepared = {}
    for screen in project["screens"]:
        for view in [screen, *screen.get("modals", [])]:
            for block in view["blocks"]:
                if block["type"] in PREPARERS:
                    key = f"{screen['id']}:{block['id']}"
                    prepared[key] = PREPARERS[block["type"]](block)
    return prepared
