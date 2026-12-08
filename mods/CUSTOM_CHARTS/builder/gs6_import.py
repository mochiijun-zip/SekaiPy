"""Turn a compiled .chart.gs6 back into the files of an editable project."""

from __future__ import annotations

import json
import os
import zipfile

import encode

DIFFICULTIES = ("easy", "normal", "hard", "expert", "master", "append")


def _load_bundle(data: bytes):
    """Undo encode._encrypt_ab and open the AssetBundle."""
    import UnityPy

    UnityPy.config.FALLBACK_UNITY_VERSION = "2022.3.62f2"
    if data[:4] == b"\x10\x00\x00\x00":
        header = bytearray(data[4:132])
        for i in range(0, 128, 8):
            for j in range(5):
                header[i + j] ^= 0xFF
        data = bytes(header) + data[132:]
    return UnityPy.load(data)


def _text_assets(data: bytes) -> dict[str, bytes]:
    out = {}
    for obj in _load_bundle(data).objects:
        if obj.type.name == "TextAsset":
            asset = obj.read()
            out[asset.m_Name] = asset.m_Script.encode("utf-8", "surrogateescape")
    return out


def _shift(src: str, dst: str, lead: float) -> None:
    """Remove the `lead` seconds the compiler added (or give back what it cut)."""
    if lead > 0:
        audio_filter = f"atrim=start={lead},asetpts=PTS-STARTPTS"
    else:
        delay = int(-lead * 1000)
        audio_filter = f"adelay={delay}|{delay}"
    encode._ffmpeg(["-i", src, "-af", audio_filter, dst])


def _audio(data: bytes, dst: str, lead: float) -> None:
    from cricodecs import awb, hca

    acb = next(iter(_text_assets(data).values()))
    _, rows = encode._parse_utf(acb)
    waves = awb.load(rows[0]["AwbFile"][1])
    raw = dst + ".raw.wav"
    with open(raw, "wb") as f:
        f.write(hca.decode(bytes(waves.file_bytes(0))))
    if lead:
        _shift(raw, dst, lead)
        os.remove(raw)
    else:
        os.replace(raw, dst)


def _video(data: bytes, dst: str, lead: float) -> None:
    from cricodecs import usm

    movie = next(iter(_text_assets(data).values()))
    source = dst + ".usm"
    with open(source, "wb") as f:
        f.write(movie)
    streams = usm.demux(source)
    video = max((bytes(v) for v in streams.values()), key=len)
    raw = dst + ".m1v"
    with open(raw, "wb") as f:
        f.write(video)
    encode._ffmpeg(["-i", raw, "-ss", f"{max(lead, 0)}", "-an", "-c:v", "mpeg4", "-q:v", "2", dst])
    os.remove(raw)
    os.remove(source)


def extract(path: str, folder: str, log=lambda message: None) -> None:
    """Write ChartInfo.json, jacket, audio, charts and videos of `path` into `folder`.

    Only fixed file names are written, whatever the names inside the package are.
    """
    with zipfile.ZipFile(path) as z:
        names = set(z.namelist())
        if "ChartInfo.json" not in names:
            raise ValueError("ChartInfo.json not found: this is not a compiled chart")
        info = json.loads(z.read("ChartInfo.json").decode("utf-8"))
        ident = str(info.get("identifier") or "")

        def read(name: str) -> bytes:
            if name not in names:
                raise ValueError(f"the chart is missing {name}")
            return z.read(name)

        offset = int(info.get("offset_ms") or 0) / 1000
        lead = encode.LEAD_SILENCE_SECONDS + offset
        covers = [c for c in info.get("covers", []) if not c.get("default")]
        os.makedirs(os.path.join(folder, "covers"), exist_ok=True)

        log("Reading the jacket…")
        textures = {}
        for obj in _load_bundle(read(f"music/jacket/jacket_s_{ident}")).objects:
            if obj.type.name == "Texture2D":
                texture = obj.read()
                textures[texture.m_Name] = texture.image
        textures[f"jacket_s_{ident}"].save(os.path.join(folder, "jacket.png"))
        for c in covers:
            if c.get("has_jacket"):
                cid = int(c["id"])
                image = textures[f"jacket_s_{ident}_an_custom_{cid:02d}"]
                image.save(os.path.join(folder, "covers", f"cover_jacket_{cid}.png"))

        log("Decoding the audio…")
        _audio(read(f"music/long/{ident}_01"), os.path.join(folder, "track.wav"), lead)
        _audio(read(f"music/short/{ident}_01"), os.path.join(folder, "track_pre.wav"), 0)
        for c in covers:
            cid = int(c["id"])
            suffix = f"{ident}_{cid + 1:02d}"
            _audio(read(f"music/long/{suffix}"), os.path.join(folder, "covers", f"cover_{cid}.wav"), lead)
            _audio(read(f"music/short/{suffix}"), os.path.join(folder, "covers", f"cover_pre_{cid}.wav"), 0)

        log("Reading the charts…")
        scores = _text_assets(read(f"music/music_score/{ident}_01"))
        for entry in info.get("difficulties", []):
            diff = entry.get("difficulty")
            if diff in DIFFICULTIES:
                with open(os.path.join(folder, diff + ".json"), "wb") as f:
                    f.write(scores[diff])

        mv_lead = encode.MV_BLACK_SECONDS + offset + int(info.get("additional_mv_offset_ms") or 0) / 1000
        for kind, stem in (("original_mv", "mv"), ("sekai_mv", "2dmv")):
            name = f"live/2dmode/{kind}/{ident}"
            if name in names:
                log("Converting the music video…")
                _video(z.read(name), os.path.join(folder, stem + ".mp4"), mv_lead)

    info.pop("bundles", None)
    info.pop("platform", None)
    with open(os.path.join(folder, "ChartInfo.json"), "w", encoding="utf-8") as f:
        json.dump(info, f, ensure_ascii=False, indent=2)
