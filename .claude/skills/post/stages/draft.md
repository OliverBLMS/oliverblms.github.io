# Stage: draft

**Job:** write the title, Summary and body together, in the Voice, then check them.

**Inputs:**
- `work/<slug>/outline.md` (approved), including any answer to "Your experience".
- `work/<slug>/brief.md`: Key facts and Quotes, for the links.
- The Voice guide and samples (loaded by `SKILL.md`; if they aren't in the conversation, Read `.claude/skills/post/voice/voice-guide.md` and every file in `.claude/skills/post/voice/samples/` first).
- `archetypes/posts.md`, for the frontmatter fields.

**Outputs:** `content/posts/<slug>.md` (`draft: true`) and `work/<slug>/draft-checks.md`.

## Writing rules

The Voice guide is the full source. In short:
- 250–500 words, hard limit 600. 3–7 short paragraphs, 1–4 sentences each. No headings. Lists only for real steps.
- Start with the point. End on the concrete step from the Outline. No recap, no moral.
- Title: a plain statement or claim, sentence case, no exclamation mark, no pun. It's also `og:title`, so it must work alone on a LinkedIn card.
- Summary: one plain sentence saying what the Post is about. It shows in the post list, the meta description and `og:description`.
- Link sources inline where the claim is made. No reference list.
- Keep any quote's `[wording unverified]` flag in the body. Only the author removes it, after checking the wording on the live page.
- Never write `<!--more-->`.
- British spelling in the title, Summary and body.

## Steps

1. Get the current time with offset: `date +%Y-%m-%dT%H:%M:%S%:z`.
2. Write `content/posts/<slug>.md`: exactly these five fields in this order, then the body. On a steer or redo, edit or overwrite the same file.
   ```markdown
   ---
   title: "<title>"
   slug: <slug>
   date: <the time from step 1>
   summary: "<Summary>"
   draft: true
   ---
   <body>
   ```
3. Run `python .claude/skills/post/scripts/scan.py draft content/posts/<slug>.md`.
4. Spawn the `voice-reviewer` subagent with mode `draft` and the path `content/posts/<slug>.md`.
5. Write `work/<slug>/draft-checks.md` (overwrite it on every run, always with `approved: false`):
   ```markdown
   ---
   stage: draft
   post: content/posts/<slug>.md
   approved: false
   words: <body word count from the scan>
   ---

   # Draft checks: <title>

   ## Scan (scan.py)
   <scan.py output, unchanged>

   ## Review (voice-reviewer)
   - <Title | Summary | Paragraph N>: "<flagged text>". <rule>. Suggested fix: <fix>

   ## Notes from the author
   <steer notes so far, if any>
   ```
   Don't change the Post because of the flags. They're for the author.

## Checkpoint

Show the title, the Summary, the word count, the flags inline (location, flagged text, suggested fix), both paths, and the preview hint: `hugo server -D`, then http://localhost:1313/posts/<slug>/. Then go / steer / redo.

On "go": re-read the Post. If it still contains `[wording unverified]`, refuse and say which quote needs checking against its source. Otherwise set `approved: true` in `draft-checks.md` (the Draft's flag lives there, never in the Post), give the `/clear` hint, and go on to the teaser stage.
