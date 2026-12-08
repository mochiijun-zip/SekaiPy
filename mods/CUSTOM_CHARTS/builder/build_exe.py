"""Build the standalone program into dist/SekaiPy (run on the system you build for)."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys

import autosetup
import deps

NAME = "SekaiPy"


def main() -> None:
    os.chdir(deps.HERE)
    subprocess.check_call(
        [sys.executable, "-m", "pip", "install", "-U", "-r", "requirements.txt", "pyinstaller"]
    )
    command = [sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean", "--windowed", "--name", NAME]
    for package in ("UnityPy", "rg_converters", "cricodecs", "archspec", "tpk_ar"):
        command += ["--collect-all", package]
    for package in ("rg-converters", "cricodecs"):  # deps.py checks their versions
        command += ["--copy-metadata", package]
    # FMOD is proprietary and only used to export audio, which the builder never does
    for module in ("fmod_toolkit", "pyfmodex"):
        command += ["--exclude-module", module]
    subprocess.check_call(command + ["--runtime-hook", "no_fmod_hook.py", "main.py"])

    folder = os.path.join(deps.HERE, "dist", NAME)
    shutil.copytree("bases", os.path.join(folder, "bases"), dirs_exist_ok=True)
    shutil.copy("README.md", folder)
    shutil.copy(os.path.join("..", "..", "..", "LICENSE"), folder)
    if os.name == "nt":
        autosetup.install_ffmpeg(folder)
    print("Done:", folder)


if __name__ == "__main__":
    main()
