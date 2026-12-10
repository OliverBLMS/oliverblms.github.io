---
name: post
description: Blog writing Pipeline. Takes one Idea through Research brief, Outline, Draft and Teaser, with a Checkpoint after each, and adds Ideas to the Backlog.
disable-model-invocation: true
argument-hint: '[ "<idea text or link>" | idea "<text>" | <slug> [brief|outline|draft|teaser] ]'
allowed-tools: Bash(grep *) Bash(ls *) Bash(cat *) Bash(date *) Bash(python .claude/skills/post/scripts/scan.py *) Bash(python .claude/skills/post/scripts/log_call.py *) Bash(hugo list *)
---

# /post

Arguments: $ARGUMENTS

## Current state

Approval flags:
!`(grep -sH "^approved:" work/*/brief.md work/*/outline.md work/*/draft-checks.md work/*/teaser.md || true) | grep . || echo "(no working files)"`

Working folders:
!`ls -1 work 2>/dev/null | grep . || echo "(none)"`

Backlog (ideas.md):
!`cat ideas.md 2>/dev/null || echo "(no ideas.md)"`

## What to do

Run from the repo root. All paths are repo-relative. Terms (Idea, Backlog, Research brief, Outline, Draft, Post, Summary, Teaser, Checkpoint, Voice) are as in `GLOSSARY.md`.

**Routing** on the first word of the arguments:
- `idea` → append `- <rest of the text>` to the end of the list in `ideas.md` (create it with a `# Ideas` heading and a blank line if missing). Nothing else. Stop.
- an existing `work/<slug>/` folder → resume that Idea. If a second word is `brief`, `outline`, `draft` or `teaser`, force that stage instead.
- nothing → list. First the Ideas in progress: each folder in `work/` whose `teaser.md` isn't `approved: true`, with its next stage. Then the Backlog: the top-level bullets of `ideas.md`, numbered (indented lines belong to the bullet above). Ask which to work on. An in-progress Idea resumes; a Backlog Idea is started.
- anything else → start a new Idea from the arguments (text or link).

**Starting an Idea**
1. Propose a slug: lowercase ASCII words joined by hyphens, a few words from the gist of the Idea. The slug fixes the Post URL forever, so show it and wait for "go" or a different slug.
2. Refuse a slug if `work/<slug>/` or `content/posts/<slug>.md` exists, and propose another.
3. Create `work/<slug>/idea.md`: frontmatter with only `created: <YYYY-MM-DD>`, then the Idea exactly as given (and the link, if any). For a Backlog Idea, copy its bullet text and all its indented lines unchanged, then remove them from `ideas.md`, so the Idea lives in one place only.
4. Run the brief stage.

**Resume**
- Check `work/<slug>/brief.md`, `outline.md`, `draft-checks.md`, `teaser.md` in that order. Resume at the first that is missing or lacks `approved: true` in its frontmatter.
- If that file exists but isn't approved, show its Checkpoint again from the file (summary, path, flags). Don't redo the work.
- If all four are approved, the Idea is done: say so and stop.
- Forcing a stage that comes before a later approved stage: warn in one line first. After the forced stage runs, set `approved: false` in every later stage file that exists. Delete nothing.

**Checkpoint protocol** (every stage)
- The stage writes its file, shows a short summary and the path, then ends its turn and waits for the author.
- **go**: re-read the stage file (the author may have edited it by hand), set `approved: true` in that stage's state file, say in one line that `/clear` is fine now because `/post <slug>` resumes, and go on to the next stage.
- **Steer** (any other reply with notes): revise the file per the notes, rerun the checks for the Draft and the Teaser, and show the Checkpoint again.
- **redo** plus notes: run the stage again from its inputs, with the notes, overwrite the file, and show the Checkpoint again.

## Stages

Read the stage file (with the Read tool) before running a stage:
- brief: `.claude/skills/post/stages/brief.md`
- outline: `.claude/skills/post/stages/outline.md`
- draft: `.claude/skills/post/stages/draft.md`
- teaser: `.claude/skills/post/stages/teaser.md` (also holds the finish)

## Rules that always apply

- Never commit or push. Never run `git add`. Print git commands for the author instead.
- Never write `<!--more-->`.
- Never pick a slug that is in use.
- Checks flag; they never rewrite. The author decides.
- Never read `.scratch/blog/voice/samples-raw.md`, or anything in `.scratch/`.
- British spelling in everything a reader sees.

## Voice (used by the draft and teaser stages only)

If this section is missing or cut short (for example after the conversation was compacted), the draft and teaser stages Read `.claude/skills/post/voice/voice-guide.md` and every file in `.claude/skills/post/voice/samples/` before writing.

!`cat .claude/skills/post/voice/voice-guide.md 2>/dev/null || echo "(Voice guide missing: .claude/skills/post/voice/voice-guide.md)"`

### Samples

!`cat .claude/skills/post/voice/samples/*.md 2>/dev/null || echo "(no Voice samples yet)"`
