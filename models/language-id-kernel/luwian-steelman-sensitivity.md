---
name: models/language-id-kernel/luwian-steelman-sensitivity
title: "Luwian Steelman Sensitivity Study (Kernels H, J, E, C)"
desc: "Exploratory post-registration sensitivity study fortifying the Luwian and Anatolian rival arms across Kernels H, J, E, and C using strictly shipped open-licensed corpora (BONUS_SCRIBA seals, Cammarosano HDN, TLHdig 0.4 lemmas, Sturtevant 1936, IE-CoR, and Molina–Uvarova) without altering any frozen baseline."
tags: [linear-a, luwian, anatolian, sensitivity-analysis, language-identification, preregistration]
created: 2026-11-30T19:35:00Z
updated: 2026-11-30T19:35:00Z
---

# Luwian Steelman Sensitivity Study (Kernels H, J, E, C)

[[models/language-id-kernel/_index|..]]

***

## 1. Motivation & Epistemic Boundary

In the frozen `2026-11-23` multi-kernel baseline, the shipped Anatolian corpus (`data/share-alike/anatolian/tlhdig_docs.jsonl`, TLHdig 0.3) is `99.7%` Hittite (`17,631` Hittite documents / `441,200` words vs. `140` Luwian documents / `1,330` words), Kernel H uses generic Hittite tablet tokens rather than personal names, Kernel E trains its Anatolian arm on Hittite alone, and Kernel J's standalone open-checkout run lacks a shipped open Anatolian dictionary.

This **exploratory post-registration sensitivity study** (`sensitivity_luwian_steelman.py`, pinned ledger [`runs/luwian-steelman-sensitivity-2026-11-30.json`](runs/luwian-steelman-sensitivity-2026-11-30.json)) strengthens the Anatolian/Luwian rival across **Kernels H, J, E, and C** using **100% open-licensed datasets already shipped in `kaphtor`**, while leaving every signed baseline file (`SIGNATURE.txt`, `anchors_d.py`, `onomastics_h.py`, `auto_anchors_j.py`, `verbs_e.py`, `liturgy_c.py`, and `data/share-alike/anatolian/tlhdig_docs.jsonl`) completely untouched.

### Open Shipped Inputs Used
- `data/share-alike/bonus-scriba/names_in_seals.json` (`1,350` seal attestations / `622` Hittite & Luwian personal-name owners → `219` distinct rendered `≥3`-sign CV forms, CC BY-SA 3.0)
- `data/share-alike/hittite-divine-names/hdn_list.jsonl` (`1,176` Anatolian divine names → `770` distinct rendered phonographic `≥3`-sign CV forms, CC BY-SA 4.0)
- `data/ane/hittite-open-lexicon/tlhdig_lemmas.jsonl` (`9,367` TLHdig 0.4 lemmas, `9,113` with German glosses, CC BY 4.0)
- `data/ane/hittite-open-lexicon/sturtevant_1936_glossary.jsonl` (`1,516` entries, Public Domain)
- `data/ane/anatolian-lexica/iecor_anatolian.json` (`79` Luwian + `137` Hittite forms, CC BY 4.0) and `anatolian_emotions.json` (`72` entries, CC BY 4.0)
- `data/share-alike/anatolian/tlhdig_docs.jsonl` (`Luw` documents isolated from Hittite)

---

## 2. Reproducible Fresh-Clone Results (`runs/luwian-steelman-sensitivity-2026-11-30.json`)

```bash
uv run --no-sync python models/language-id-kernel/sensitivity_luwian_steelman.py \
  --check models/language-id-kernel/runs/luwian-steelman-sensitivity-2026-11-30.json
```

### 2.1 Kernel H—Structurally-Gated Roster Onomastics (`n = 57` Linear A names, `B = 1,000` perms)

