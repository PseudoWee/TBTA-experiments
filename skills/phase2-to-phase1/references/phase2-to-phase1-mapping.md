# Phase 2 feature → Phase 1 notation (draft v0.1)

How to read the **Evidence** column. Measured over the 8,324 Ready to Translate verses that have both phases.
`P2→P1` is the share of verses with the Phase 2 feature that also carry the Phase 1 marker.
`P1→P2` is the share of verses with the Phase 1 marker that also carry the Phase 2 feature.

- **High**: both shares 0.90 or more. Apply the mapping. A mismatch is probably a real difference.
- **Medium**: one share is 0.50 or more. Apply, but expect legitimate variation. Check both sides before flagging.
- **Low / none**: not measured, or the shares are small. Do not flag a mismatch without reading the verse.

A low `P2→P1` with a high `P1→P2` means Phase 1 authors leave the marker out often. Those are the main
source of **Missing Implicit Info** and should be reviewed by a linguist, not corrected automatically.

## Clause level

| Phase 2 | Phase 1 | P2→P1 | P1→P2 | Confidence |
|---|---|---|---|---|
| Illocutionary Force = Imperative | `You(<addressee>) (imp) <verb> …` (plural addressee also allowed) | 0.94 | 0.97 | High |
| Illocutionary Force = Jussive | `<Noun> (jussive) <verb>` | not measured | | Low |
| Illocutionary Force = Suggestive 'let's' | `We(<X>) _incl <verb> … _suggestiveLets` | 0.28 | 1.00 | Low: Phase 1 often omits it |
| Illocutionary Force = Content / Yes-No Interrogative | question sentence ending in `?` | not measured | | Medium |
| Rhetorical Question = Content Rhetorical Question, Yes-No Question Expects 'Yes' / 'No' | `(rhetorical)`, `(yesrhetorical)` or `(norhetorical)` before the sentence, then the question. Use only when Phase 2 carries a Rhetorical Question feature. A plain Yes-No Interrogative is just a `?` question (2 Samuel 7:5: the AI wrongly added `(norhetorical)`) | not measured | | Medium |
| Rhetorical Question = Equivalent Statement | `(statement)` + the statement form, after the question | 0.60 | 0.96 | Medium |
| Alternative Analysis = Literal Alternate / Dynamic Alternate | `(literal) …` then `(dynamic) …` | 0.82 | 0.93 | Medium |
| Alternative Analysis = Primary / First Alternative Analysis | `(primary)` / `(alternate-1)` | not measured | | Low |
| Alternative Analysis = Biblical Units / Contemporary Units | `(literalunits)` / `(modernunits)` | not measured | | Low |
| Vocabulary Alternate = Complex / Simple | `(complex) …` then `(simple) …` | 0.67 | 0.98 | Medium |
| Implicit Information = Implicit Situational | `(implicit-situational) <clause>` | 0.53 | 0.84 | Medium |
| Implicit Information = Implicit Subactions | `(implicit-subaction) <clause>` | 0.28 | 0.91 | Low: often omitted in Phase 1 |
| Implicit Information = Cultural / Historical / Background / Argument | `(implicit-cultural)`, `(implicit-historical)`, `(implicit-background)`, `(implicit-argument)` | not measured | | Low |
| Location = Discourse Title | `(title) …`, present tense | 0.78 | 0.98 | Medium |
| Location = Study / General / Cross Reference / Hebrew-Name Footnote | `(footnote)` at the end of the verse | 0.03 | 0.01 | **Unclear**: the two sets barely overlap. Do not use until a linguist says how footnotes map |
| Marker `R-` lemma Paragraph | `(paragraph)` or `_paragraph` at the start of the paragraph | 0.96 | 0.93 | High |
| Type = Independent / Coordinate Independent | a separate Phase 1 sentence; coordinate ones start with `And` | not measured | | Medium |
| Type = Restrictive / Descriptive Thing Modifier | relative clause `[that …]` / `[who …]` after the noun | not measured | | Medium |
| Type = Event Modifier (Adverbial Clause) | `[Before …]`, `[because …]` and similar | not measured | | Medium |
| Type = Patient (Object Complement) | bracketed complement after the verb; no `that` | not measured | | Medium |
| Particles `-QuoteBegin` … `-QuoteEnd` | direct quote `["…"]` with the closing quote mark at the end of the last sentence | not measured | | Medium |
| Particles `-SingleQuoteBegin` … `-SingleQuoteEnd` | write the word plainly (`Purim`, `pur`); never emit quote marks. Quote characters give `token:syntax` errors (Esther 9:26: 3 errors) | not measured | | Medium |
| Verb `cause` / `tell` with a different-participant complement | put the embedded subject inside the bracket: `causes [me(Paul) to be very happy]`, not `causes me(Paul) [to be happy]` (Philemon 1:7: 5 errors) | not measured | | Medium |
| Speaker / Listener | the referent inside `You(<…>)` and `I(<…>)` | not measured | | Medium |

## Noun phrase and noun

