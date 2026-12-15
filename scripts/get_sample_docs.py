"""Download the publicly hosted sample PDFs into data/docs/.

Seven of the 14 evaluation documents are public downloads. The other seven (bank outlooks and the
Salesforce 10-Q) are listed in docs/sample-documents.md with where to get them; they aren't
redistributed here because they are copyrighted.

Usage:  python scripts/get_sample_docs.py [--dir data/docs]
Then:   python scripts/ingest_folder.py data/docs
"""

import argparse
import hashlib
import urllib.request
from pathlib import Path

# (file name, URL, first 12 hex characters of the SHA-256 of the file the evaluation was built on)
DOCS = [
    ("Lewis et al 2020 - Retrieval-Augmented Generation.pdf", "https://arxiv.org/pdf/2005.11401", "23e3249e9a1e"),
    ("NIST AI Risk Management Framework 1.0.pdf", "https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-1.pdf", "7576edb531d9"),
    ("Salesforce Q3 FY27 Investor Deck.pdf",
     "https://s205.q4cdn.com/626266368/files/content_files/Q3-FY27-Quarterly-Investor-Deck.pdf", "de342b7d43da"),
    ("OSHA Construction Industry Digest.pdf", "https://www.osha.gov/Publications/osha2202.pdf", "44b62d005726"),
    ("IRS Publication 15 Employer's Tax Guide.pdf", "https://www.irs.gov/pub/irs-pdf/p15.pdf", "b46c3622439d"),
    ("OPM 2025 Guide to Telework and Remote Work.pdf",
     "https://www.opm.gov/telework/documents-for-telework/2025-guide-to-telework-and-remote-work.pdf", "8ff73205cc27"),
    ("Raspberry Pi Product Guide.pdf",
     "https://pip-assets.raspberrypi.com/categories/1358-product-guides/documents/"
     "RP-009951-MM-1-Raspberry%20Pi%20SBC%20product%20guide.pdf", "47fcb7dc32d0"),
]
USER_AGENT = "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dir", default="data/docs")
    target = Path(parser.parse_args().dir)
    target.mkdir(parents=True, exist_ok=True)

    for name, url, expected in DOCS:
        path = target / name
        if path.exists():
            print(f"have     {name}")
            continue
        try:
            request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            data = urllib.request.urlopen(request, timeout=60).read()
        except Exception as exc:
            print(f"FAILED   {name}: {exc}\n         download it by hand from {url}")
            continue
        if not data.startswith(b"%PDF"):
            print(f"FAILED   {name}: the server did not return a PDF\n         download it by hand from {url}")
            continue
        path.write_bytes(data)
        same = hashlib.sha256(data).hexdigest().startswith(expected)
        print(f"{'ok      ' if same else 'CHANGED '} {name}"
              + ("" if same else "  (the publisher updated this file; evaluation page numbers may differ)"))


if __name__ == "__main__":
    main()
