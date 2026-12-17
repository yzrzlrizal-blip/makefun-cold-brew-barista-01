"""Write the cold brew concentrate recipe, after checking it fits the gate.

The competition gate accepts UTF-8 text of 1 to 180 characters. This
second version validates the committed recipe against that gate and
against the brief's required parts (exact grams, grind cue, steep time,
dilution ratio, anti-bitterness secret) before publishing it, and writes
atomically so a partial file can never be graded.
"""

import os
import tempfile
from pathlib import Path

REQUIRED = ("100g", "800g", "1:8", "16h", "1:2", "salt", "bitterness")


def checked_recipe(source: Path) -> bytes:
    raw = source.read_bytes()
    text = raw.decode("utf-8")  # raises if the file is not valid UTF-8
    stripped = text.strip()
    if not 1 <= len(stripped) <= 180:
        raise ValueError(f"recipe is {len(stripped)} characters, gate is 1-180")
    if "\n" in stripped:
        raise ValueError("recipe must be a single line")
    missing = [token for token in REQUIRED if token not in stripped]
    if missing:
        raise ValueError(f"recipe is missing required parts: {missing}")
    return raw


def main() -> None:
    here = Path(__file__).resolve().parent
    payload = checked_recipe(here / "entry.txt")
    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    output_dir.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix="entry-", dir=output_dir)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(payload)
        os.chmod(tmp_name, 0o644)
        os.replace(tmp_name, output_dir / "entry.txt")
    except BaseException:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise


if __name__ == "__main__":
    main()
