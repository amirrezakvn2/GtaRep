# Daily GTA posts for Instagram @simple_gamer026 (through Buffer)

The scheduled runs follow this file. Three posts per day, each a VIDEO reel with original music.

## Slots (Europe/Rome; pick the slot nearest the current Rome hour)
1. **12:47 — DAY N IN VICE CITY reel.** Hook slide, a `big` day-number slide, 1-2 NEW verified fun facts,
   discoveries or news, then the follow slide.
2. **19:47 — CHART reel.** Hook slide, 2-3 `chart` slides with numbers verified in this run (recent, last ~5 days,
   surprising or controversial; polls name the host and vote count and say "self-selected poll" in the body;
   legal or backlash topics give both sides), then the follow slide. Not enough verified numbers: make a shorter reel
   or a news reel with one chart.
3. **23:47 — TIPS & HINTS reel.** Hook slide, 3-5 NEW tips (beginner, money, hidden spots, driving, settings) from
   reputable guides, tagged TIP, then the follow slide.
A very fresh verified news item (last 1-2 hours, not covered yet) may lead any slot as the hook.
**Every reel, in every slot, has at least ONE hidden hint**: a slide tagged `HIDDEN` with a feature or trick the game
does not tell you (like "Let the car drive": cinematic camera turns on auto-drive). It must come from a reputable
guide read in this run (quote the source to yourself), be new (not in the last 30 captions or earlier slots today) and
be short and doable: title = the action in 3-5 words, body = the exact buttons (PS5 / Xbox) and what happens.
In the Day-N and chart reels put it just before the follow slide; in the tips reel make it the best tip. In the caption
give it its own line: `🤫 HIDDEN: ...`.

## Fixed IDs
- Buffer organization: "My organization", `6b1451094c8fb267f2b6f928`
- Buffer channel: `simple_gamer026` (Instagram business), `6b172ec65ead0a865d4cddc3`, timezone Europe/Rome
- Repo: `amirrezakvn2/gtarep` (public). Its files are served by jsDelivr, which is how Buffer downloads the video.

## Voice, truth and visual rules
Follow the `very-simple-gamer-instagram` skill for the voice (Simple Steve), the caption shape, the hashtags,
the truth rules (real sources only; label CONFIRMED / RUMOR / LEAK / VIRAL / REPORTED) and the visual and legal
rules (no Rockstar logos, art, screenshots, trailer frames or characters; no real people; fan page only).
Ignore that skill's Supermetrics publishing, `gta_news026` account and Project renderer: this run publishes to
`simple_gamer026` through Buffer, with the renderer in `tools/`.

## Steps
1. **Don't double-post.** Call `mcp__Buffer__list_posts` (organizationId above, channelIds `[6b172ec65ead0a865d4cddc3]`,
   status `["sent","scheduled","sending"]`, `dueAt` from today 00:00 to 23:59 Europe/Rome). If a post already went out
   within 3 hours before this slot's time (that is, this slot is already done), stop and report it.
2. **Don't repeat topics.** List the last 30 sent posts on the channel (sort dueAt desc). The result is large, so
   read it from the saved file with python/jq and pull out only the captions. Every fact in today's post must be new.
3. **Research.** GTA 6 came out on 19 Nov 2026: today is "DAY N IN VICE CITY", N = (today - 2026-11-19) + 1.
   Search the web for GTA 6 / Rockstar / Take-Two news from the last 24-48 hours (use several searches in one turn).
   Build the reel for this slot (see Slots). Never invent, and never repeat a fact used in an earlier slot today.
4. **Hook.** Score the first slide title: `python3 <skill dir>/scripts/hookscore.py --hook "<title>"` and rewrite it
   if WEAK (up to 3 tries).
