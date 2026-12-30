"""Write `requirements.lock`, the packages of the image, from a folder of wheel files.

Run in `phase_1/pipeline`: `python container/lock.py FOLDER`.

New versions, with every command run in `phase_1/pipeline`:

1. Change `constraints.txt`.
2. Download the packages, with the new version of PyTorch for VERSION:

       python -m pip download --dest FOLDER --only-binary=:all: --implementation cp --python-version 3.12 --abi cp312
           --abi abi3 --abi none --platform manylinux_2_28_x86_64 --platform manylinux_2_17_x86_64
           --platform manylinux2014_x86_64 --platform any --extra-index-url https://download.pytorch.org/whl/cpu
           -c constraints.txt torch==VERSION+cpu botorch numpy pandas pydantic pyyaml scipy

   (one command, on one line)
3. `python container/lock.py FOLDER`
4. `zrt container build --wheels FOLDER`
5. `zrt container check --store`, because new versions can change the digits.
"""
from __future__ import annotations

import hashlib
import sys
from pathlib import Path

LEFT_OUT = {"colorama"}     # tqdm needs it on Windows only, and pip on Windows downloads it


def lock_lines(folder: Path) -> list[str]:
    """One line of the lock file for each package in `folder`, sorted by name."""
    packages: dict[str, str] = {}
    for wheel in sorted(folder.glob("*.whl")):
        name, version = wheel.name.split("-")[:2]
        name = name.lower().replace("_", "-")
        if name in LEFT_OUT:
            continue
        if name in packages:
            sys.exit(f"two wheels of the package {name} in {folder}: keep only one")
        checksum = hashlib.sha256(wheel.read_bytes()).hexdigest()
        packages[name] = f"{name}=={version.replace('%2B', '+')} --hash=sha256:{checksum}"
    if not packages:
        sys.exit(f"no wheel file in {folder}")
    return [packages[name] for name in sorted(packages)]


def main(arguments: list[str]) -> None:
    if len(arguments) != 1:
        sys.exit("usage: python container/lock.py FOLDER")
    lines = lock_lines(Path(arguments[0]))
    target = Path(__file__).resolve().with_name("requirements.lock")
    target.write_text("".join(line + "\n" for line in lines), encoding="utf-8", newline="\n")
    print(f"{len(lines)} packages written to {target}")


if __name__ == "__main__":
    main(sys.argv[1:])