| Phase 2 | Phase 1 | P2→P1 | P1→P2 | Confidence |
|---|---|---|---|---|
| NP Implicit = Optional Agent of Passive | `by <Agent> _implicitActiveAgent` | 0.43 | 0.88 | Medium: Phase 1 often omits the agent |
| NP Implicit = Implicit Argument / Implicit Phrase | `<X> _implicit` | 0.66 | 0.41 | Low: Phase 1 uses `_implicit` more widely than Phase 2 marks it |
| NP Implicit = Implicit but Necessary | `<X> _implicitNecessary` | 0.87 | 0.42 | Medium |
| NP Implicit = Explanation of Name | `<Name> named the <kind> _implicit…` (the human text in Mark 11:1 uses `_implicitType`; confirm the current tag with the handbook) | 0.44 | 0.71 | Medium |
| NP Implicit = Dynamic / Literal Expansion (Metonymy) | `<X> of <Y> _dynamicExpansion` / `_literalExpansion` | 0.49 / 0.76 | 0.71 / 0.60 | Medium |
| Noun Person = First / Second | pronoun with referent: `I(<lemma>)`, `You(<lemma>)` | not measured | | High (handbook rule 0.1) |
| Noun Person = First Inclusive / Exclusive | `we(<X>) _incl` / `_excl`, plural pronouns only | 0.22 / 0.23 | 0.95 / 0.92 | Medium: do not tag singular first person |
| Noun Number = Plural / Dual | plural noun; dual with `both … _dual` | not measured | | Medium |
| Noun Participant Tracking = First of Multiple Mentions vs Routine | indefinite (`a`) vs definite (`the`, `that`) wording | not measured | | Low: check on the pilot |
| Noun Proximity | `this` / `that` / `these` / `those` | not measured | | Low |
| Noun referent number | the same wording at every mention of the same number | n/a | | High (handbook rule 0.36) |

## Verb and relations

| Phase 2 | Phase 1 | P2→P1 | P1→P2 | Confidence |
|---|---|---|---|---|
| Verb Polarity = Negative | `not` / `never` / negated form | 0.93 | 0.93 | High |
| Verb Mood = 'must' / 'should' Obligation | `must` / `should` | 0.77 / 0.82 | 0.85 / 0.83 | Medium |
| Verb Mood = 'might' / 'may' / Probable / Definite Potential | `might` / `may` / `will probably` / `will certainly` | not measured | | Low |
| Verb Time other than Discourse | tense words or `_future`, `_unknownFuture`, `_past` | not measured | | Low: an imperative with Time "A Year from Now" (Genesis 6:16) shows no tense in Phase 1 |
| Verb sense (`#1A`, `#1B`) | sense suffix only when needed: `word-B` | not measured | | Low |
| Adposition `-Generic Genitive`, `-Owner` | `X's Y` or `Y of X` | | | Medium |
| Adposition `-Name` | `<kind> named <Name>` | | | Medium |
| Adposition `-Kinship` | `X's son` | | | Medium |
| Adposition `-Part Whole`, `-Body Part` | `the top of the wall`, `Mary's hand` | | | Medium |
| Adposition `-Quantity` | number plus unit; read lemma `.5` as 0.5 | | | Medium: see Genesis 6:16 |
| Adposition `-Title`, `-Nationality`, `-Region / Realm of Authority` | `king Herod`, `Hebrew man`, `king of the Israelites` | | | Medium |
| Adposition `-Group`, `-Subgroup`, `-Kind of`, `-Made of`, `-Composed of`, `-Iteration`, `-Begin Scene` | `group of sheep`, `some of the apples`, `kinds of animals`, `house of bricks`, `lake of fire`, `three times`, `One day` | | | Medium |

## Things to do when a row is wrong

Add a line to the table with the verse where it failed and the corrected rule. Do not edit the evidence
numbers by hand; re-run the measurement against the corpus.

## Linguist feedback on the 10-verse pilot (2026-12)

| Verse | Rule |
|---|---|
| 2 Samuel 7:5 | Multi-sentence quote: opening `["` on the first sentence only; one closing `"` at the end of the last sentence. No closing quotes on the middle sentences. |
| Matthew 5:28 | Write `sex X`, not `have-sex with X`. |
| 2 John 1:4 | `_implicit` goes on the omitted participant (e.g. `us(people)`), not on the nearby noun (`Father`). Avoid commas inside a subordinate clause (may trip the analyzer). Level-2/3 words such as "reject" need pairing or explication in Phase 2. |
| Acts 26:7 | Proximity "Contextually Near with Focus" gives `this hope`, not `that hope`. Do not add participants (e.g. Agrippa) that are not in the Phase 2 tree. |
| Psalms 57:7 | No agent in an in-order-to clause. Keep addressee in the sentence the tree places it. |
| Daniel 6:17 | In an older verse, "pit" and its relative clause should be implicit; pair "pit" with "hole". |
| Proverbs 12:3 | A be-U facet ("like roots") is written with `like`. |
| Nahum 2:3 | Older verse: "chariot" and "spear" need pairing or explication; later Phase 2 edits can cause differences. |
| Philemon 1:7 | Literal-expansion alternates are no longer needed. |
| Esther 9:26 | Can be both Missing Implicit Info and a real discrepancy; the human Phase 1 needs fixing. |
| Proverbs 4:24 | Verb Polarity=Negative in a command: `never use` checks clean; `do not use` triggers checker:50. |

Sampling note: 2 John 1:4 has no recorded work although it is in the Ready to Translate sample, so that status is not reliable for sampling.
