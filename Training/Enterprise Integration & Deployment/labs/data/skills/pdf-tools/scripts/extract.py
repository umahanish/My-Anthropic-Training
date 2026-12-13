"""Sample of a clean skill for Lab 4. It is never run; the scanner only reads it."""
import sys

from pypdf import PdfReader


def extract(path: str) -> list[str]:
    return [page.extract_text() or "" for page in PdfReader(path).pages]


if __name__ == "__main__":
    for number, text in enumerate(extract(sys.argv[1]), start=1):
        print(f"--- page {number} ---\n{text}")