5. **Render.** Write `media/YYYY-MM-DD-<slot>/spec.json` (slot = day, chart or tips) (format in the docstring of `tools/render.py`): hook slide,
   2-4 content slides (a `big` day-number slide, `chart` slides with verified numbers, tagged news/tip slides,
   and always one `HIDDEN` hint slide),
   then the follow slide `{"title":"Follow for more GTA 6 news","body":"Stay simple."}`.
   No emoji on slides. Titles under ~8 words, bodies under ~30 words.
   **Pictures:** give every slide except the follow slide a `"photo"` (absolute path). Pick from
   `assets/photos/library.json` by tags that match the slide (driving tip → highway, money → night city, map or
   nature → mangrove/keys, hype → palms/sunset). Don't use the same photo twice in one reel, and avoid the photos
   used in the previous slot. **Prefer fresh Unsplash photos** that fit each slide's story: `mcp__Unsplash__search_photos`
   (short query, `orientation: "portrait"`, `plus: "none"` = free photos only, `content_filter: "high"`), preview the
   `urls.small` thumbnails with curl + Read, and only for the photos you keep call `mcp__Unsplash__download_asset`
   (this records the download, as Unsplash requires) and download that URL with `&w=1600`. Add each kept photo to the
   library with `"license": "Unsplash License"`, author and page. Fallback (Unsplash down): `python3 tools/photos.py "<generic query>" <scratch dir> --n 4`
   (public domain / CC0 only), look at each one with Read, and keep only generic scenes with no people, no logos or
   brand names, no signs or text, no GTA / Rockstar art or screenshots and nothing grim. Save a kept photo as
   `assets/photos/<name>.jpg` (max 1600 px), add it to `library.json` with its tags, title, license and page, and
   commit it with the media (do not delete library photos in the clean-up step).
   Run `python3 tools/render.py media/YYYY-MM-DD-<slot>/spec.json media/YYYY-MM-DD-<slot>/`.
   Look at one `slide_NN.jpg` with Read to check the text fits. Delete the `slide_NN.jpg` files after checking them
   (keep `reel.mp4` and `cover.jpg` for hosting).
6. **Host.** Run `tools/host_media.sh media/YYYY-MM-DD-<slot>`. It force-pushes ONE parentless commit with only
   `reel.mp4` and `cover.jpg` to the throwaway branch `media-host` (the videos never enter this branch's history;
   `media/` is git-ignored) and prints the `reel=` jsDelivr URL pinned to that commit. Check it with `curl -sI <url>`:
   it needs HTTP 200 and `content-type: video/mp4`. Retry for up to ~2 minutes if not. Never `git add` the media folder.
   If you added new library photos, commit and push those (and only those) to this session's branch as usual.
7. **Publish as a REMINDER (the owner posts it as a Trial reel).** Buffer cannot set Instagram's "Trial" toggle,
   so the post is NOT published automatically: Buffer sends the owner a phone notification, the owner opens it,
   Instagram opens with the video and caption ready, the owner turns on **Trial** and taps Share.
   `mcp__Buffer__create_post` with:
   - `channelId` above, `schedulingType: "notification"`, `mode: "shareNow"` (the reminder goes out right away)
   - `assets: [{"video": {"url": "<reel url>", "metadata": {"thumbnailOffset": 1500}}}]`. The cover (thumbnail)
     is always the FIRST slide: 1500 ms is inside slide 1, after its text has slid in.
   - `metadata: {"instagram": {"type": "reel", "shouldShareToFeed": true, "isAiGenerated": false}}`
   - `text`: the Simple Steve caption (hook line, 2-5 short lines with labels, pineapple rating, one-word-answer
     question, `Stay simple. 🌴✌️`, blank line, 8-12 hashtags).
8. **Verify.** `mcp__Buffer__get_post` a few times over ~2 minutes: the reminder is fine once it is no longer in
   `error`. If it errors, report the error text; do not create a second post.
9. **Clean up.** Do NOT run `--clear` right away: the owner still has to share the reel, and the video must stay
   online until then. Delete only the local slide images. The next run's `tools/host_media.sh` overwrites
   `media-host` with the new reel, which drops the old one, so the owner has until the next slot to share it.
   At the start of each run, delete any leftover local `media/` folders from earlier runs.
10. **Summary.** 2-4 lines: slot, topic, that the reminder was sent (owner: open it, turn on Trial, Share), and any problem.

## If something fails
- Push or jsDelivr fails: do not post a silent image instead. Report it.
- Buffer says the channel is disconnected or locked: stop and tell the user to reconnect it in Buffer.
- Buffer's free plan allows 10 scheduled posts at once; `shareNow` does not use queue slots.
