# tools/ane

Query clients for the ancient Near East corpora: local indexes, and single-page lookups against public databases.
The remote clients fetch one bounded page per call, cache it, and send a project user agent with no contact details.

| Script | Purpose | Source |
|---|---|---|
| `ane_keys.py` | Query notation: parses a typed root or form and spells it in each view's stored notation; folds Greek forms to the keys of the Pre-Greek lexicon's index, and builds that index | — |
| `anatolian_hieroglyph_lookup.py` | Read-only lookup over the 583-sign Unicode 18.0.0 Anatolian (Luwian) Hieroglyphs signary (`data/ane/anatolian-hieroglyphs/signary.json`) by sign ID (`A001`), Laroche number (`*19`), Unicode (`U+145B1`), glyph, `--syllable`, `--logogram`, `--category`, or `--search` | local |
| `query_anatolian_open.py` | Read-only lookup over the open Anatolian/Hittite/Aegean datasets: HMSI stone monuments (`data/ane/hittite-monuments/`), IE-CoR v1.1 & Molina–Uvarova 2026 (`data/ane/anatolian-lexica/`), TLHdig 0.4 lemmas & Sturtevant 1936 (`data/ane/hittite-open-lexicon/`), ERC PALaC contact data (`data/ane/palac-anatolian-contact/`), LuwianSiteAtlas (`data/ane/luwian-site-atlas/`), DAI/CMS CHIC seals metadata (`data/ane/cms-chic-seals/`), BONUS_SCRIBA seal names (`data/share-alike/bonus-scriba/`), and Cammarosano HDN 0.2 (`data/share-alike/hittite-divine-names/`) | local |
| `query_egyptian_open.py` | Read-only lookup over all 14 open Egyptian & Coptic datasets: Unicode 18.0.0 Unikemet (`data/ane/egyptian-hieroglyphs/`), JSesh sign descriptions (`data/ane/jsesh-sign-descriptions/`), Tsukuba Hieratische Paläographie DB (`data/ane/hieratic-palaeography/`), Egyptology databases catalog (`data/ane/egyptology-databases/`), DRAT ritual/alchemical catalog (`data/ane/drat-ritual-alchemical/`), Kilani 2019 group-writing vocalizations (`data/ane/kilani-group-writing/`), ORAEC Coptic etymologies (`data/ane/oraec-coptic-etymologies/`), Comprehensive Coptic Lexicon v1.2 (`data/share-alike/coptic-lexicon/`), Wiktionary Ancient Egyptian (`data/share-alike/wiktionary-egyptian/`), TLA Late Egyptian v19 (`data/share-alike/tla-late-egyptian-v19/`), TLA Demotic v18 (`data/share-alike/tla-demotic-v18/`), UD_Egyptian-PC (`data/share-alike/ud-egyptian-pc/`), SAE Leipzig medical/botanical glossary (`data/share-alike/sae-egyptian-glossary/`), and ORACC Amarna cuneiform-vocalized Egyptian (`data/share-alike/amarna-cuneiform-egyptian/`) | local |
| `query_tla_lexfcs.py` | Bounded single-query lookup against the live TLA v20 Text+ LexFCS SRU 2.0 endpoint (`https://textplus.thesaurus-linguae-aegyptiae.de/sru/`, PID `21.11101/0000-0007-FE3A-B`), cached under `$XDG_CACHE_HOME/kaphtor/tla-lexfcs/` | remote |
| `anatolian_typology_control.py` | T3-isolated comparative typological & acrophony control computing 3-vowel (`/a, i, u/`) inventory, CV homophony, dual-role (`logogram + phonetic`) baseline, glyptic title density, and HMSI monument chronology from the open Anatolian datasets | local |
| `aneq.py` | DuckDB queries over the local corpora: Egyptian documents, the Akkadian glossary, the ORACC editions of Ugarit and Amarna (`cuneiform`, by find number, with `--translation` and `--text`), Al-Jallad's DIANA, Safaitic and Taymanitic (`diana`, `--volume 2`) and the other views as their data is added; `stats` lists what is present | local |
| `etymon.py` | A root dossier: the root's reconstruction, Linear A words and names, and its reflexes in each local corpus; `--out DIR` or `--stdout` | local |
| `find_numbers.py` | Turns a typed find number into a search pattern in which zero padding and spacing do not matter (`RS 16.156` = `RS 16.0156`); used by `aneq.py` | — |
| `name_elements.py` | Splits a name into the elements of a name-element table given with `--table` | local |
| `query_deaps.py` | One DEAPS search page or textual-object record | remote |
| `query_diconab.py` | One public DiCoNab query page or inscription record | remote |
| `query_elephantine.py` | One public Elephantine query, object or text page | remote |
| `query_hathitrust.py` | The pages of a HathiTrust volume (search-only ones included) that hold a token, from its HTRC Extracted Features file (CC BY 4.0, doi:10.13012/R2TE-C227); `docs/corpora/hathitrust-search-only-volumes.md` | remote |
| `query_hurro_urartian_glossary.py` | Read-only lookup over the shipped ORACC Hurrian (`xhu`, 154 unique lemmas + 121 `dcclt/signlists` mirrors) and Urartian (`xur`, 754 `ecut` lemmas) glossary (`data/share-alike/oracc-hurro-urartian/`) with NFKD folding and `--lang`, `--project`, `--gloss`, `--all-projects`, `--stats` | local |
| `query_idai_gazetteer.py` | Bounded, cached lookup in the public iDAI.gazetteer API | remote |
| `query_place_authorities.py` | Pleiades and Trismegistos place records (iDAI records are not shipped) | local |
| `query_portal_common.py` | Shared safeguards for the remote clients | — |
| `query_palmyra.py` | Palmyra lookups: `sigla`, an inscription's PAT, IGLS, CIS and RES numbers as Public Inscriptions from Palmyra gives them; `element`, the dataset's personal names that hold one of thirteen divine names | local |
| `query_proper_names.py` | ORACC (`oracc-levant`: the shipped Ugarit and Amarna names), PNM, Prosopographia Memphitica, TLA v18, Gauthier DNG, Kassite concordance, Palmyra public-inscription (`palmyra-public`), Hatra (`hatra-marcato`, Marcato 2018) and Taymanitic (`taymanitic`, DIANA II, Al-Jallad 2026b) proper-name layers | local |
| `query_rsti.py` | One public RSTI/OCHRE UUID response | remote |

