# Phase 2 notation (semantic_encoding)

Observed from the 2026-07-27 snapshot: all 18,830 Phase 2 values parse except James 2:23 (one stray
close bracket). All 8,324 Ready to Translate verses parse cleanly.

## Token layout

A value is a run of tokens, each written `~\wd ~\tg <tag> ~\lu <lemma>`. A tag is empty for a closing
bracket. After the last token comes `~|` and a pipe-separated referent list (`|ASaul|APhilistine|Cson|...`).

## Brackets

| Open | Close | Meaning |
|---|---|---|
| `{` | `}` | Independent clause |
| `[` | `]` | Embedded clause (quote, relative, adverbial, complement) |
| `(` | `)` | Noun, verb, adjective or adverb phrase |

## Tags

The first letter says what the token is. Lower case is a phrase or clause node, upper case a word.

| Letter | Meaning | Feature category in the Features table |
|---|---|---|
| `c` | clause | Clause |
| `n` | noun phrase | Noun Phrase |
| `v` | verb phrase | Verb Phrase |
| `j` | adjective phrase | Adjective Phrase |
| `d` | adverb phrase | Adverb Phrase |
| `N` `V` `A` `P` `C` `a` `r` `p` | noun, verb, adjective, adposition, conjunction, adverb, particle, phrasal | the same names |
| `R` | marker; lemma `Paragraph` means a paragraph break | none |
| `.-` | punctuation | none |

After `X-`, a word tag starts with a sense code and then the position-coded features:

- **Sense:** digit plus letter, such as `1A`, `1E`. It selects the ontology sense of the lemma.
- **Noun referent:** nouns carry one more character after the sense, the referent number (`1A1` = sense
  `1A`, referent 1). Numbers above 9 are letters, base 36 (`A` = 10, `B` = 11, `C` = 12). The same number
  means the same participant everywhere in the verse. Numbers index the referent list after `|`.
- **Features:** one character per position, in the order of the Features table for that category. `.` is
  unspecified. Position 1 of a noun is Number, of a verb is Time, of a clause is Type, and so on.

## Adposition lemmas that start with a hyphen

A lemma such as `-Generic Genitive`, `-Name`, `-Kinship`, `-Part Whole`, `-Quantity`, `-Owner`,
`-Body Part`, `-Title`, `-Group`, `-Made of`, `-Composed of`, `-Subgroup`, `-Kind of`, `-Iteration`,
`-Nationality`, `-Region of Authority`, `-Realm of Authority` and `-Begin Scene` names the relation
between the noun phrase and its head. These are the "specialised relations" in handbook 04 §8.
Particles `-QuoteBegin` and `-QuoteEnd` open and close a direct quote.
