# Stage: brief (Research brief)

**Job:** get a Research brief for the Idea and let the author pick the angle.

**Inputs:** `work/<slug>/idea.md`. On a redo: the current `brief.md` and the author's notes.

**Output:** `work/<slug>/brief.md`, written by the `researcher` subagent. This stage sets only `chosen_angle` and `approved`.

## Steps

1. Read `work/<slug>/idea.md`.
2. Spawn the `researcher` subagent. Put in its prompt:
   - the slug;
   - the Idea text verbatim, and the link if there is one;
   - the target path `work/<slug>/brief.md`;
   - today's date (`YYYY-MM-DD`);
   - on a redo: the word "redo" plus the author's notes. The researcher reads the existing brief itself and keeps to the redo budget.
3. When it returns, Read `work/<slug>/brief.md`.

## Checkpoint

Show:
- "What I found" (2–3 sentences). Say "Thin evidence" first if the frontmatter has `evidence: thin`.
- The claim line of each angle.
- `searches_used` and `fetches_used`.
- The path.

Then ask the angle question with `AskUserQuestion`: one option per angle, labelled with its claim. The built-in "Other" takes steer or redo notes. This is the Pipeline's only menu.

- **An angle picked** (this is the "go"): in the brief's frontmatter, set `chosen_angle: "<the claim>"` (quoted) and `approved: true`. Add the one-line `/clear` hint and go on to the outline stage.
- **Free text**: steer or redo, per the Checkpoint protocol. Steers such as dropping an angle or adding one the author suggests can be edited into `brief.md` here, keeping the template's shape. A redo calls the researcher again.
