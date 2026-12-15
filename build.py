"""Build the BSB Text-Fabric verse feature using only the N1904 verse-node map."""

from __future__ import annotations

import argparse
import csv
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parent
SOURCE_URL = "https://bereanbible.com/bsb.txt"
CONVERTER_SOURCE = "https://github.com/tonyjurg/N1904-Berean-Bible-Feature"
CONVERTER_VERSION = "1.0"
CONVERTERS = "Tony Jurg"
CORE_DATA = "N1904-TF"
CORE_DATA_URL = "https://github.com/CenterBLC/N1904"
CORE_DATA_VERSION = "1.0.0"
REFERENCE = re.compile(r"^(.+?) (\d+):(\d+)$")


def reference(value: str) -> tuple[str, int, int]:
    match = REFERENCE.fullmatch(value)
    if not match:
        raise ValueError(f"Invalid verse reference: {value!r}")
    book, chapter, verse = match.groups()
    return book, int(chapter), int(verse)


def source_text(path: Path, refresh: bool) -> str:
    if refresh or not path.is_file():
        request = Request(SOURCE_URL, headers={"User-Agent": "N1904-Berean-Bible-Feature/1.0"})
        with urlopen(request, timeout=60) as response:
            data = response.read()
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    return path.read_text(encoding="utf-8-sig")


def parse_source(raw: str) -> dict[tuple[str, int, int], str]:
    verses = {}
    for line in raw.splitlines():
        label, separator, text = line.partition("\t")
        if not separator or not REFERENCE.fullmatch(label):
            continue
        key = reference(label)
        if key in verses:
            raise ValueError(f"Duplicate BSB reference: {label}")
        value = " ".join(text.split())
        if value:
            verses[key] = value
    if len(verses) < 30_000:
        raise ValueError(f"Only {len(verses)} BSB verses found; check the source file")
    return verses


def source_book(n1904_book: str) -> str:
    for prefix, number in (("III_", "3 "), ("II_", "2 "), ("I_", "1 ")):
        if n1904_book.startswith(prefix):
            return number + n1904_book[len(prefix):].replace("_", " ")
    return n1904_book.replace("_", " ")


def load_nodes(path: Path) -> list[tuple[int, tuple[str, int, int]]]:
    nodes = []
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, delimiter="\t")
        if reader.fieldnames != ["node", "book", "chapter", "verse"]:
            raise ValueError("Node map must have node, book, chapter, verse columns")
        for row in reader:
            nodes.append((int(row["node"]), (source_book(row["book"]), int(row["chapter"]), int(row["verse"]))))
    if len(nodes) != 7_944 or len({node for node, _ in nodes}) != len(nodes):
        raise ValueError("Expected 7,944 distinct N1904 verse nodes")
    return nodes


def align_exceptions(verses: dict[tuple[str, int, int], str], path: Path) -> None:
    exceptions = json.loads(path.read_text(encoding="utf-8"))
    for item in exceptions["splits"]:
        source = reference(item["source_reference"])
        target = reference(item["target_reference"])
        if target in verses:
            raise ValueError(f"BSB already has {item['target_reference']}; update the exception map")
        full = verses[source]
        target_text = item["target_text"]
        if not full.endswith(" " + target_text):
            raise ValueError(f"BSB wording changed at {item['source_reference']}; review the split")
        verses[source] = full[: -(len(target_text) + 1)]
        verses[target] = target_text
    for item in exceptions["footnotes"]:
        key = reference(item["reference"])
        if key in verses:
            raise ValueError(f"BSB already has {item['reference']}; update the footnote map")
        verses[key] = item["text"]


def render_feature(nodes: list[tuple[int, tuple[str, int, int]]], verses: dict[tuple[str, int, int], str], conversion_time: str) -> str:
    missing = [key for _, key in nodes if key not in verses]
    if missing:
        raise ValueError(f"Unmapped N1904 verses: {missing}")
    header = (
        "@node\n"
        "@author=Berean Bible Translation Committee\n"
        "@description=Berean Standard Bible verse text mapped to N1904 verse nodes; four documented textual and versification exceptions\n"
        "@license=Public Domain\n"
        "@licenseUrl=https://berean.bible/terms.htm\n"
        "@source=https://bereanbible.com/bsb.txt and publisher footnotes listed in data/verse-exceptions.json\n"
        f"@convertersource={CONVERTER_SOURCE}\n"
        f"@converterVersion={CONVERTER_VERSION}\n"
        f"@converters={CONVERTERS}\n"
        f"@coreData={CORE_DATA}\n"
        f"@coreDataUrl={CORE_DATA_URL}\n"
        f"@coreDataVersion={CORE_DATA_VERSION}\n"
        f"@conversionDateAndTime={conversion_time}\n"
        "@valueType=str\n"
        "@version=1.0.0\n\n"
    )
    return header + "".join(f"{node}\t{verses[key]}\n" for node, key in nodes)


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the BSB Text-Fabric verse feature")
    parser.add_argument("--refresh", action="store_true", help="Download the current official BSB text")
    parser.add_argument("--source", type=Path, default=ROOT / ".cache/bsb.txt")
    parser.add_argument("--nodes", type=Path, default=ROOT / "data/n1904-verses.tsv")
    parser.add_argument("--exceptions", type=Path, default=ROOT / "data/verse-exceptions.json")
    parser.add_argument("--output", type=Path, default=ROOT / "tf/1.0.0/bsbtext.tf")
    parser.add_argument("--conversion-time", help="UTC ISO 8601 date and time for a reproducible @conversionDateAndTime value")
    args = parser.parse_args()
    nodes = load_nodes(args.nodes)
    verses = parse_source(source_text(args.source, args.refresh))
    align_exceptions(verses, args.exceptions)
    conversion_time = args.conversion_time or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    output = render_feature(nodes, verses, conversion_time)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(output, encoding="utf-8", newline="\n")
    print(f"Wrote {len(nodes)} N1904 verses to {args.output}")


if __name__ == "__main__":
    main()
