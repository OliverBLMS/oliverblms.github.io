# Stage: teaser (and the finish)

**Job:** write one LinkedIn Teaser for the approved Post, check it, then on the final "go" run the finish.

**Inputs:** the approved `content/posts/<slug>.md` (title, Summary, body), the Voice guide and samples (Read them if they aren't in the conversation), `baseURL` from `hugo.toml`.

**Outputs:** `work/<slug>/teaser.md` and `work/<slug>/teaser-checks.md`.

## Teaser rules

- One Teaser, no variants. Written for LinkedIn.
- First sentence at most ~140 characters. Whole Teaser at most ~400 characters, not counting the link line; usually 2–4 short sentences.
- Shape: an opening line, then the Post's point in 1–3 sentences, then the link line. It states the point in full, so it's worth reading without clicking. No cliffhanger.
- It may open with **one** real question the reader would ask, with the point right after it. Never two questions in a row. Never "Have you ever wondered", "Ever felt", "Imagine…". A first-person line or the claim itself are fine openers.
- It argues the point; the Summary describes the Post. Never copy the title or the Summary. Never "In this post I…".
- No hashtags (the author may add up to 2 by hand at the Checkpoint). No emoji. No bait ("comment X", "agree?", "thoughts?", "link in comments").
- Last line: a plain lead-in that can vary ("Full post:", "More here:", "I wrote it up here:") and the real URL, on its own line.
- It states no outside fact (a number, a finding, what a source says) that the Post doesn't. The Teaser inherits the Post's Fact trace and needs none of its own.
- British spelling.

## Steps

1. Build the URL: `baseURL` from `hugo.toml` + `posts/` + the Post's `slug` + `/`, giving `https://oliverblms.github.io/posts/<slug>/`.
2. Write `work/<slug>/teaser.md`. The body after the frontmatter is exactly what the author pastes into LinkedIn:
   ```markdown
   ---
   approved: false
   url: https://oliverblms.github.io/posts/<slug>/
   ---
   <Opening line.> <The Post's point in 1–3 sentences.>

   Full post: https://oliverblms.github.io/posts/<slug>/
   ```
3. Run `python .claude/skills/post/scripts/scan.py teaser work/<slug>/teaser.md --post content/posts/<slug>.md`.
4. Spawn the `voice-reviewer` subagent with mode `teaser`, the Teaser path and the Post path.
5. Write `work/<slug>/teaser-checks.md` (overwrite on every run):
   ```markdown
   ---
   stage: teaser
   first_sentence_chars: <from the scan>
   teaser_chars: <from the scan, without the link line>
   ---

   # Teaser checks

   ## Scan (scan.py)
   <scan.py output, unchanged>

   ## Review (voice-reviewer)
   - States the point in full: <yes/no + line>
   - Argues rather than describes: <yes/no + line>
   - Holds the point back as a cliffhanger: <yes/no + line>
   - <location>: "<flagged text>". <rule>. Suggested fix: <fix>
   ```

## Checkpoint

Show the Teaser exactly as it will be pasted, its character counts (first sentence; total without the link line), the flags with suggested fixes, and the path. Then go / steer / redo.

## Finish (on "go")

1. Re-read `teaser.md` (the author may have edited it) and set `approved: true` in it.
2. In `content/posts/<slug>.md`, set `draft: false` and overwrite `date` with the current time (`date +%Y-%m-%dT%H:%M:%S%:z`). The URL has no date in it, so this is safe, and the list shows the publish day.
3. Run `hugo list all` and check the Post's permalink equals `teaser.md`'s `url`. If it doesn't, say so and stop before step 6.
4. Show the Teaser ready to paste.
5. Ask in one line: "Save this Post and Teaser as a Voice sample?" If yes:
   - If `.claude/skills/post/voice/samples/` already holds 5 files, list them and ask which to drop; delete that file.
   - Write `.claude/skills/post/voice/samples/<slug>.md`, lightly corrected if the author asks, in British spelling:
     ```markdown
     ---
     post: <slug>
     added: <YYYY-MM-DD>
     ---
     <post>
     <Post title>

     <Post body, no frontmatter>
     </post>

     <teaser>
     <Teaser body as approved, including its link line>
     </teaser>
     ```
6. Print the git commands for the author to run. Add files by name only, never `git add -A` or `git add .`. Run none of them.
   ```
   git add content/posts/<slug>.md
   git add .claude/skills/post/voice/samples/<slug>.md      # only if a sample was saved
   git rm .claude/skills/post/voice/samples/<dropped>.md    # only if a sample was dropped
   git commit -m "Publish: <title>"
   git push
   ```
7. Print: "After the site deploys, check https://oliverblms.github.io/posts/<slug>/ in LinkedIn Post Inspector (https://www.linkedin.com/post-inspector/) before posting the Teaser. It also refreshes LinkedIn's cached preview."
8. The Idea is done. `/post` with no argument no longer lists it. Its working folder stays in place.
