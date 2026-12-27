# longtake-planner

Plan a Short/Reel around 2026 AI video clip limits instead of fighting them.

AI video models moved from ~8-second clips to 15s, 30s and (in preview) 45s
single passes during 2026, with reference images for character consistency.
Stitching many short clips breaks character, outfit and lighting continuity;
one long take keeps continuity but needs the whole beat planned before you
generate. This small, dependency-free Python tool does that planning.

## What it does

Input: a plain-text script, one narration beat per line, with an optional
visual direction after a `|`:

```text
You wake up in a desert with no water. | stick figure opens eyes on hot sand
Your phone shows one bar of signal. | close-up of a cracked phone
```

Output (JSON):

- **Shot list** — beats packed into shots that fit your model's clip limit
  (`--clip-limit 8|15|30|45`), so you know exactly how many generations and
  stitch points a script needs before spending credits.
- **Continuity-locked prompt per shot** — same character description, style,
  aspect and lighting wording in every shot, which is what keeps a recurring
  character recognisable across generations.
- **Warnings** — any single narration line too long for one clip is flagged
  so you split the line instead of getting a truncated clip.
- **Timed `.srt` subtitles** (`--srt-out`) — upload these rather than relying
  on automatic captions; Tamil lines are timed by character count.
- **AI-disclosure text** in English and Tamil for the description/pinned
  comment. Platforms now label realistic AI content themselves and some
  regions require disclosure — saying it plainly is safer and builds trust.

## Run it

```bash
python3 longtake.py examples/desert-vote.txt --clip-limit 30 --srt-out out.srt
python3 longtake.py examples/desert-vote.txt --clip-limit 8   # compare stitch points
python3 -m unittest discover -s tests
```

Options: `--character`, `--style`, `--aspect` (default `9:16`).

Narration timing assumes fast short-form delivery (~2.6 words/sec English,
~11 characters/sec Tamil). Treat shot lengths as planning estimates and trim
to your actual voice track.

## Why

Built for a daily English + Tamil Shorts workflow where the same character
must survive every episode, subtitles are uploaded for every video, and AI
use is disclosed. Original code; no third-party assets, no cloned formats.

No income or growth guarantees — it is a planning tool, not a promise.

## Licence

MIT — see `LICENSE`. Use it for your own channels, including commercially;
keep the copyright notice.
