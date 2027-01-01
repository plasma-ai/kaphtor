---
name: data/share-alike/linear-b/linear_b_sign_values
title: Linear B sign values
desc: The values proposed for the fifteen Linear B signs without a settled transliteration, each with its tier, grounds, rivals and the names read with it.
tags: [data, linear-b, signs]
license: CC BY 4.0
created: 2026-12-31T17:00:00Z
updated: 2027-01-01T17:30:00Z
---

`linear_b_sign_values.json` holds `schema_version` (1), `description`, `authors`, `resolution_summary` and `signs`:
fifteen Linear B signs, `*18` to `*86`, whose value is not settled. It takes the shape of the Linear A table,
[[data/linear-a/sign_values|sign_values.json]]. The settled signs, with their glyphs, are in
[[data/linear-a/sign-maps|linear-b-sign-map.json]].

| Sign | Value | Sound | Tier | Usable |
| --- | --- | --- | --- | --- |
| `*18` | bo (po₂) | /bo, ᵐbo/ | CANDIDATE | yes |
| `*19` | ru₂ | /rru, llu/ | CANDIDATE | no |
| `*22` | bi (pi₂) | /bi, ᵐbi/ | PROBABLE | yes |
| `*34` | ai₂ | /ˈai/ | PROBABLE | yes |
| `*47` | da | /da/ | SPECULATIVE | local |
| `*49` | mi₂ | /mi/ or /mʷi/ | SPECULATIVE | yes |
| `*56` | ba (pa₂) | /ba, ᵐba/ | PROBABLE | yes |
| `*63` | zi | /dzi/, inside a word /hi/ | PROBABLE | no |
| `*64` | twi | /twi/, later /swi/ | PROBABLE | yes |
| `*65` | ju | /ju/ | PROBABLE | yes |
| `*66` | ta₂ | /sta/ | PROBABLE | yes |
| `*79` | ṯu (zu) | /θu/, heard as /tsu/ | PROBABLE | yes |
| `*82` | swa | /swa/ | SPECULATIVE | yes |
| `*83` | be (pe₂) | /be/ | SPECULATIVE | yes |
| `*86` | none | | | no |

`resolution_summary` counts the signs (`total`, `with_value`) and lists them by tier (`by_tier`), by use (`usable`) and
under `no_value` where no value has enough support. Every value is proposed.

Each sign record:

| Field | Content |
| --- | --- |
| `sign_number`, `unicode`, `unicode_glyph` | the sign's number in Linear B, its code point and its glyph |
| `primary` | the value read: `consonant`, `vowel`, `value` (the transliteration), `sound` and `tier`; null where there is none |
| `proposed_by` | the scholar who proposed the value |
| `usable` | `yes`: names are read with it. `local`: it holds for one group of tablets only. `no`: not to be used in a reading |
| `alternates` | the other values on record, each with its proposer |
| `confirmed_by` | the grounds for the value |
| `judson_2020` | Judson's position on the sign (*The Undeciphered Signs of Linear B*, 2020), with pages |
| `note` | further evidence, where given |
| `words` | the names in `linear_b_onomasticon.json` whose reading needs the value, with their language and tier there |

**Against the Linear A table.** `primary` has a `tier` where Linear A has a numeric `confidence`, and the tier is that
of the value, not of the names read with it. The Linear A value of the same sign may differ: AB 34 is *qi* in Linear A
and *ai₂* here. No value here is a ground for a Linear A reading. Where the scripts are compared, as `*79` with Linear
A MA-ZU, the pair is not independent support for either value.

**Tier and use.** The tiers are di Mino's. `usable` is a separate judgement: `*63` is PROBABLE, but no name is read with
it, while `*49`, `*82` and `*83` are SPECULATIVE, and names are read with each.

`tests/linear_a/test_linear_b_sign_values.py` checks the summary and the table above against the records, and each word
against the onomasticon.
