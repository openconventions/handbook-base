+++
id = "DATA-2"
pack = "data"
level = "SHOULD"
applies_to = { kind = ["data"], visibility = ["all"] }
revision = 1
status = "active"
extensible = true
title = "Raw data stays unchanged; every step is reproducible"
short = "Raw data stays as received, identifiable raw data outside the repository, and every step to published data is a script."
+++

## Rule

Keep raw data exactly as it was received or recorded, read-only and with a checksum per file.
Never edit it; a correction is a processing step.

Keep raw data that identifies people outside the repository, in storage with controlled access,
and record the legal basis or the consent it rests on. The repository holds pseudonymised data,
or refers to the raw files by their checksum. Pseudonymise as early as the purpose allows.

Make every step from raw to published data reproducible: a script under version control, run with
pinned tools and versions (see CODE-2), that turns its inputs into its outputs without manual
edits in between. Write down which script and which version produced each published file, so that
running the steps again on the raw data gives the same result.

## Why

Only unchanged raw data lets anyone check a result or redo an analysis with a better method. A
correction made by hand in a derived file is lost the next time the data is processed, and nobody
can tell it happened. A recorded chain from raw data to every figure is what makes a result
trustworthy and reusable. Identifiable data in a repository spreads with every clone.

## Example

In the reference setup, the answers of a survey sit in a data store that only the project team
can open, and `data/raw/SHA256SUMS` lists their checksums. `scripts/pseudonymise.py` replaces names
with codes and writes `data/pseudonymised/`, and `scripts/aggregate.py` writes `data/published/`.
One command runs both with the pinned environment, the release names the commit that produced it,
and the data management plan names the consent form the answers rest on.