Each remote client caches its responses under the user cache, `$XDG_CACHE_HOME/kaphtor/<portal>/` (else
`~/.cache/kaphtor/`), never inside the repository. Data paths come from `tools/paths.py`; a client whose dataset is
not in the checkout names the path it looked for.
A cache is the source's data, not ours to redistribute.

## DiCoNab: rights and citation

DiCoNab (<https://diconab.huma-num.fr/info/terms>) may be used freely for academic research and reproduced in part,
with proper citation and the stable URL of each inscription cited. Reproduction and distribution rights in its
texts and media are reserved, and fuller access is granted to scholars on request. So:

- use `query_diconab.py` for specific questions and cited records;
- cite each inscription with the citation given on its record page;
- do not loop over result pages, enumerate record ids, or treat the cache as a corpus;
- ask the project for access or an export before any comprehensive reuse.

The client makes one query or record request per call (a search needs one form request first), never follows
pagination, never requests images or media, and waits at least one second between requests.

## Notes

`aneq.py`, `query_place_authorities.py` and `query_proper_names.py` import `ane_keys` for its notation. `etymon.py`
reads the Linear A lexicon and onomasticon through `tools/linear_a/lq.py`. A command whose corpus is not in the
checkout names the path it looked for and exits 2.

No corpus `aneq.py` reads is shipped beyond those under `data/`; the others are a user's own downloads, under their
sources' terms. The SEAL (CC BY-NC-ND) and DAPCA views read non-commercial data: query it for research, and do not
redistribute it or what is derived from it.
