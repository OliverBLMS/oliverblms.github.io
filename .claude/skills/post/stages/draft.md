# Stage: draft

**Job:** write the title, Summary and body together, in the Voice, then check them.

**Inputs:**
- `work/<slug>/outline.md` (approved), including any answer to "Your experience" and the "Links to use inline" lines.
- `work/<slug>/brief.md`: Key facts (with ids and statuses) and Quotes, for the links.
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
- Every **outside fact** is linked inline to the source of the Key fact behind it. An outside fact is something about the world the author didn't witness: a number, a date, a research finding, what a standard, product, law or named person says. The author's own experience and opinion, the Post's claim, and common knowledge in the field need no link.
- Use only Key facts. Never state a fact from "Unconfirmed". The Post carries plain links only, no K ids.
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
4. Spawn the `voice-reviewer` subagent with mode `draft`, the path `content/posts/<slug>.md`, and the brief path `work/<slug>/brief.md`.
5. Write `work/<slug>/draft-checks.md` (overwrite it on every run, always with `approved: false`). Carry over any `waived` Fact trace rows and their waiver notes whose claim is still in the Post:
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

   ## Fact trace
   | Para | Claim as written | Key fact | Status | Linked URL |
   |---|---|---|---|---|
   | 2 | "41% of teams…" | K2 | confirmed | https://… |

   ## Notes from the author
   <steer notes so far, if any>
   ```
   The Fact trace has one row per outside fact in the body. Status is the Key fact's status (`confirmed` or `abstract only`), `missing` when no Key fact backs it (K id `—`), or `waived`. Write "None" if the Post has no outside facts.

   Don't change the Post because of the flags. They're for the author.

## Checkpoint

Show the title, the Summary, the word count, any `Links:` flags from the scan first, then the other flags inline (location, flagged text, suggested fix), the Fact trace rows that aren't `confirmed`, both paths, and the preview hint: `hugo server -D`, then http://localhost:1313/posts/<slug>/. Then go / steer / redo.

**Add fact:** a steer that brings a new outside fact runs "Add fact" from `.claude/skills/post/stages/brief.md` (Read it) before the Post is rewritten.

**Waiver:** the author can waive a `Links:` flag with a reason ("keep P3 link: it's my own talk"). Write it under "Notes from the author" as `Waived P<n> <url>: <reason>`, and set that Fact trace row's status to `waived`.

On "go": re-read the Post and rerun `scan.py draft`.
- If the Post still contains `[wording unverified]`, refuse and say which quote needs checking against its source.
- If any `Links:` flag is left whose paragraph and URL have no waiver in "Notes from the author", refuse and name the paragraph and URL. Coverage, Numbers and Facts flags are advisory and never block.

Otherwise set `approved: true` in `draft-checks.md` (the Draft's flag lives there, never in the Post), give the `/clear` hint, and go on to the teaser stage.
