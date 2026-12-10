# Stage: brief (Research brief)

**Job:** get a Research brief for the Idea, check it, and let the author pick the angle.

**Inputs:** `work/<slug>/idea.md`. On a redo: the current `brief.md`, `research-log.md` and the author's notes.

**Outputs:**
- `work/<slug>/brief.md` and `work/<slug>/research-log.md`, written by the `researcher` subagent.
- `work/<slug>/research-calls.jsonl`, the raw list of every web call, written by the researcher's hook and collected here.

This stage sets only `chosen_angle` and `approved`, and may move a Key fact to Unconfirmed (step 6).

**Old briefs:** a `brief.md` with `approved: false` and no `log:` field in its frontmatter was written before the research rules. Don't show its Checkpoint. Say "This brief predates the research rules; redoing it." and run a redo. An approved old brief belongs to a finished Post; leave it alone.

## Steps

1. Read `work/<slug>/idea.md`.
2. Run `python .claude/skills/post/scripts/log_call.py reset`.
3. Spawn the `researcher` subagent. Put in its prompt:
   - the mode: `brief`;
   - the slug;
   - the Idea text verbatim, and the link if there is one;
   - the target paths `work/<slug>/brief.md` and `work/<slug>/research-log.md`;
   - today's date (`YYYY-MM-DD`);
   - on a redo: the word "redo" plus the author's notes. The researcher reads the existing brief and log itself and keeps to the redo budget.
4. When it returns, run `python .claude/skills/post/scripts/log_call.py collect <slug> brief` (`redo` instead of `brief` on a redo). If it reports no calls, the hook didn't run; the scan in step 5 says so too.
5. Run `python .claude/skills/post/scripts/scan.py brief work/<slug>/brief.md`.
6. **Grounding repair.** For every `has no log entry` flag on a Key fact `K<n>`: move that fact from "Key facts" to "Unconfirmed" with the reason `not in log`, and remove `K<n>` from every angle's Backing. Don't renumber the other Key facts. Note each one for the Checkpoint.
7. **Name check.** Read the queries and fetch prompts of this run in `work/<slug>/research-calls.jsonl` (the lines after the last `{"run": …}` line) against `idea.md`. Flag any that contain a person's name, the author's employer, a client, a colleague, or anything else from the Idea that identifies a person or organisation. Fetching a public link that is itself the Idea is fine. Add each flag to the Notes of the latest run in `research-log.md` as `Privacy: <tool> call <n> sent "<text>"`.
8. Read `work/<slug>/brief.md`.

## Checkpoint

Show, in this order:
1. Privacy flags, if any, first: **Privacy: query N sent "<text>"**. They never block "go"; the call has already gone out.
2. "What I found" (2–3 sentences). Say "Thin evidence" first if the frontmatter has `evidence: thin`.
3. The **Weakest point** line from `## Quality`, and each principle marked `weak` with its reason. Leave out principles marked `ok`.
4. One counts line, e.g. `6 Key facts: 4 confirmed, 2 abstract only · 3 Unconfirmed · sources T1 2 (1 peer-reviewed), T2 3 · 11 searches, 14 fetches`.
5. Every `scan.py brief` flag in full, and one line per Key fact moved in step 6.
6. The claim line of each angle.
7. The paths of `brief.md` and `research-log.md`. Never show the log's content.

Then ask the angle question with `AskUserQuestion`: one option per angle, labelled with its claim. The built-in "Other" takes steer or redo notes. This is the Pipeline's only menu.

- **An angle picked** (this is the "go"): in the brief's frontmatter, set `chosen_angle: "<the claim>"` (quoted) and `approved: true`. Add the one-line `/clear` hint and go on to the outline stage.
- **Free text**: steer or redo, per the Checkpoint protocol. Steers such as dropping an angle or adding one the author suggests can be edited into `brief.md` here, keeping the template's shape. A redo runs this stage again from step 2 with "redo".

## Add fact (used by the outline and draft stages)

When a steer brings an outside fact the brief lacks (a number, a date, a research finding, what a standard, product, law or named person says), check it before using it:
1. Run `python .claude/skills/post/scripts/log_call.py reset`.
2. Spawn the `researcher` with: the mode `add fact`, the slug, the claim as the author gave it, the URL if any, the paths of `brief.md` and `research-log.md`, and today's date.
3. Run `python .claude/skills/post/scripts/log_call.py collect <slug> add-fact`, then `scan.py brief`, and apply steps 6–7 above.
4. Report one line: `Added K7 (confirmed)` or `Unconfirmed: <reason>`. A fact that failed can be cut, or linked and waived at the Draft Checkpoint.
