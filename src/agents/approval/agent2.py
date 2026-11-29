from pathlib import Path

from src.utils.file import load_data

ROOT_DIR = Path(__file__).resolve().parents[3] / "docs" / "sampledata"
# Happening json data object count
HAPPENING_DATA = load_data(ROOT_DIR / "happenings.json")
USER_DATA = load_data(ROOT_DIR / "users.json")

PROMPT_DIR = Path(__file__).parent / "prompts"
SYSTEM_PROMPT = load_data(PROMPT_DIR / "system_prompt.json")

if __name__ == "__main__":
    print(len(HAPPENING_DATA))
    print(len(USER_DATA))
    # print(USER_DATA)
    # print(SYSTEM_PROMPT)
