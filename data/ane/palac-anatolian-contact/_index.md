---
name: data/ane/palac-anatolian-contact
title: ERC PALaC Working Data (Anatolian Languages in Contact)
desc: "ERC PALaC (Pre-Classical Anatolian Languages in Contact) comparative working dataset: 10,230 structured contact-etymology and evaluation rows across 40 topical sections (Anatolian, Greek, Semitic, Hurrian, Hattic, Etruscan, Egyptian; Zenodo 10.5281/zenodo.2602874); CC BY 4.0."
tags: [data, ane, anatolian, luwian, hittite, contact, etymology]
license: CC BY 4.0
created: 2026-12-01T00:34:57Z
updated: 2026-12-01T00:34:57Z
---

# ERC PALaC Working Data (Anatolian Languages in Contact)

[[data/ane/_index|..]]

[[data/ane/palac-anatolian-contact/MANIFEST.json|MANIFEST.json]]: Licence (`CC BY 4.0`), DOI (`10.5281/zenodo.2602874`), anti-circularity policy (`merge_into_linear_a: false`), summary counts, and SHA-256 pin.

[[data/ane/palac-anatolian-contact/palac_contact_records.jsonl|palac_contact_records.jsonl]]: All 10,230 parsed working-data rows across 40 comparative tables from the ERC PALaC project, preserving each section's column schema, original fields, and full-text search field.

***

```bash
uv run --no-sync python tools/ane/query_anatolian_open.py palac labrys
```

Source: ERC PALaC Project (*Pre-Classical Anatolian Languages in Contact*), Zenodo (`10.5281/zenodo.2602874`), CC BY 4.0. Comparative contact reference only; never enters Linear A data or language-identification kernels.
