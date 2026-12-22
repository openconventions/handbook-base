+++
id = "PUB-3"
pack = "publishing"
level = "SHOULD"
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 3
status = "active"
title = "Legal notices and the rights of material are in order"
short = "Legal notices are present and current where the law requires them; third-party material carries its licence and credit."
+++

## Rule

Where the law requires them, every channel that the organisation publishes on has its legal
notices, present and current: an imprint that names who is responsible, a privacy notice that
says which data is processed, why, and how people use their rights, and any other notice the law
asks for there. Review them whenever something changes, such as a new service, a new tool that
processes data or a new contact, and on a regular date the organisation sets.

Publish material of third parties, such as images, fonts, music, texts, maps or code, only under a
licence or a permission that allows this use, with the attribution that it asks for. Record the
source and the licence of each item next to it, so anyone can check them later. Material whose
origin or rights are unclear waits until they are settled; an agent puts the question to the
operator.

For a channel that the organisation builds or runs on behalf of a client, the client is
responsible for its legal notices and supplies its material with the rights to it; the
organisation prepares the notices from the client's information, records which material came from
the client and under which terms, and points out what is missing before it goes live.

## Why

Missing or outdated notices can cost fines and formal warnings, and material without the right to
use it leads to claims and to taking it down in a hurry. A record of source and licence answers
the question before anyone asks it.

## Example

The `website` repository keeps the imprint and the privacy notice as pages, and the review of the
new booking form updates the privacy notice before the form goes live. A photo from a stock site
carries "Photo: A. Example, CC BY 4.0" below it. In the reference setup, `REUSE.toml` records the
licence and copyright of every image and font.
