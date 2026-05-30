#!/usr/bin/env python3
"""Extract plain text from a .docx (Office Open XML) file without dependencies.

A .docx is a zip; the body lives in word/document.xml. We convert paragraph and
tab tags to whitespace, strip the remaining tags, and unescape XML entities.

Usage: python3 scripts/extract_docx.py <file.docx> [> out.txt]
"""
import html
import re
import sys
import zipfile


def extract(path: str) -> str:
    with zipfile.ZipFile(path) as z:
        xml = z.read("word/document.xml").decode("utf-8")
    xml = re.sub(r"</w:p>", "\n", xml)
    xml = re.sub(r"<w:tab[^>]*/>", "\t", xml)
    text = re.sub(r"<[^>]+>", "", xml)
    return html.unescape(text)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("usage: extract_docx.py <file.docx>")
    sys.stdout.write(extract(sys.argv[1]))
