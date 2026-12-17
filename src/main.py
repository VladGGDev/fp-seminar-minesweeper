import os

from src.domain.exceptions import GameError
from src.services.project_init_service import ProjectInitServices

# settings.properties sits in the project root, next to the root main.py, whatever folder we run from
SETTINGS_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "settings.properties")


def main(argv=()) -> None:
    """:param argv: optional [cli|console|gui], overrides the ui from settings.properties"""
    try:
        ProjectInitServices(SETTINGS_FILE).run(argv[0] if argv else None)
    except GameError as err:
        raise SystemExit(f"Error: {err}")
