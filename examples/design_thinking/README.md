# Example: Design Thinking (a real incremental lineage)

This campaign is the one shown in the demo GIF. It is a **worked example of the
core method**. Hold everything constant, change one variable, record it, and
judge whether it helped.

The outputs are infographics generated with [NotebookLM](https://notebooklm.google.com)
under the **FUJI method** (a YAML "style spec" passed as the generation prompt;
the *content* comes from the notebook source, the *style* from the spec).

## The lineage

| Experiment | Variable changed | Result | text_accuracy | visual_fidelity |
|---|---|---|---|---|
| `dt_v1` (baseline) | none (standard detail) | Strong style, but dense small text is garbled by the renderer ("cntangled", "tanglole") | 3 | 9 |
| `dt_v2` | `detail`: standard to **concise** | Body text cleans up, but a large ornate serif title gets garbled to "BUILLD" | 6 | 9 |
| `dt_v3` | `heading_typography`: serif mix to **plain sans + spelling rule** | All text correct, concise body kept; headings plainer | 10 | 8 |

Each `experiment.yaml` records the single changed variable; each `input.txt`
holds the exact fuji prompt used. Open the eval UI to see baseline-vs-current
side by side with the prompt and the hand scores:

```bash
hunch --root examples/design_thinking eval dt_v3
```

## Export the scorecard

Run this command from the repository root to save the Markdown scorecard.

```bash
hunch --root examples/design_thinking scorecard > scorecard.md
```

The redirected report uses UTF-8. Each experiment lists its parent, changed
variable, and human scores. In `dt_v3`, the changed variable was
`heading_typography`.

| Dimension | Parent score (`dt_v2`) | Human score (`dt_v3`) | Change |
| --- | --- | --- | --- |
| `text_accuracy` | 6 | 10 | +4 |
| `visual_fidelity` | 9 | 8 | -1 |

`Root` marks an experiment without a parent. An absent, empty, or whitespace-only
score appears as `Missing`. The change is the child's score minus its parent's score.
Both rubrics must have the same overall instructions and define the human-scored
dimension once, with matching descriptions, numeric limits, and anchor labels
at the same positions. Limits accept quoted numbers. Anchor positions accept
integers and their quoted equivalents. Ambiguous dimensions, invalid limits,
or different scoring instructions give `Incomparable rubrics`.

The exporter reads regular files in the campaign and skips symbolic links and
Windows junctions in child entries. An `experiments` directory that is itself
a link to a location inside the campaign is followed. Select a rubric by its
local filename (`Human Review.yaml`) or stem (`Human Review`). A stem reference
like `Human Review` also matches `human_review.yaml` if the literal stem is
absent. If no filename matches, a declared name such as `UX: Clarity` must
identify one usable rubric. An ambiguous name, an unreadable or invalid file,
a skipped link with a matching filename, or a path reference leaves the rubric
unavailable. The report keeps the recorded scores and marks the comparison
`Incomparable rubrics`.

Without `--root`, the scorecard searches upward for a regular
`hunch_project.yaml` and skips linked markers. A regular marker that cannot be
read for permission or lock reasons stops the export with an error before any
scores print. The evaluation UI and MCP rubric lookup can use rubric links
whose targets are inside the campaign.

An empty or duplicate experiment ID stops the export before it prints a report.
In variable values, `\n` represents a line break, `\t` a tab, `\u0020` a
leading, trailing, or repeated space, and `\\` a literal backslash. Other
controls also have visible escapes, such as `\u0000` for NUL.

## Why the title broke, and how one change fixed it

NotebookLM does not *typeset* infographic text. It **paints** it as part of a
generated image, so letters can double, drop, or swap. Going `concise` reduced
the crowded body text (fewer errors) but promoted a large ornate **serif**
headline, the single riskiest place for letterform corruption. Constraining
headings to plain sans-serif with an explicit spelling rule (`dt_v3`) removed
the corruption source. That is the whole point of the tool: a human caught the
flaw, changed **one** thing, and verified the improvement.

## Blind review

From the repository root, start the reviewer on a disposable copy of the campaign.
The UI reads the two checked-in PNGs for `dt_v3` and its baseline, `dt_v2`.
The preview covers the printed provider mark in the lower right corner.
All other pixels in these PNGs match the source. The ordinary scoring page
displays the original images.

In `hunch_project.yaml`, each `blind_image_masks` entry names an experiment,
its verified pixel digest and a rectangle (`left, top, right, bottom`).
The digest is SHA-256 over the width and height as two unsigned 32-bit
big-endian integers followed by the oriented RGBA bytes in row order, after
any embedded ICC profile has been applied.
Lossless re-exports with the same pixels use the same mask. If a designated
image changes, verify its pixels and rectangle before updating the entry.
Every NotebookLM image needs a verified pixel rule or an exact match to a
legacy mask, including images from new experiment IDs. For an image you have
checked for visible attribution and found clean, set its verified pixel digest
and use `rectangle: null`. Restart the evaluator after editing the configuration.
Older configurations keyed by encoded-file SHA-256 require an exact match
for every image on the ballot.

```bash
demo=$(mktemp -d)
cp -R examples/design_thinking "$demo/campaign"
hunch --root "$demo/campaign" eval --blind dt_v3
```

Open `http://127.0.0.1:8888/`. Each new review assigns the images to A and B
at random. Refreshing the comparison URL keeps that assignment while the
server is running. Select **A**, **B** or **Tie** to record the choice and reveal
both experiment IDs. Choosing the child records `better`, choosing the baseline
records `worse`, and a tie records `equivalent` in the child's
`experiment.yaml`. The baseline manifest stays byte-identical.

Blind review accepts still PNG, JPEG, GIF and WebP images. It applies embedded
ICC profiles and preserves PNG gamma, chromaticity and sRGB fields when they
describe the displayed pixels. For UTF-8 TXT, Markdown, YAML and JSON, the
preview omits a recognized leading provider tag such as `[stub_local]`. The
evaluator withholds text that identifies either experiment, names a provider,
quotes a hypothesis or includes labeled scores.

Voting pauses while either experiment is running. A failed or timed-out run
must finish successfully before its retained output can be judged. Local
runners and voters under the same user account share locks and preference
revisions in `~/.hunch-kit-locks`. The baseline can be read-only. If an output
changes or another reviewer records a preference, start a new review. This
also applies when both reviewers choose the same option. Edits to notes are
preserved. After a vote, the comparison URL shows the choice and mapping for
the rest of the session.

The ordinary scoring form checks its revision on save. Reload a stale form
to see the latest preference. Score clients that omit the revision can still
update individual scores.

The ordinary experiment list also offers **Blind comparison** for children.
For the root's rubric and scores, open `/eval/dt_v1`.

## Reproducing (NotebookLM)

The outputs were generated with the `notebooklm` CLI ([notebooklm-py](https://github.com/teng-lin/notebooklm-py)):

```bash
notebooklm create "Design Thinking"
notebooklm source add design_thinking_source.md -n <notebook_id>
# style spec (the fuji YAML) is passed as the instruction; detail is the variable
notebooklm generate infographic "$(cat tech_neon_art_concise.yaml)" \
  -n <notebook_id> --orientation portrait --detail concise
notebooklm download infographic result.png -n <notebook_id>
```

`provider: notebooklm` in each manifest denotes an externally generated output.
There is no local provider script to run.
