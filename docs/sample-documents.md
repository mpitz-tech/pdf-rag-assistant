# Sample documents

The demo and evaluation use 14 PDFs chosen to cover nine different document types and layouts. They are **not committed**: several are copyrighted, and keeping them out keeps the repository small.

To reproduce the evaluation, put all 14 in `data/docs/` with these file names, then run `python scripts/ingest_folder.py data/docs`. The seven marked "script" are fetched by `python scripts/get_sample_docs.py`.

| File name | Type | What it stresses | Source |
|---|---|---|---|
| Global Outlook 2024.pdf (BlackRock) | Bank outlook | Designed layout, callouts, charts | Provided with the assignment |
| Investment Outlook 2024.pdf (J.P. Morgan) | Bank outlook | Same | Provided with the assignment |
| Q1 Analysis.pdf (HSBC) | Bank outlook | Long (44 pages), tables, analyst contact details on page 2 | Provided with the assignment |
| Word Outlook.pdf (Goldman Sachs) | Bank outlook | Themed sections | Provided with the assignment |
| BlackRock Global Outlook 2027.pdf | Bank outlook | Hidden template text and a legal footer on every page | blackrock.com, 2027 Global Outlook |
| JPM Investment Outlook 2027.pdf | Bank outlook | Designed layout | am.jpmorgan.com, 2027 Investment Outlook |
| Salesforce 10-Q Q3 FY27.pdf | SEC filing | Long (116 pages), dense financial tables | investor.salesforce.com, quarterly filings |
| Salesforce Q3 FY27 Investor Deck.pdf | Slide deck | Short slides; 14 of 27 pages are images with no text layer (OCR) | Script. https://s205.q4cdn.com/626266368/files/content_files/Q3-FY27-Quarterly-Investor-Deck.pdf |
| Lewis et al 2020 - Retrieval-Augmented Generation.pdf | Research paper | Two-column layout, equations, references | Script. https://arxiv.org/abs/2005.11401 |
| NIST AI Risk Management Framework 1.0.pdf | Government framework | Numbered sections, definitions, plain prose | Script. https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-1.pdf (public domain) |
| OPM 2025 Guide to Telework and Remote Work.pdf | HR policy guide | Policy language, definitions, sample agreements | Script. opm.gov (public domain) |
| IRS Publication 15 Employer's Tax Guide.pdf | Instructions guide | Dense procedures, rates, deadlines; 49,000 words | Script. https://www.irs.gov/pub/irs-pdf/p15.pdf (public domain). The IRS replaces this file each year; the evaluation uses the 2026 edition |
| OSHA Construction Industry Digest.pdf | Safety manual | Short rule-per-topic sections with regulation numbers | Script. https://www.osha.gov/Publications/osha2202.pdf (public domain) |
| Raspberry Pi Product Guide.pdf | Product documentation | Spec tables and model comparisons, very little prose | Script. raspberrypi.com product guides |

The download script checks each file against the version the evaluation was built on and says so if a publisher has since updated it. Page numbers in the expected answers may then differ.
