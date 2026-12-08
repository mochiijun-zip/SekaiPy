"""`--selftest LOG`: compile a tiny generated chart, to check that a packaged build works."""

from __future__ import annotations

import os
import subprocess
import tempfile
import traceback

import deps

SUS = (
    '#REQUEST "ticks_per_beat 480"\n#00002: 4\n#BPM01: 120\n#00008: 01\n'
    "#00112: 14\n#00113: 00140000\n#00214: 14141414\n"
)


def _compile(app_class, folder: str) -> None:
    from PIL import Image

    import encode

    problems = deps.problems()
    if problems:
        raise RuntimeError("; ".join(problems))
    chart, jacket, alt_jacket, audio = (
        os.path.join(folder, n) for n in ("t.sus", "a.png", "b.png", "s.wav")
    )
    with open(chart, "w", encoding="utf-8") as f:
        f.write(SUS)
    Image.new("RGB", (900, 900), "red").save(jacket)
    Image.new("RGB", (900, 500), "blue").save(alt_jacket)
    subprocess.run(
        [deps.FFMPEG, "-loglevel", "error", "-y", "-f", "lavfi", "-i", "sine=d=10",
         "-ar", "44100", "-ac", "2", audio],
        check=True,
    )  # fmt: skip

    app = app_class()
    app.jacket.set(jacket)
    app.track.set(audio)
    app.track_pre.set(audio)
    app.chart_rows[0].path.set(chart)
    for var in (app.title_t, app.charter, app.lyricist, app.composer, app.arranger,
                app.artist, app.vocals, app.default_vocal_name):  # fmt: skip
        var.set("selftest")
    app._add_alt_vocal()
    alt = app.alt_vocals[0]
    alt.name.set("alt")
    alt.vocals.set("alt")
    alt.audio.set(audio)
    alt.preview.set(audio)
    alt.jacket.set(alt_jacket)
    app.update()
    data = app._collect()
    if not data:
        raise RuntimeError("the test project did not validate")
    outputs = encode.compile_chart(data, deps.BASES, os.path.join(folder, "out"), log=lambda m: None)

    import gs6_import

    restored = os.path.join(folder, "restored")
    gs6_import.extract(outputs[0], restored)
    app._use_import_folder(restored)
    app._load_import_folder()
    if not app._collect():
        raise RuntimeError("the imported .gs6 did not validate")
    app._import_tmp = None  # the folder is removed with the test folder
    app.destroy()


def run(app_class, log_path: str) -> int:
    try:
        with tempfile.TemporaryDirectory() as folder:
            _compile(app_class, folder)
        result, code = "OK", 0
    except BaseException:
        result, code = traceback.format_exc(), 1
    with open(log_path, "w", encoding="utf-8") as f:
        f.write(result)
    return code
