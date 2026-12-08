# SekaiPy

**GridlessSekai6 Custom Chart Builder (Mod)**, maintained by [mochiijun-zip](https://github.com/mochiijun-zip).

A modified version of the official [GridlessSekai6](https://github.com/UnknownSekai/GridlessSekai6) custom chart builder, with live jacket previews, a chart converter, more input formats, automatic setup and a fix for alternate vocal jackets.

> [!IMPORTANT]
> This is an unofficial fan project, provided for educational purposes. It is not affiliated with SEGA, Crypton Future Media or Colorful Palette, nor endorsed by the GridlessSekai6 authors. Only share songs, artwork and charts you have the right to share.

The builder lives in [`mods/CUSTOM_CHARTS/builder`](mods/CUSTOM_CHARTS/builder). The original game README is in [GRIDLESSSEKAI6.md](GRIDLESSSEKAI6.md).

## Contents

- [What this mod changes](#what-this-mod-changes)
- [Platform support](#platform-support)
- [Installation](#installation)
- [Quick start](#quick-start)
- [The tabs](#the-tabs)
- [Supported formats](#supported-formats)
- [Importing and exporting](#importing-and-exporting)
- [Troubleshooting](#troubleshooting)
- [Project layout](#project-layout)
- [Testing status](#testing-status)
- [Contributing](#contributing)
- [Credits and license](#credits-and-license)

## What this mod changes

| Change | Details |
| --- | --- |
| **Alt vocal jacket fix** | Compiling a chart with a custom jacket on an alternate vocal crashed with `AttributeError: ... 'stripped'` on current UnityPy releases. |
| **Jacket preview** | Live thumbnails for the main jacket and each alternate vocal, with a warning for non-square images. |
| **Converter tab** | Convert a single chart between formats using [rg-converters](https://pypi.org/project/rg-converters/). |
| **More chart inputs** | `.mmws`, `.ccmmws`, `.unchmmws`, `.pjsk` and `.bdon`. |
| **`.gs6` import** | Turn a compiled chart back into an editable project. |
| **Custom IDs** | Create a reproducible identifier from a name. |
| **Automatic setup** | Missing Python packages are installed at launch. On Windows, Python and FFmpeg can be fetched too. |

## Platform support

| Platform | Runs the builder | Plays the compiled chart |
| --- | --- | --- |
| Windows | Yes | n/a |
| Linux / macOS | Should work, with manual FFmpeg install | n/a |
| Android | No | Yes (`.android.chart.gs6`) |
| iOS | No | Yes (`.ios.chart.gs6`) |

Playing custom charts requires GridlessSekai6 **0.1.0-beta** or newer.

## Installation

Keep the whole builder folder together. The `bases/` folder is required.

### Windows (.exe, recommended)

1. Download `SekaiPy-windows-x64.zip` from the [releases page](https://github.com/mochiijun-zip/SekaiPy/releases).
2. Extract the **whole** zip.
3. Run `SekaiPy\SekaiPy.exe`. Python and FFmpeg are not needed.

The executable is not code-signed, so Windows SmartScreen may warn you. Choose **More info → Run anyway** only if you downloaded it from the page above.

To build it yourself, with Python 3.12 installed, run `python build_exe.py` inside the builder folder. The result is in `dist/SekaiPy/`.

### Windows (from source)

1. Double-click **`iniciar.bat`**.
2. Wait for the first-run setup (internet required). It:
   - installs Python 3.12 through `winget` if no Python 3.11 to 3.13 is found;
   - installs the packages in `requirements.txt` with `pip`;
   - downloads the [gyan.dev](https://www.gyan.dev/ffmpeg/builds/) FFmpeg build into the builder folder and verifies its SHA-256 checksum, if FFmpeg is not already available.

The messages printed by `iniciar.bat` are in Portuguese.

### Linux and macOS

1. Install Python 3.11 to 3.13 (with Tkinter) and FFmpeg (`ffmpeg` and `ffprobe`).
2. Create a virtual environment and launch:

```bash
python3 -m venv .venv
source .venv/bin/activate
python main.py
```

On some Linux distributions, the jacket preview also needs the system package `python3-pil.imagetk` when using the system Python.

### Manual setup

```bash
pip install -U -r requirements.txt
python main.py
```

## Quick start

1. **Files:** choose a jacket, the audio track and a preview of 45 seconds or less.
2. **Charts:** add 1 to 6 difficulties and set a level for each.
3. **Metadata:** fill in every field marked with `*`.
4. Click **Build .zip…** to save your editable project.
5. Click **Compile .chart.gs6…** to produce the Android and iOS files.
6. Import the file for your platform from the **Custom** tab in the game.

## The tabs

### Files

| Field | Notes |
| --- | --- |
| Jacket | Required. Resized to 740×740, so non-square images are stretched. |
| Audio track | Required. |
| Preview audio | Required, 45 seconds maximum. |
| Music videos | Optional, up to two (`ogmv`, `2dmv`). Accepts `.mp4`, `.mov`, `.mkv`, `.webm`, `.avi`, `.usm`. |

Audio accepts `.wav`, `.mp3`, `.flac`, `.ogg`, `.m4a`, `.aac` and `.opus`.

### Charts

Difficulties are `easy`, `normal`, `hard`, `expert`, `master` and `append`, each used once, with levels from 1 to 99. The combo count is calculated from the chart.

### Metadata

Required: Title, Charter, Lyricist, Composer, Arranger, Artist and Vocals.

- **`offset_ms`** shifts the chart timing for all difficulties. A chart's own offset (`#WAVEOFFSET`, `offset`, `bgmOffset`) is not used by the game, so set it here.
- **`additional_mv_offset_ms`** adds an extra offset to the music video.

### Vocals

Leave empty for a single-vocal song. Otherwise, name the default vocal, then give each alternate its own audio and preview. The alternate jacket is optional; without one, the preview shows the main jacket.

### Identity

The identifier (two version 4 UUIDs joined by `_`) names your chart. **Keep it** to update a published chart instead of creating a duplicate.

**Custom ID from a name:** type something like `yourname/songname` and click **Create ID**. The same name (ignoring letter case) always gives the same identifier. It stays in the UUID format, and anyone using the same name gets the same identifier.

### Converter

Pick a chart, choose the output format and click **Convert…**. Features that the output format cannot represent are lost, so keep your original file.

## Supported formats

| Format | Extension | Input | Converter output |
| --- | --- | :---: | :---: |
| SUS | `.sus` | ✅ | ✅ |
| USC | `.usc` | ✅ | ✅ |
| MikuMikuWorld | `.mmws` | ✅ | ✅ |
| MikuMikuWorld for Chart Cyanvas | `.ccmmws` | ✅ | ✅ |
| MikuMikuWorld for UntitledCharts | `.unchmmws` | ✅ | ✅ |
| Next SEKAI LevelData | `.json`, `.json.gz`, `.nsld`, `.gz` | ✅ | ✅ (`.json.gz`) |
| Chart Cyanvas LevelData | `.json`, `.json.gz`, `.gz` | ✅ | ✅ (`.json.gz`) |
| UntitledSekai LevelData | `.json.gz` | ❌ | ✅ |
| PJSK | `.pjsk` | ✅ | ❌ |
| BDON | `.bdon` | ✅ | ❌ |

**SUS rule:** when building, a `.sus` chart must have exactly one time-signature line, `#00002: 4` (4/4 at measure 0).

## Importing and exporting

| Action | Result |
| --- | --- |
| **Build .zip…** | Editable project. Share it or reopen it later. |
| **Import .zip…** | Restores every field from a project. |
| **Import .gs6…** | Rebuilds the project from a compiled chart (see below). |
| **Compile .chart.gs6…** | Playable `.android.chart.gs6` and `.ios.chart.gs6` files. |
| **Import from UntitledCharts…** | Downloads a level from [untitledcharts.com](https://untitledcharts.com). |
| **Import from CC Archive…** | Downloads a chart from [cc.milkbun.org](https://cc.milkbun.org). |

A `.gs6` import is not a copy of the original files: charts come back as LevelData (`.json`), audio as WAV decoded from the compressed game audio, jackets at 740×740 and videos re-encoded. Recompiling loses a little more quality, so keep the original `.zip` when you have it. Only import and share charts you have permission to use.

After an online import, check the preview audio and fill in the remaining required fields.

## Troubleshooting

| Problem | Solution |
| --- | --- |
| `ffmpeg was not found` | Install FFmpeg, or copy `ffmpeg` and `ffprobe` next to `main.py`. |
| Package installation fails | Check your connection, then run `pip install -U -r requirements.txt` to see the full error. |
| `externally-managed-environment` | Use a virtual environment (see [Linux and macOS](#linux-and-macos)). |
| `winget` is not recognized | Install Python 3.12 from [python.org](https://www.python.org), then run `iniciar.bat` again. |
| `Base bundles missing` | Download the complete builder folder, including `bases/`. |
| Chart is out of sync | Adjust `offset_ms` and compile again. |

## Project layout

```text
builder/
├── bases/              Template bundles used by the compiler
├── main.py             Tkinter interface
├── autosetup.py        First-run installation          (new)
├── iniciar.bat         Windows launcher                (new)
├── build_exe.py        Builds the standalone .exe      (new)
├── selftest.py         Compile check for the .exe      (new)
├── no_fmod_hook.py     Keeps FMOD out of the .exe      (new)
├── jacket_preview.py   Jacket thumbnail widget         (new)
├── gs6_import.py       Reads compiled .gs6 charts     (new)
├── charts.py           Chart loading and conversion    (modified)
├── encode.py           Compiler for .chart.gs6         (modified)
├── deps.py             Dependency checks
├── untitledcharts.py   UntitledCharts importer
├── ccarchive.py        CC Archive importer
└── requirements.txt    Python dependencies
```

## Testing status

The release workflow builds the `.exe` on Windows and compiles a test chart with it before publishing.

Tested on Linux:

- Android and iOS compilation with six difficulties and an alternate vocal with its own jacket, using generated test audio and a small test chart.
- Conversion from SUS to every output format, and loading the results back (except UntitledSekai, which is export only).
- Package installation into a clean virtual environment.
- `.gs6` round trip (Android and iOS files): identifier, combo counts, jackets, audio length and music video.

Not yet tested:

- Compiled files inside the game.
- `iniciar.bat` and the real FFmpeg download on Windows.
- `.pjsk` and `.bdon` input.
- macOS.

## Contributing

1. Fork the repository and create a branch for your change.
2. Test a full compile before opening a pull request.
3. In bug reports, include your operating system, Python version, the full error message and the steps to reproduce it.

## Credits and license

- Original builder and game project: [UnknownSekai/GridlessSekai6](https://github.com/UnknownSekai/GridlessSekai6)
- Chart conversion: [rg-converters](https://pypi.org/project/rg-converters/)
- Mod changes and documentation made with help from Claude (Anthropic)

The upstream project is licensed under the **GNU Affero General Public License v3.0**. This modified version is distributed under the same license; include the `LICENSE` file when you publish it.
