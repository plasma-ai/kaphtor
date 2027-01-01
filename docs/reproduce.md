---
name: docs/reproduce
title: Reproduce
desc: The planned `kaphtor reproduce` command, and where to rerun the language identification suite until it is built.
tags: [docs]
authors: "di Mino"
created: 2026-10-22T18:14:10Z
updated: 2027-01-02T05:00:00Z
---

# Reproduce

`kaphtor reproduce` will rerun the programs behind the headline numbers and compare each result with the recorded one,
with `--quick` for the short form of each. It is not built yet: the command stops with exit status 2 and names this
page.

Until then, each test of the language identification suite reruns from its own module. The
[replication guide](../models/language-id-kernel/replication-guide.md) gives the commands, and the recorded results are
in `models/language-id-kernel/runs/`.
