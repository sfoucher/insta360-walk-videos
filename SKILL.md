---
name: insta360-walk-videos
description: Turn raw Insta360 360° footage (.insv) of walks, outings or museum visits into YouTube-ready videos with reframed views, chapter cards, fun facts, route maps and timed photos. Use whenever the user asks to make, redo or add to a video from Insta360 or other 360 camera footage, or to add a route map or an album's photos to such a video.
---

# Insta360 walk videos

Needs: the [reframe360](https://github.com/joshp123/reframe360) MCP server on the computer with the footage, a shell there with ffmpeg, Python and Pillow, and a cloud shell with internet for maps, photos and cards.

## Check the setup
First time in a footage folder, or after a missing-tool error:
- reframe360: call `recording_list`. If the tool is absent or fails, give the user the install steps in the README (reframe360). They do that part; you cannot.
- The shell on their computer: `python3 _work/tools/skill/check_setup.py` (after step 3 below). Install what is missing if the network allows it (`pip install pillow pillow-heif`); otherwise say what to install.
- Cloud tools (Node, HyperFrames, MapLibre): install them yourself when a step needs them.

## Before any work
1. Read `video_rules.md` and `_work/PIPELINE.md` in the footage folder. The user's rules (framing, who may appear, lens looks, privacy, publishing) live there and win over this skill. If there is no rules file, ask for the rules and write one.
2. Check the output folder. Never redo a delivered video unless asked. Never overwrite footage or finished videos: a redo gets a new version name.
3. Copy `scripts/` to `_work/tools/skill/`. Run every script from the video's own work folder.

## One settings file: `video.json`
```json
{
 "recordings": {"001": "D:\\...\\VID_YYYYMMDD_HHMMSS_00_001.insv"},
 "output": "../../youtube/date_place_feature.mp4",
 "output_with_extras": "../../youtube/date_place_feature_v2.mp4",
 "kicker": "PARIS · 4 JUNE 2026", "area": "PARIS",
 "chapters": [{"t": 0, "title": "", "coming": ""}],
 "cards": [{"t": 20, "dur": 6, "title": "", "fact": ""}],
 "photos": {"album": "https://photos.app.goo.gl/...", "offset_s": 0, "skip": []},
 "route": {"city": "Paris", "waypoints": [{"name": "", "lonlat": [2.34, 48.86]}], "anchors": [[245, 2]]}
}
```
Times `t` are seconds in the finished video. `anchors` are `[video seconds, index of the waypoint reached]`. `lonlat` is optional. `offset_s` corrects a phone clock that differs from the camera.

## Helper agents
Use them where the session can start agents with a chosen model; otherwise do these two jobs yourself. Neither waits for the user.

## Steps
1. **Scan.** `recording_scan` every 5 s. Look at the sheets; never choose views by script alone.
2. **Scenario.** Write `rows.json`, one row per shot: `{"n":1,"rec":"001","a":0,"b":13,"kind":"view|split|turn","speed":1,"yaw":104,"pitch":8}`. `a`, `b` are source seconds; a split has `top_yaw` and `bottom_yaw` instead of `yaw`.
3. **Parts.** `gen.py` writes the part shots and `plan.json`. Before exporting, `shot_preview` each part and split, and change any view that the cameraman's head or body fills, without asking the user.
   **Opus review.** Before any export, start an agent with `model: opus`. Give it `video_rules.md`, `rows.json`, the scan sheets and the previews. Ask for a list of problems by shot number: rule breaks, a blocked or dull view, a missed monument, bad timing. Apply the fixes to `rows.json`, rerun `gen.py` and preview the changed shots.
4. **Export.** `clip_export` each part and split shot, rec709. Success is `verification.verified` with no unexpected repeated frames.
   **Haiku export.** Give the exports to one agent with `model: haiku` and tell it: one `clip_export` per message, never two at once; skip a clip whose `.mp4` exists; after a timeout, check every 60 s until the `.mp4` appears or its `.part` file stops growing, then retry once; edit no file; report each failed clip with its exact error. Fix failed clips yourself (repeated frames: `drift.py part.json frame`; too long: `halve.py`) and hand them back. Check the files before step 5.
5. **Lens looks (optional).** `lens.json` = `[[from_s, to_s, look, fov]]`, whole shots. `lens.py`, export the `_L` files, `lens.py join` until `ALL DONE`.
6. **Chapter openings (optional).** `intro.json` = chapter start seconds. `intro.py`, export the `_I` files, `intro.py join` until `ALL DONE`.
7. **Places and facts.** `places.py`, then `sheets.py`. Read signs and plaques; confirm each name and fact on the web. Leave unconfirmed places unnamed.
8. **Cards.** Choose chapters, then cards. A card or chapter that would hide the view at the bottom left gets `"top": true`. `cards.py` writes `index.html`, `slots.json` and `tops.json` (put `gsap.min.js` beside `index.html`); render with HyperFrames (transparent WebM, `cards.webm`). In a background shell use `HYPERFRAMES_RENDER_DETACHED=1 setsid nohup`.
9. **Assemble.** `bash splits.sh` until `left 0`; `compose.py` until all parts are done; `ls d_*.mov | sort -V | sed "s/.*/file '&'/" > list.txt`; `join.py <output>` until `DONE`.
10. **Check.** `check.py <output>`, then look at `check.jpg`.
11. **Text.** Write `<video name>.md`: title, description, chapters (first is `00:00`), then what to check before publishing (faces, plates, children, uncertain names) and fact sources.

## Extras (only if the rules or the user ask)
- **Photos.** In the cloud, with `tops.json` beside `video.json`: `photos.py fetch`, look at the sheets, list repeats and videos in `photos.skip`, `photos.py place`. Tell the user which photos show faces.
- **Route map.** In the cloud: `route.py`, then `basemap.js` (needs `maplibre-gl@4` and `puppeteer-core`). Check the line against the frames. Never start or end at a home or hotel. Add an OpenStreetMap credit before a public upload.
- **Overlay.** Put `base.png`, `px.json`, `route.json`, `photos.json`, `tops.json`, `p*.jpg` in the work folder. `maps.py` writes the maps and `items.json`; `overlay.py` until `DONE`. Use a new work folder for a new attempt: finished segments are reused. Check frames, including that nothing covers a card.
- `maps.py` always adds maps. For photos alone, remove the `map` entries from `items.json`.

## Museum videos
Two kinds, both driven by `museum.json` plus `video.json` (`recordings`), with `scripts/museum.py`. The museum rules in `video_rules.md` win (lens, privacy, music). Cards are drawn by the script, so HyperFrames is not needed.

```json
{
 "place": "MUSEUM NAME · DATE",
 "artworks": [{"id":"a01","rec":"001","t0":238,"t1":244,"fov":85,
   "obs":[[239,75,5,90,0.62,0.40]], "title":"","artist":"","date":"","fact":""}],
 "photos": [{"file":"jpg/003.jpg","time":"16:05:51","seconds":6,"title":"","sub":"","text":""}],
 "chapters": [{"at":["001",0],"title":"","coming":""}]
}
```
- `obs` says where the work is in frames you looked at: `[source seconds, view yaw, view pitch, view fov, x, y]`, x and y as fractions of the frame (rectilinear 16:9). Or give `keys`: `[source seconds, yaw, pitch]`.
- `at` is `[recording, source seconds]` or `"art:<id>"`. A photo has `at` or `time` (clock time).
- Leave `title` empty for a work you could not identify: no card.

Steps: scan and find the works, then identify each from its label and confirm on the museum's own site (an unidentified work: a tight crop with no people in Google Lens). `museum.py shots`; `clip_export` each `art_<id>.json` to `art_<id>.mov`; check every clip by eye (the work is centred, no visitor's face if the rules say so).
- **Artworks only:** `museum.py art OUT.mp4` until `DONE`.
- **Whole visit:** first make the walk parts (steps 2-4 above, `view` rows at speed 1, no splits), then `museum.py walk OUT.mp4` until `DONE`. Photos full screen with captions taken from the labels. For an album, run `photos.py fetch` then `museum.py fetch` in the cloud.
- **Music:** `museum.py music IN.mp4 OUT.mp4 track1 track2 ...` with public-domain or Creative Commons recordings; credit them in the `.md`.

Add `plan` after `OUT.mp4` to list cards and chapters without rendering. Use a new work folder or delete `seg_*` only if you created it, since finished segments are reused. Check a frame per card.

## Traps
- Commands on the computer may stop after 3 minutes and background jobs die: rerun the resumable scripts.
- Stored output times in `rows.json` can be stale; compute from frame counts.

## When done
Update `video_rules.md` if a rule changed, and the status in `PIPELINE.md`.
