---
name: insta360-walk-videos
description: Turn raw Insta360 360° footage (.insv) of walks, outings or museum visits into YouTube-ready videos with reframed views, chapter cards, fun facts, route maps and timed photos. Use whenever the user asks to make, redo or add to a video from Insta360 or other 360 camera footage, or to add a route map or an album's photos to such a video.
---

# Insta360 walk videos

Needs: the reframe360 MCP server on the computer with the footage, a shell there with ffmpeg, Python and Pillow, and a cloud shell with internet for maps, photos and cards.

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

## Steps
1. **Scan.** `recording_scan` every 5 s. Look at the sheets; never choose views by script alone.
2. **Scenario.** Write `rows.json`, one row per shot: `{"n":1,"rec":"001","a":0,"b":13,"kind":"view|split|turn","speed":1,"yaw":104,"pitch":8}`. `a`, `b` are source seconds; a split has `top_yaw` and `bottom_yaw` instead of `yaw`.
3. **Parts.** `gen.py` writes the part shots and `plan.json`.
4. **Export.** `clip_export` each part and split shot, rec709. Success is `verification.verified` with no unexpected repeated frames. Keep calls short (about 5 parts). Repeated frames: `drift.py part.json frame`. Too long: `halve.py`.
5. **Lens looks (optional).** `lens.json` = `[[from_s, to_s, look, fov]]`, whole shots. `lens.py`, export the `_L` files, `lens.py join` until `ALL DONE`.
6. **Chapter openings (optional).** `intro.json` = chapter start seconds. `intro.py`, export the `_I` files, `intro.py join` until `ALL DONE`.
7. **Places and facts.** `places.py`, then `sheets.py`. Read signs and plaques; confirm each name and fact on the web. Leave unconfirmed places unnamed.
8. **Cards.** Choose chapters, then cards. `cards.py` writes `index.html` and `slots.json` (put `gsap.min.js` beside `index.html`); render with HyperFrames (transparent WebM, `cards.webm`). In a background shell use `HYPERFRAMES_RENDER_DETACHED=1 setsid nohup`.
9. **Assemble.** `bash splits.sh` until `left 0`; `compose.py` until all parts are done; `ls d_*.mov | sort -V | sed "s/.*/file '&'/" > list.txt`; `join.py <output>` until `DONE`.
10. **Check.** `check.py <output>`, then look at `check.jpg`.
11. **Text.** Write `<video name>.md`: title, description, chapters (first is `00:00`), then what to check before publishing (faces, plates, children, uncertain names) and fact sources.

## Extras (only if the rules or the user ask)
- **Photos.** In the cloud: `photos.py fetch`, look at the sheets, list repeats and videos in `photos.skip`, `photos.py place`. Tell the user which photos show faces.
- **Route map.** In the cloud: `route.py`, then `basemap.js` (needs `maplibre-gl@4` and `puppeteer-core`). Check the line against the frames. Never start or end at a home or hotel. Add an OpenStreetMap credit before a public upload.
- **Overlay.** Put `base.png`, `px.json`, `route.json`, `photos.json`, `p*.jpg` in the work folder. `maps.py` writes the maps and `items.json`; `overlay.py` until `DONE`. Use a new work folder for a new attempt: finished segments are reused. Check frames, including that nothing covers a card.
- `maps.py` always adds maps. For photos alone, remove the `map` entries from `items.json`.

## Traps
- Commands on the computer may stop after 3 minutes and background jobs die: rerun the resumable scripts.
- Stored output times in `rows.json` can be stale; compute from frame counts.

## When done
Update `video_rules.md` if a rule changed, and the status in `PIPELINE.md`.
