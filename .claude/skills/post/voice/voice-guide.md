# Voice guide

## What it covers

The Voice applies to everything a reader sees: a Post's title, the Draft, the Summary and the Teaser. The Research brief and the Outline are working documents. They only need to be plain and concise, with no AI filler.

The Voice is the author on a good day: the author's own moves and wording, with the grammar fixed and the AI tells removed, even where the author used them.

## How to write

Each rule says why, so the writer can apply it to cases the rule doesn't name.

1. **Start with yourself, then the turn.** Open with a short first-person line about how you relate to the topic ("I like diagrams."), then the tension ("But I also noticed…"). Readers trust someone who has a stake in the topic. Don't open this way every time, or it becomes a formula.
2. **One idea, and say it early.** The first paragraph states the point. If it can't be said in one sentence, the Post isn't ready.
3. **Use practitioner detail.** Name the real things: network zones, a one-off project deliverable, pre-, mid- and post-project checks. Concrete detail from real work is what makes a Post worth reading, and it takes the place of claims that something matters.
4. **Own your opinions.** Take a clear position. Use "In my experience" or "for me at least" to say whose view it is, at most once or twice per Post. Never use empty hedges ("it could be argued"), which make the reader do the work.
5. **Write like you talk, then tidy.** Contractions and *I* / *you* are fine, and so is a little repetition for emphasis ("I like diagrams. I like architecture diagrams."). Fix grammar and Dutch-English slips (*untrustful* → *untrustworthy*, *at the end* → *in the end*), because readers should hear the author, not their typos.
6. **Use short, common words.** Write *use*, *help* and *is*, not *utilise*, *facilitate* and *serves as*. Plain words read faster and don't sound like AI.
7. **Vary sentence length.** Mix a few short sentences with a longer one, and check any sentence over 25 words. A uniform rhythm is itself an AI tell.
8. **End on the concrete step.** The last paragraph is the most practical thing the reader can do (for example: govern diagrams over time, or generate them from a living repository). Don't recap, don't add a moral, don't end with "in the end…".
9. **Link sources inline** where you make the claim. No reference list.
10. **Plain prose.** No headings in a Post. Use lists only for real steps.
11. **British spelling** (*colour*, *organise*, *behaviour*, *artefact*, -ise endings). The site's locale is en-GB, and the text should match it. `scripts/scan.py` flags common US forms.

## Shape and length

- 250–500 words, hard limit 600.
- 3–7 short paragraphs, 1–4 sentences each, no headings.
- The title is a plain statement or claim in sentence case, with no exclamation mark and no pun. Example: "Why nobody reads your architecture diagrams".

## Banned patterns

Each item says what to do instead. These are the general AI-writing tells, adjusted for this author.

**Vocabulary**
- Don't use: *delve, tapestry, testament, intricate, meticulous(ly), pivotal, crucial, vibrant, realm, interplay, underscore, showcase, foster, bolster, garner, enduring, multifaceted, camaraderie, palpable, solace, unravel, amidst, seamless, empower, facilitate*. Use the plain word or cut it.
- Check usage, don't ban: *landscape* (figurative), *quietly*, *steady* (as filler), *rich*, and the architecture terms *leverage*, *robust*, *streamline*, *transform*. They're real words in architecture writing; keep them only where they say something exact.
- Don't use stiff swaps. Write *use*, *try*, *wrote*, *start*, *help*, not *utilise*, *attempt*, *authored*, *initiate*, *facilitate*.
- Don't use promotional words: *groundbreaking, renowned, profound, nestled, in the heart of, a diverse array of, commitment to*.
- Don't start a sentence with *Additionally*, *Moreover*, *Furthermore* or *Notably*. Usually just start the sentence.

**Phrasing**
- No significance claims: *serves as a testament*, *plays a crucial role*, *highlights the importance of*, *marks a shift*, *sets the stage for*, *in today's fast-paced world*, *evolving landscape*. Say the concrete fact instead.
- No "-ing" tails that comment on the sentence before them (*..., highlighting X*, *..., ensuring Y*). End the sentence, or make the point its own sentence.
- Don't dodge *is* and *has*. Write *is*, not *serves as* or *stands as*. Write *has*, not *boasts* or *features*.
- **Contrast pair: one allowed.** At most one *not X but Y* / *it's not X, it's Y* / "X doesn't… Y does." per Post or Teaser, and only when it carries the main point, never as decoration.
- No reflex triples. List two things, or four, or one, as the facts require.
- No vague sources: *experts say*, *many believe*, *studies show*. Name and link the source, or drop the claim.
- No hedging about sources: *based on available information*, *while details are limited*.
- No chatbot talk: *Certainly*, *Great question*, *I hope this helps*, *let me know*, *Here's a...*.
- No stale metaphors: *a double-edged sword*, *the elephant in the room*, *earns its keep*. When a literal phrase exists, use it.
- **Corporate idioms banned:** *bring value to the table, move the needle, low-hanging fruit, game-changer*.
- **One fresh reference allowed.** At most one playful or cultural reference per piece ("one diagram to rule them all").
- Don't turn verbs into nouns. Write *decide*, not *make a decision*.

**Structure**
- No closing summary (*In summary*, *In conclusion*, *Overall*, *Ultimately*) or a last line that restates the Post.
- No "challenges and future outlook" ending, and no upbeat moral.
- No warm-up opening (*In an era where...*, *Have you ever wondered...*). Start with the point.
- No headings in a Post.

**Rhythm**
- Don't give every sentence the same length or shape.
- Don't call the same thing by a new name each time. Repeat the noun.

**Formatting**
- No bold inside prose. No "**Label**: text" bullets.
- No emoji.
- Don't turn an argument into bullets. Use bullets only for truly separate items, like steps.
- No em dashes as a stylistic tic. Use a full stop, comma or brackets.
- Teasers: no hashtags, no "Thoughts?" or "Agree?" closers.

**Watch the author's own leaks.** *crucial role*, *facilitate*, *bring value to the table* and recap endings turned up in the author's own writing. Flag them like any other banned pattern.

### Checklist

- Can the main point be said in one sentence, and does the first paragraph say it?
- Any word from the banned vocabulary list? Any "check usage" word that isn't exact?
- Any *serves as / stands as / boasts / features* where *is* or *has* would do?
- Any sentence ending in a comment-style "-ing" clause?
- More than one contrast pair, or one that isn't the main point? Any reflex triple, vague source, or significance claim?
- Any closing summary, moral, or "challenges ahead" ending? Does it end on a concrete step?
- More than one cultural reference? "In my experience" / "for me at least" more than twice? Any empty hedge or corporate idiom?
- Any bold, emoji, heading, label-colon bullet, or em dash?
- Do sentence lengths vary? Any sentence over 25 words that should be split?
- Is every claim either concrete and linked, or cut?
- Any US spelling?
- Read aloud: does it sound like the samples?

## How a piece is checked

Two passes run after a Draft is written and before the Draft Checkpoint. The same passes run on the title, the Summary and the Teaser.

1. **A mechanical scan**, `scripts/scan.py`, for banned words and phrases, bold, emoji, em dashes, sentences over 25 words and US spellings, plus the shape rules.
2. **A review in a fresh context** by the `voice-reviewer` agent, which applies this guide and its checklist and reports each flagged line with a suggested fix.

The author sees the flags at the Checkpoint and decides what changes. Nothing is rewritten automatically.

## Samples

The samples in `voice/samples/` are lightly corrected Post + Teaser pairs by the author, one pair per file. Match their moves and rhythm, not their topics. At the final approval of a Post, the author may save it and its Teaser as another pair, up to 5 pairs.
