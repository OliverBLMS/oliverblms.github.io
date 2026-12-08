# Stage: outline

**Job:** turn the chosen angle into the agreed structure of the Post, before any prose.

**Inputs:**
- `work/<slug>/brief.md`: its `chosen_angle`, that angle's section, **Key facts** and **Quotes** only. Never use anything under "Unconfirmed".
- `work/<slug>/idea.md`.

**Output:** `work/<slug>/outline.md`. It's a working document: plain and concise, no AI filler. The Voice isn't required.

## Rules

- One idea. The point in one sentence.
- 3–7 paragraphs planned, no headings.
- The ending is a concrete step the reader can take, not a recap.
- Sources to link inline come only from Key facts.
- Quotes keep their `[wording unverified]` flag.
- Carry the angle's "Your experience" question into the Outline, so the author can answer it here or in a steer note. If the author has answered it, use the answer in the paragraph plan.

## Template

```markdown
---
stage: outline
idea: <slug>
approved: false
---

# Outline: <chosen angle's claim>

## Point
<The Post's one idea, in one sentence.>

## Your experience
<The angle's question for the author. The author answers here, or in a steer note.>

## Paragraphs
1. Opening: <first-person line or the claim itself; the point stated early>
2. <one line: what this paragraph says>
3. <…>

## Ending
<The concrete step the reader can take. Not a recap.>

## Links to use inline
- <Key fact> → [Source](url) (paragraph N)

## Quotes
- "<quote>" [wording unverified] [Source](url), under "<locator>"   (or "None")
```

## Checkpoint

Show the point, the paragraph plan (one line each), the ending step, the open experience question, and the path. Then go / steer / redo.