| Run | Budget/arm | Winner | Ranking (bits/sign, lower is better) | `M(levant_semitic)` | `Z_perm` | `p_perm` |
|---|---|---|---|---:|---:|---:|
| **Baseline (Hittite tablet proxy)** | `1,314` | `mycenaean_lb` | `mycenaean_lb` (`5.8791`), `levant_semitic` (`6.1407`), `kassite` (`6.9268`), `hurrian` (`7.1879`), `anatolian_hittite_proxy` (**`7.4262`**, last) | `-0.2617` | `+1.560` | `0.06494` |
| **Fortified high-budget (`BONUS_SCRIBA + HDN`)** | `982` | `mycenaean_lb` | `mycenaean_lb` (`5.9632`), `levant_semitic` (`6.0867`), **`luwian_seals_plus_hdn` (`6.2125`, 3rd)**, `kassite` (`6.7735`), `hurrian` (`6.9605`), `anatolian_hittite_proxy` (`7.1715`) | `-0.1235` | `+1.789` | **`0.04296`** |
| **Fortified split arms (`BONUS_SCRIBA`, `HDN`, combined)** | `219` | **`levant_semitic`** | **`levant_semitic` (`5.8795`)**, `mycenaean_lb` (`6.0641`), **`luwian_seals_plus_hdn` (`6.1464`, 3rd)**, `anatolian_divine_hdn` (`6.2467`), `kassite` (`6.4073`), `luwian_seals_bonus_scriba` (`6.4702`), `anatolian_hittite_proxy` (`6.5211`), `hurrian` (`6.5427`) | **`+0.1846`** | **`+2.211`** | **`0.01399`** |

**Interpretation:** Replacing generic Hittite tablet tokens with authentic Late Bronze Age Anatolian/Luwian seal personal names and divine names genuinely improves Anatolian from dead last to **3rd place** (ahead of Kassite and Hurrian), yet Anatolian still trails both shared Cretan Mycenaean Linear B and LBA Levantine Semitic at both `budget = 982` and `budget = 219`.

### 2.2 Kernel J—Zero-Curation Open Dictionary Audit (`B = 2,000` grid perms, `5,040–10,000` concept perms)

Because `auto_anchors_j.py`'s `CONCEPT_PATTERNS` already include German gloss regexes, the four open Anatolian datasets ship **`67` distinct CV concept hits covering all `10/10` concepts** (`TOTAL=12`, `DEFICIT=7`, `BOWL=10`, `JAR=19`, `WHEAT=2`, `TRIPOD=1`, `SWORD=1`, `WOOL=8`, `OIL=6`, `WINE=1`).

| Battery | Winner (`ΔLL`) | Semitic (`LL`, `p_perm`, `p_concept`) | Greek (`LL`, `p_perm`, `p_concept`) | Sumerian (`LL`, `p_perm`, `p_concept`) | **Open Anatolian** (`LL`, `p_perm`, `p_concept`) |
|---|---|---|---|---|---|
| **Linear B Calibration (`LB_ANCHORS_EXT9`)** | **Greek** (`+3.68`) | `-41.70` (`0.097`, `0.288`) | **`-34.18` (`0.0005`, `0.0001`)** | `-40.36` (`0.139`, `0.110`) | **`-37.86` (`0.0005`, `0.0431`)** *(IE cousin runner-up!)* |
| **Linear A (`LA_ANCHORS_8`)** | **Semitic** (`+4.05`) | **`-29.19` (`0.0005`, `0.0252`)** | `-33.29` (`0.011`, `0.588`) | `-33.24` (`0.0035`, `0.637`) | `-35.69` (`0.128`, `0.760`) |
| **Linear A Strict-LB (`LA_DEDUP_9`)** | **Semitic** (`+3.86`) | **`-33.88` (`0.0005`, `0.0032`)** | `-37.75` (`0.011`, `0.629`) | `-38.72` (`0.007`, `0.653`) | `-39.91` (`0.073`, `0.690`) |

