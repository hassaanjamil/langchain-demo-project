import json


def load_data(file_path):
    """Read and return the content of the file path"""
    return json.loads((file_path).read_text(encoding="utf-8"))
