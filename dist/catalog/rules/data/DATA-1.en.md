+++
id = "DATA-1"
pack = "data"
level = "SHOULD"
applies_to = { kind = ["data"], visibility = ["all"] }
revision = 1
status = "active"
extensible = true
title = "Datasets carry metadata, licence and a citation"
short = "A dataset carries metadata, a description of its variables, a licence and a citation file."
+++

## Rule

Make every dataset [FAIR](https://www.go-fair.org/fair-principles/), findable, accessible,
interoperable and reusable, by giving it:

- metadata in a common schema: title, creators, description, date, version, keywords, how and
  where the data was collected, and the formats used;
- a description of each file and variable, with its type, unit and allowed values;
- a licence for the data, with its full text;
- a citation file that says how to cite the dataset, and for a published version a persistent
  identifier, such as a DOI.

Store data in open, documented formats, such as CSV or Parquet rather than a spreadsheet file,
where the data allows it.

## Why

Data that nobody can find, understand or legally reuse is lost to everyone but the people who
made it, often within a few years. A column without a unit or a file without a licence makes a
careful reader stop; a citation file makes credit easy and correct.

## Example

In the reference setup, a dataset has a `README.md` with the description, a `codebook.csv` with
one line per variable, a [`CITATION.cff`](https://citation-file-format.github.io/) with the
creators and the DOI of the release, and `LICENSES/CC-BY-4.0.txt` with the data's licence. The
archive that publishes it reads its metadata from the citation file.
