# Skill: longtake-planner

Use when planning a Short/Reel that will be generated with an AI video model
with a per-clip duration limit (8s, 15s, 30s or 45s single passes).

## Steps

1. Write the script as one narration beat per line; add `| visual direction`
   after the narration where the picture matters. Keep the hook in line 1.
2. Run `python3 longtake.py script.txt --clip-limit <model limit> --srt-out out.srt`,
   passing the channel's fixed `--character` and `--style` wording unchanged
   every time — identical wording is the continuity lock.
3. Fix every warning by splitting the flagged narration line; never generate
   a shot the planner says is over the limit.
4. Generate one clip per shot using the emitted prompt verbatim; if the model
   accepts reference images, attach the same character reference to each shot.
5. Upload the `.srt` as timed subtitles (never rely on automatic captions)
   and put the emitted disclosure text in the description.

## Rules

- Fact-check the script before generating; disclose AI visuals/voice.
- Original characters and scripts only — do not clone another channel's
  character, format wording or funnel.
- Judge the result by subscribers gained and retention, not views alone.
