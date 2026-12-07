# Daily GTA post for Instagram @simple_gamer026 (through Buffer)

The daily scheduled run follows this file. One post per day: a VIDEO reel with original music.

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
   status `["sent","scheduled","sending"]`, `dueAt` from today 00:00 to 23:59 Europe/Rome). If a post is already there
   for today, stop and report it.
2. **Don't repeat topics.** List the last 30 sent posts on the channel (sort dueAt desc). The result is large, so
   read it from the saved file with python/jq and pull out only the captions. Every fact in today's post must be new.
3. **Research.** GTA 6 came out on 19 Nov 2026: today is "DAY N IN VICE CITY", N = (today - 2026-11-19) + 1.
   Search the web for GTA 6 / Rockstar / Take-Two news from the last 24-48 hours (use several searches in one turn).
   Pick the freshest verified item as the lead, and add 1-2 more new items: news, a chart with real numbers, or
   reputable gameplay tips (money, hidden spots, beginner tips). If there is no real news, make a tips reel. Never invent.
4. **Hook.** Score the first slide title: `python3 <skill dir>/scripts/hookscore.py --hook "<title>"` and rewrite it
   if WEAK (up to 3 tries).
5. **Render.** Write `media/YYYY-MM-DD/spec.json` (format in the docstring of `tools/render.py`): hook slide,
   2-4 content slides (a `big` day-number slide, `chart` slides with verified numbers, tagged news/tip slides),
   then the follow slide `{"title":"Follow for more GTA 6 news","body":"Stay simple."}`.
   No emoji on slides. Titles under ~8 words, bodies under ~30 words.
   Run `python3 tools/render.py media/YYYY-MM-DD/spec.json media/YYYY-MM-DD/`.
   Look at one `slide_NN.jpg` with Read to check the text fits. Delete the `slide_NN.jpg` files before committing
   (keep `spec.json`, `reel.mp4`, `cover.jpg`).
6. **Host.** Commit `media/YYYY-MM-DD/` and push to this session's branch. Take the commit SHA (`git rev-parse HEAD`) and
   build `https://cdn.jsdelivr.net/gh/amirrezakvn2/gtarep@<SHA>/media/YYYY-MM-DD/reel.mp4` (and `cover.jpg`).
   Check it with `curl -sI <url>`: it needs HTTP 200 and `content-type: video/mp4`. Retry for up to ~2 minutes if not.
7. **Publish.** `mcp__Buffer__create_post` with:
   - `channelId` above, `schedulingType: "automatic"`, `mode: "shareNow"`
   - `assets: [{"video": {"url": "<reel url>"}}]`
   - `metadata: {"instagram": {"type": "reel", "shouldShareToFeed": true, "isAiGenerated": false}}`
   - `text`: the Simple Steve caption (hook line, 2-5 short lines with labels, pineapple rating, one-word-answer
     question, `Stay simple. 🌴✌️`, blank line, 8-12 hashtags).
8. **Verify.** `mcp__Buffer__get_post` until the status is `sent` or `error` (check a few times over ~2 minutes).
   If it errors, report the error text; do not post twice.
9. **Summary.** 2-4 lines: topic, status, the Instagram link if Buffer returns one, and any problem.

## If something fails
- Push or jsDelivr fails: do not post a silent image instead. Report it.
- Buffer says the channel is disconnected or locked: stop and tell the user to reconnect it in Buffer.
- Buffer's free plan allows 10 scheduled posts at once; `shareNow` does not use queue slots.
