# PyInstaller runtime hook: FMOD is left out of the .exe, but UnityPy imports
# fmod_toolkit as soon as its exporters load. The builder never calls it.
import sys
import types

sys.modules["fmod_toolkit"] = types.ModuleType("fmod_toolkit")
