---
name: "phase2-to-phase1"
description: "Experiment 3 round-trip verification for TBTA/TaBiThA: takes a verse's Phase 2 semantic encoding (the semantic_encoding column) and reconstructs equivalent Phase 1 text, then back-translates both the AI Phase 1 and the human Phase 1 through the editor /check API and flags each difference as True Discrepancy, Stylistic Variation or Missing Implicit Info. Use when the user asks to regenerate Phase 1 from Phase 2, round-trip or sync Phase 1 with Phase 2, find semantic drift between the phases, or run Experiment 3 on a verse or a list of verses."
---

# Phase 2 → Phase 1 round trip (Experiment 3)

Goal: rebuild Phase 1 from Phase 2, compare it with the human-authored Phase 1, and sort every
difference so the two phases can be kept in sync. Phase 2 is the source of truth in this skill.

**Status: draft v0.1.** The mapping in `references/phase2-to-phase1-mapping.md` is derived from the
Features table and a handful of pilot verses. Treat each row as a hypothesis until a pilot run confirms it,
and record corrections in that file.

## Ground rules

1. **Generate blind.** Never read the human Phase 1 before the AI Phase 1 is written. The scripts keep
   them apart: `parse_phase2.py` hides the human text unless `--with-human` is passed. Peeking turns the
   experiment into copying.
2. **Phase 2 decides the meaning; Phase 1 rules decide the form.** Every participant, tense, mood,
   number, polarity and implicit item in Phase 2 must appear in the Phase 1 text. The form follows the
   handbook rules (`phase1-handbook/03-rules-checklist.md`, `04-notation-reference.md`): one verb per
   clause, no third-person pronouns, brackets for subordinate clauses, level 0/1 words only (or
   pairings), and so on. If a Phase 2 meaning cannot be written in rule-compliant Phase 1, write the
   closest compliant text and say what was lost. Do not bend the rules silently.
3. **Do not copy the NIV.** Phase 2 is the only input. Never reconstruct verse wording from memory.
4. **Back-translation is the comparison surface.** Compare `/check` back-translations of the AI and
   human Phase 1, not the raw Phase 1 strings. `/check` status (ok/warning/error) is a rule-quality
   signal, not a verdict on meaning: in the pilot, most `error` results were level 2/3 vocabulary flags
   on otherwise sound text.

## Workflow

Scripts live in `scripts/`. Source data is the project's `Sources_*.tabitha.sqlite` (loaded from the
`.sql` snapshot, table `Sources`, Phase 2 in `semantic_encoding`, Phase 1 in `phase_1_encoding`).

1. **Pick verses.** Default scope: `status = 'Ready to Translate'` with both phases present. A pilot list
   of 30 verses is kept with the experiment; reuse it when tuning.
2. **Prepare blind packets.**
   `python3 scripts/roundtrip.py prepare --db <sqlite> --refs "Ruth 2:5" "Genesis 6:16" --out packets.json`
   Each packet has the readable tree and the referent list. For one verse on screen:
   `python3 scripts/parse_phase2.py <sqlite> "Ruth 2:5"`. Check `parse_errors` is empty; if not, say so and skip the verse.
3. **Reconstruct Phase 1** from each tree, clause by clause, using the mapping reference. Order of work:
   - Walk the clauses in order. Each `Clause` becomes one Phase 1 sentence (or a bracketed subordinate
     clause when its Type is relative, adverbial or object complement).
   - Realise each noun from its lemma, number, participant tracking, proximity and specificity; reuse the
     same noun wording at each mention of the same `ref` number.
   - Realise each verb from its lemma, sense, time, aspect, mood, polarity.
   - Turn adposition relations (`-Generic Genitive`, `-Name`, `-Part Whole`, ...) into the Phase 1
     construction listed in the mapping.
   - Add notation: `(imp)`, `_implicit` family, `(title)`, alternates, quote brackets, referent
     parentheses such as `You(Noah)`.
   - Check word levels with `phase1-handbook/05-vocabulary-and-complexity.md` and the ontology
     lookups described in `niv-to-phase1` step 5, rather than guessing. Do this for every noun and
     verb before writing the final text: in the first pilot, level 2/3 words left unpaired (shield,
     chariot, spear, pit) caused errors in Nahum 2:3 and Daniel 6:17.
   - Apply the pilot fixes in the mapping reference: no quote marks for `-SingleQuote` particles, no
     rhetorical tag unless Phase 2 says rhetorical, and the embedded subject inside the bracket after
     `cause` / `tell`.
