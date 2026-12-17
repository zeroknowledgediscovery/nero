# Full-length prose-edited cohort

This is a **full-document mixed-intensity edit**, not a uniform rewrite of
every paragraph. It keeps all 15 unedited source stories untouched and
produces a complete edited edition of each. Both versions are AI-derived.
The workflow was fixed and run without consulting edited-text scores.

- The same eight GPT-5 and seven Gemini 2.5 Pro stories as in
  `manifest.json`. No additional generations or substitutions.
- Three AI line-edited spans in each story: the previously edited opening
  and two ~9,000-character passages starting near 30% and 62% of the original
  normalized length, snapped to paragraph boundaries. The line-edit prompt
  preserves POV, dialogue, story beats, names, and sequence while smoothing
  the prose. Each story keeps its original opening-to-ending scope.
- The remaining narrative receives a conservative, rule-based copyedit
  (chiefly contractions and removal of redundant wording). Paragraphs
  without a matching rule are unchanged. This intervention should not
  be described as a model rewriting every sentence.
- `full_edit_audit.json` records both hashes, lengths, 1-based inclusive
  paragraph spans, and numbers of remaining paragraphs touched.
  `assemble_full_edits.py` records the assembly logic and copyediting rules.
  Neither the source nor edited story text is published in Git.

## Score the edited editions

Save the privately supplied `nero_full_length_edits.zip` to the repo root.
No unzip needed. With the app password in `NERO_PASSWORD`:

```bash
git pull --ff-only
webapp/.venv/bin/python experiments/humanization/run_full_originals.py \
  --sources nero_full_length_edits.zip \
  --manifest experiments/humanization/full_edit_manifest.json \
  --out full_edited_scores
```

The existing runner verifies edited-text hashes and uploads each complete
edition as a text PDF. It keeps its original output filename
`full_originals.csv`; in this run those rows are edits. No code or model is
deployed, recalibrated, or changed by this command.

**Interpretation.** Compare decisions with the same 15 full originals, which
all scored AI-generated on the deployed 0.483629 cutoff. The hosted app
selects its normal deterministic 80,000-character crop from each normalized
document hash. An edit changes that hash, so the original and edited uploads
can score different passages. Report this as a deployed-app test, not a
content-matched causal estimate of the effect of editing. The audit also
makes it possible to see which line-edited spans fall in a later sampled
window. Edited editions have not been scored as part of preparation.
