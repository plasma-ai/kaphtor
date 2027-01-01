# ANE tests

Tests for the ancient Near East tools in `tools/ane/` and the name layers in `data/`. All run offline: the
parsers read inline HTML and XML fixtures, the request tests use stub clients, and the path tests, the notation census
and the name-layer checks read the shipped data or a fixture, so no test reaches a live site.

| Test | Covers |
|---|---|
| `test_data_paths.py` | `tools/paths.py`, `query_place_authorities`, `query_proper_names`: the clients, run as a user would, reach the shipped Pleiades, Trismegistos and PNM v6 data, and name a dataset that is not in the checkout (the held iDAI records among them); every portal client caches under the user cache, never the repo; iDAI refuses a delay under one second |
| `test_name_layers.py` | the Prosopographia Memphitica, TLA v18 names, Gauthier's DNG and Kassite name concordance files: each matches its `MANIFEST.json` outputs (rows and sha256), carries no private catalogue id or local path, and is listed by its folder's `_index.md` |
| `test_query_name_layers.py` | `query_proper_names` on those four layers: each source's own fields, the TLA yod and Manuel de Codage readings, the layers each has, and the volume and page each row prints |
| `test_palmyra_hatra_sets.py` | the Palmyra public inscriptions with their sigla concordance, Marcato's Hatra names and the Palmyrene divine-name table: each matches its manifest, carries no private id, is listed by its index; `aneq palmyra`, `query_proper_names` and `query_palmyra` read them; no Palmyra source the repository does not ship is offered |
| `test_diana_sets.py` | DIANA I and II (Al-Jallad 2026 and 2026b, Safaitic and Taymanitic): each set matches its manifest and licence, carries no private id and is listed by its index; `aneq diana` finds a root, a homograph as printed, a typed sibilant, a gloss word, a cognate language and a section (Volume I's group and divine names, Volume II's toponyms), and refuses a section the volume lacks; `query_proper_names --source taymanitic` returns names and places, never a word of the dictionary |
| `test_place_authorities.py` | `query_place_authorities` on a fixture: a substring hit does not keep out a folded whole name, a whole-label match keeps the fold out, and there is no crosswalk view |
| `test_external_portal_queries.py` | `query_deaps`, `query_elephantine`, `query_rsti`: parsers keep record identity and rights fields, never follow pagination, refuse unfiltered calls and delays under one second |
| `test_ane_keys.py` | `ane_keys`, `aneq`: query parsing, each view's spellings (Manuel de Codage, ASCII digraphs, Hebrew romanisation, hyphened keys letter by letter), the folded key and fold pattern; a census of the keys each view stores (declared alphabet, aleph and ayin signs, aneq's SQL folds agreeing with `loose_key` and `marks_kept`), skipped view by view when that view's files are not in the checkout |
| `test_withheld_sources.py` | `ane_keys`, `query_proper_names`: no view or source for data this repository does not ship (the Sabaic dictionaries, Harding, the Kitāb al-Aṣnām, the Zohar, Pagan's Ebla names, the Egyptian foreign-name index, Sanmartín's Glossary of Old Syrian, Pentiuc's Emar vocabulary, Streck's Amorite loanwords, Heimpel's Mari letters), and the views that stay spell queries as before |
| `test_query_diconab.py` | `query_diconab`: parsers, conservative defaults, the refusals, the throttle on every live call, and auditable page requests |
| `test_query_hathitrust.py` | `query_hathitrust`: the Extracted Features path for plain, ark and dotted volume ids, page search across header, body and footer with the printed-page offset, catalog items, a local file read with no request, and the refusals |
| `test_hurro_urartian_glossary.py` | `data/share-alike/oracc-hurro-urartian/` (1,029 ORACC `xhu`/`xur` rows) and `query_hurro_urartian_glossary.py`: `MANIFEST.json` SHA-256/byte/count pins, T5 copyright & path firewall, NFKD folding, gloss search, and default `dcclt/signlists` deduplication |
| `test_anatolian_hieroglyphs.py` | the 583-sign Anatolian Hieroglyphs signary, its font and `anatolian_hieroglyph_lookup.py` |
| `test_anatolian_phase2.py` | the open Anatolian and Luwian sets, `query_anatolian_open.py` and `anatolian_typology_control.py`: manifest hashes, licences, queries and the firewall |
| `test_egyptian_open.py` | the 14 open Egyptian and Coptic sets and `query_egyptian_open.py`: manifest hashes, the Coptic links, no withheld source, and `query_tla_lexfcs.py`'s parser |
| `test_hieroglyph_open_companions.py` | the CMS seal pointers, LuwianSiteAtlas and PALaC sets: manifest hashes, counts and queries |
| `test_hittite_open.py` | the open Hittite lexicon and the Hittite Divine Names: manifest hashes, queries, and no text from a copyrighted dictionary |
| `test_oracc_levant.py` | the ORACC editions of Ugarit and Amarna: manifest hashes, a tablet by its find number, its translation and its names |
| `test_small_open_sets.py` | the Ugarit Texts Database, ELiSiR, IG XV 1 and I.Sicily sets: each matches its manifest and is read by `aneq.py` |

Run with `PYTHONDONTWRITEBYTECODE=1 uv run --with pytest python -m pytest tests/ane`.
