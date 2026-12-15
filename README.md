# N1904 Berean Bible feature

This repository builds `bsbtext.tf`, a Text-Fabric **node feature** with Berean Standard Bible (BSB) English text for each of the 7,944 verse nodes in [N1904-TF](https://github.com/CenterBLC/N1904) v1.0.0. The output is [tf/1.0.0/bsbtext.tf](tf/1.0.0/bsbtext.tf). It can be copied into an N1904 `tf/1.0.0` directory and loaded as `F.bsbtext.v(verse_node)`.

## Build

Python 3.10 or later; no packages to install:

```bash
python build.py
```

The first run downloads the [publisher's plain-text BSB](https://bereanbible.com/bsb.txt) to the ignored `.cache/bsb.txt`. Use `python build.py --refresh` to download it again, or `--source path/to/bsb.txt` to build from a local copy. The committed [N1904 verse-node map](data/n1904-verses.tsv) is the only N1904 input required; it has node IDs, book names, chapters, and verse numbers. The generator does not need the full Greek corpus or Text-Fabric itself. For the committed output, the downloaded source had SHA-256 `2ac3af1de52d4e68261cba91d85c320b7eadc6560e830d99e591767b8ff5ca96`.

The script checks the node count and stops if any node lacks text or if the publisher changes wording used in a split. The output has one row per N1904 verse node. N1904 has two separate nodes labelled 1 Peter 4:1; both receive the same BSB verse text.

The feature header identifies the N1904-TF v1.0.0 core dataset and records the conversion date and time in UTC as `@conversionDateAndTime`. Each build updates that timestamp. Pass `--conversion-time 2026-12-15T12:00:00Z` to reproduce a specific header exactly.

## Four reference differences

The BSB main text and N1904 do not divide every passage the same way. [data/verse-exceptions.json](data/verse-exceptions.json) records the exact wording and source for these four nodes:

| N1904 node | BSB source | Mapping |
|---|---|---|
| Mark 16:99 | [Mark 16:8 footnote](https://biblehub.com/bsb/mark/16.htm) | The N1904 shorter ending of Mark is represented by the BSB's shorter-ending footnote. |
| John 5:4 | [John 5:3 footnote](https://biblehub.com/bsb/john/5.htm) | The BSB leaves verse 4 out of its main text but gives its wording in the textual-variant footnote. |
| 3 John 1:15 | [3 John 1:14](https://biblehub.com/bsb/3_john/1.htm) | The final three sentences of BSB verse 14 become N1904 verse 15. |
| Revelation 12:18 | [Revelation 12:17](https://biblehub.com/bsb/revelation/12.htm) | The final sentence of BSB verse 17 becomes N1904 verse 18. |

For the two split verses, the text is removed from the earlier node, so it is not shown twice. The footnote rows are **BSB footnote readings**, not verses in the BSB's main text. This distinction matters when comparing translations.

## AI-assisted development

OpenAI Codex assisted in the development of this repository.

## Provenance

The [BSB terms](https://berean.bible/terms.htm) dedicate the translation and publisher downloads to the public domain. The verse-node map is derived from [N1904-TF](https://github.com/CenterBLC/N1904), whose MIT notice is included in [N1904-LICENSE.md](N1904-LICENSE.md). The generator code is MIT licensed; see [LICENSE](LICENSE).
