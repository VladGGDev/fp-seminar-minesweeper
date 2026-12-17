class PropertiesFileError(ValueError):
    """
    Error with the properties.settings file.
    """
    pass

def read_file(file_name) -> dict[str, str]:
    data: dict[str, str] = {}
    with open(file_name, "r") as f:
        for line in f.readlines():
            if len(line) == 0 or line[0] == "#" or line.isspace():
                continue
            key, val = line.split("=", 1)
            data[key.strip()] = val.strip()
    return data


class PropertiesReader:
    def __init__(self, file_name: str) -> None:
        self._file_name = file_name
        self._data: dict[str, str] = read_file(file_name)
    
    @property
    def file_name(self) -> str:
        return self._file_name
    
    def get(self, key: str) -> str | None:
        return self._data.get(key)
    
    def __getitem__(self, key: str):
        return self._data[key]
    
    def __iter__(self):
        return iter(self._data)
    
    def __contains__(self, item):
        return item in self._data