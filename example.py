"""Create tiny, original build fixtures in a new directory."""

from pathlib import Path
from zipfile import ZipFile

root = Path("builds")
root.mkdir()
for name, text in [("before", "Harbour"), ("after", "Harbor")]:
    with ZipFile(root / (name + ".zip"), "x") as z:
        z.writestr("en/title.txt", text)
        z.writestr("config.json", "{}")
