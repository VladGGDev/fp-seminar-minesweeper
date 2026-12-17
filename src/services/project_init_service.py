"""
Starts the app: reads settings.properties, builds the repository and the game service, runs the chosen UI.
"""
import os

from src.domain.properties_reader import PropertiesReader, PropertiesFileError
from src.repository.settings import build_repository
from src.services.game_service import GameService

UI_TYPES = {"cli": "cli", "console": "cli", "gui": "gui"}


class ProjectInitServices:
    def __init__(self, properties_file_path: str) -> None:
        """:raises PropertiesFileError: the file is missing or malformed"""
        self._reader = PropertiesReader(properties_file_path)

    def get_ui_type(self, override: str | None = None) -> str:
        """
        :param override: ui type given on the command line, wins over the file
        :return: "cli" or "gui"
        :raises PropertiesFileError: no ui type, or an unknown one
        """
        ui = override or self._reader.get("ui")
        if not ui:
            raise PropertiesFileError("No ui type declared")
        if ui not in UI_TYPES:
            raise PropertiesFileError(f"Ui type has an incorrect value: {ui} (use cli or gui)")
        return UI_TYPES[ui]

    def build_service(self) -> GameService:
        """A game service using the repository from the settings (game_file is relative to the settings file)."""
        base_dir = os.path.dirname(os.path.abspath(self._reader.file_name))
        return GameService(build_repository(self._reader, base_dir))

    def run(self, ui_override: str | None = None) -> None:
        ui = self.get_ui_type(ui_override)
        # UIs are imported here so the console version doesn't need tkinter
        if ui == "cli":
            from src.ui.console import CLI
            CLI(self.build_service()).run_ui()
        else:
            # shortcut: the GUI still has its own game logic, switch it to build_service() when it's rewritten
            from src.ui.gui import GUI
            GUI().run()