**Key diagnostic finding:** On Mycenaean Linear B (`LB_ANCHORS_EXT9`), the open Anatolian dictionary has sufficient Indo-European lexical power to register **Greek's Indo-European cousin relationship** as #2 (`p_perm = 0.0005`, `p_concept = 0.0431`) while rejecting Semitic (`p_concept = 0.288`). On Linear A, the exact same open Anatolian dictionary collapses completely to null (`p_concept = 0.690–0.760`), while **Semitic remains the sole dual-null pass**.

### 2.3 Kernel E—Verbal Edge Frames (`n = 46` Linear A votive `≥4`-sign words, `B = 1,000` perms)

- **Dev calibration (`6/6` pass, `budget = 266`):** Every arm self-identifies on held-out dev words, including **`luwian_shipped`** (`15.474` bits/word on Luwian dev vs. `17.527` Hittite and `25.290` Semitic).
- **Linear A target (`budget = 266`):** `luwian_shipped` places **4th** (`25.4869` bits/word), worse than `hurrian` (`24.1319`), `semitic_verbs` (`24.2628`), and `anatolian_hittite` (`24.8635`), ahead only of `latin` (`26.8309`) and `greek` (`27.3549`). *(Honest limit: shrinking the equalized budget from `1,986` down to `266` to accommodate the small shipped Luwian training pool introduces variance that lets Hurrian edge Semitic by `0.13` bits; in the higher-budget `TLHdig 0.4 + Yates` supplementary run at `budget = 449`, `semitic_verbs` remains #1 at `24.1380` while Luwian remains 4th at `25.7945`.)*

### 2.4 Kernel C—Liturgical Cohesion on `IO Za 2` (`K = 300`, `B = 1,000` perms)

| Arm (`K = 300`) | Score | `perm_mean` | `Z_perm` | `p_perm` |
|---|---:|---:|---:|---:|
| `akkadian_lit` | `0.1088` | `0.0405` | `+1.665` | `0.06294` |
| **`hebrew_lit`** | **`0.1020`** | `0.0181` | **`+3.045`** | **`0.02697`** |
| `hurrian_lit` | `0.0612` | `0.0286` | `+1.035` | `0.18681` |
| **`luwian_only_lit`** *(isolated shipped Luwian)* | `0.0204` | `0.0219` | `-0.052` | `0.43057` |
| `anatolian_lit` *(baseline Hittite + Luwian)* | `0.0136` | `0.0227` | `-0.309` | `0.48052` |
| `greek_lit` | `0.0000` | `0.0160` | `-0.659` | `1.00000` |

Isolating pure Luwian tokens from Hittite slightly lifts the raw score (`0.0204` vs. `0.0136`), but remains statistically indistinguishable from random consonant-grid permutations (`Z = -0.052`, `p = 0.431`).

---

## 3. Local Full-Corpus Supplementary Check (Non-Redistributed Resources)

An offline supplementary run incorporating non-redistributed/local resources (the 5,765-row centralized Anatolian dictionary, a 1,182-row pure Cuneiform/Hieroglyphic Luwian slice from Melchert CLL + ACLT + eDiAna, full TLHdig 0.4 `Luw` tokens [`2,116` rendered tokens], and Yates Luwian verbal clauses) yields the same conclusion:

- **Kernel J (`5,765`-row Anatolian, `188` hits across `9/10` concepts):** `LA_ANCHORS_8` reaches `LL = -32.33, p_perm = 0.0002, p_concept = 0.0718` (`LA_DEDUP_9`: `p_concept = 0.171`)—still non-significant on concept specificity, while **pure Luwian (`1,182` rows)** drops to `LL = -40.32, p_concept = 0.557`.
- **Kernel E (`TLHdig 0.4 + Yates`, `budget = 449`):** `6/6` dev calibration passes (`15.129` on Luwian dev); `semitic_verbs` wins Linear A (`24.1380`), `luwian` places 4th (`25.7945`).
- **Kernel C (`TLHdig 0.4` top-300 `Luw`):** `score = 0.0306, Z_perm = +0.337, p_perm = 0.334` (still null behind `hebrew_lit`, `p = 0.027`).
