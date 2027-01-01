# insta360-walk-videos

A Claude skill that turns raw Insta360 360° footage (`.insv`) into YouTube-ready videos: reframed views, chapter cards, checked fun facts, route maps, timed photos, and museum videos. You upload to YouTube yourself.

## Sample

[![Sample: chapter card and route map, photo insert, split screen](sample/paris-walk-sample.gif)](sample/paris-walk-sample.mp4)

The first 64 seconds of a walk in Paris, made with this skill ([video, 720p, no sound](sample/paris-walk-sample.mp4)). Map data © OpenStreetMap contributors.

## What you need

| Item | Needed? | Why |
|---|---|---|
| Claude desktop app, on the computer that holds the footage | **Yes** | Runs reframe360 and reads your footage folder. You can chat from the web or your phone while it stays open. |
| [reframe360](https://github.com/joshp123/reframe360) installed in the desktop app | **Yes** | Renders the views from the 360° files. |
| Original `.insv` files, downloaded to the computer | **Yes** | Cloud-only files cannot be read. |
| `ffmpeg`, Python 3 and Pillow in the shell Claude runs on your computer | **Yes** | Assembles the video. `pillow-heif` too for HEIC photos. |
| Code execution with network access in Claude | For walk cards, maps and albums | Renders cards (HyperFrames, Node) and maps (MapLibre, headless Chromium). It must reach Google Photos, OpenStreetMap and OpenFreeMap. |
| Google Photos album shared by link | Optional | Only to add your photos. Museum videos also accept photo files on the computer. |
| Claude in Chrome extension | Optional | Only to look up an unknown monument or artwork with Google Lens. |

Tested with an Insta360 X4 Air on Windows 11. The scripts expect a Linux shell with DejaVu fonts. Other cameras and systems are untested.

## Install

### 1. reframe360

[reframe360](https://github.com/joshp123/reframe360) is the MCP server that renders views from `.insv` files. Install it on the computer that holds the footage. It needs Python 3.10+, `ffmpeg` and `ffprobe` on your `PATH`.

On Windows, install the tools in PowerShell:

```powershell
winget install --id astral-sh.uv -e
winget install --id Git.Git -e
winget install --id Gyan.FFmpeg -e
```

Then, in the Claude desktop app, open Settings > Developer > Edit Config. Add this to `claude_desktop_config.json` (keep any servers already there):

```json
{
  "mcpServers": {
    "reframe360": {
      "command": "uvx",
      "args": ["--from", "git+https://github.com/joshp123/reframe360", "reframe360-mcp"]
    }
  }
}
```

Quit the app fully and open it again. Ask Claude: "List the recordings in my footage folder with reframe360."

If the server does not start, put the full path to `uvx.exe` in `command` (`where.exe uvx` shows it). You can also run `pip install git+https://github.com/joshp123/reframe360` and use `reframe360-mcp` as the command. See the [reframe360 README](https://github.com/joshp123/reframe360) for changes.

### 2. The skill

Download this repository as a ZIP and upload it as a skill in Claude's skill settings (custom skills must be allowed on your account).

## First use

The first run checks the setup and says what is missing. Claude cannot install reframe360 for you.

Connect your footage folder in the desktop app, then:

> Use insta360-walk-videos. My footage is in D:\INSTA360\2026. Ask me for my rules and save them in video_rules.md.

## Example prompts

**Walks**
- "Make a video of my walk on June 4."
- "Which days in the footage folder have no video yet?"
- "Process the next three outings without waiting for my approval."
- "Redo the June 6 video as a new version with fewer chapters: one per major place."

**Route map and photos**
- "Add a route map to the June 14 walk."
- "Add the photos I took during this walk: https://photos.app.goo.gl/..."

**Museums**
- "Make an art video of my museum visit on June 7: centre each artwork and add its title and artist."
- "Make the whole museum visit with my photos captioned from the labels, and classical music."

**Rules and checks**
- "Never show my companion's name in public text. Update the rules."
- "Before I upload, list every moment with a face, a licence plate or a child."

## Good to know

- Tested on 4K 360° footage (1920×1920 per lens); the museum tools also on 8K. Output is 1080p.
- None of the test footage had GPS data. Places and route points come from the pictures and are entered in `video.json`.
- Your footage and finished videos are never deleted or overwritten.
- Place names and facts are used only when confirmed. Check them before publishing.
- Maps need an OpenStreetMap credit if the video is public.
- A long walk takes hours to render.