4. **Write `ai_phase1.json`** as `{"<ref>": "<Phase 1 text>"}`, one entry per verse.
5. **Evaluate.**
   `python3 scripts/roundtrip.py evaluate --db <sqlite> --ai ai_phase1.json --out report.json --md report.md`
   This runs `/check` on the AI text and on the human text, compares the back-translations, and writes a
   preliminary flag. If `/check` reports a mechanical error in the AI text (spacing, bracket balance,
   unknown notation), fix it and re-run; do not change meaning to satisfy the checker. Limit to two fix passes.
6. **Confirm or override each flag** with the rubric below. Read both back-translations in full for
   every flagged verse. Preliminary flags are only a sort order.
7. **Report** one row per verse (format below), then a short summary: counts per flag, the verses that
   most need a linguist's decision, and any mapping rule that needs correcting.

## Classification rubric

Decide from the back-translations, then check Phase 2 to see which side is right.

| Flag | Use when | Typical signs |
|---|---|---|
| **True Discrepancy** | Phase 1 and Phase 2 convey different meanings | Different number or quantity, participant, tense or mood, polarity, semantic role, relation (who did what to whom), missing or extra event, wrong referent |
| **Stylistic Variation** | Same meaning, different phrasing | Word order, synonym or pairing choice, `and`/sentence splitting, article choice, quote punctuation, a different but equivalent construction for the same relation |
| **Missing Implicit Info** | Information present in one phase and absent in the other | Content only in Phase 2 (for example a clause tagged implicit, an implicit argument, an explained name) that Phase 1 omits, or the reverse. In back-translation it shows as `<<...>>` on one side only |
| **Match** | Back-translations are the same after normalising case and punctuation | Nothing to review |

For every non-Match row, also say **which side looks wrong** (Phase 1, Phase 2, or cannot tell) and why.
Say "cannot tell" when the answer depends on the source text or on a translation decision. Do not guess.

Edge rules:
- A difference that only exists because `/check` flagged a level 2/3 word is not a meaning difference.
- If both sides differ from each other and the Phase 2 value looks implausible (a typo-like value such as
  a decimal point), flag it as True Discrepancy and mark the Phase 2 side as suspect.
- When a Phase 2 feature has no known Phase 1 equivalent in the mapping, flag the verse "Needs review" and
  name the feature. Add it to the mapping file afterwards.

## Report format

One row per verse, in this order: Verse · Flag · Which side looks wrong · AI back-translation · Human
back-translation · What differs (one sentence). Put True Discrepancies first. Keep long Phase 1 strings
out of the table; give them in a follow-up block for flagged verses only.

## Known limits

- The referent list after `|` in Phase 2 has two kinds of prefix (`A…`, `C…`) whose meaning is not
  confirmed. The parser keeps the text and ignores the prefix.
- About 45 feature codes in the Ready set are not defined in the Features table; they print as `?x`.
- `/check` is an external service with no published rate limits. The scripts use 4 workers and retry.
  If outbound access to editor.tabitha.bible is blocked, say so and stop; do not fake back-translations.
- The Features table gives code meanings, not how Phase 1 authors wrote them. Where the mapping
  disagrees with how human Phase 1 is written, the human corpus is evidence, but it is also what this
  experiment is testing. Flag it rather than copying it.

## Reference

- `references/phase2-notation.md`: how a Phase 2 token, tag and bracket is laid out.
- `references/phase2-to-phase1-mapping.md`: Phase 2 feature → Phase 1 notation, with confidence per row.
- Rules and notation source of truth: `phase1-handbook/` in the TBTA-experiments repo.
- `/check` details: `skills/tabitha-editor-api`.
