from src.domain.properties_reader import PropertiesReader, PropertiesFileError
from src.ui.console import CLI


class ProjectInitServices:
    def __init__(self, properties_file_path: str) -> None:
        self._reader = PropertiesReader(properties_file_path)
        
    def get_ui_type(self) -> str:
        if "ui" not in self._reader:
            raise PropertiesFileError("No ui type declared")
        return self._reader["ui"]
    
    def run(self) -> None:
        ui = self.get_ui_type()
        if ui == "cli":
            raise NotImplementedError()
        elif ui == "gui":
            CLI().run_ui()
        else:
            raise PropertiesFileError("Ui type has an incorrect value")
        