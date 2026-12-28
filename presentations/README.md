# SF54 findings presentation

Open `sf54-findings.html` in a browser. The 12-slide deck is self-contained, works offline, supports arrow/PageUp/PageDown keys and buttons, and has a print-to-PDF layout. Source links require internet.

The presentation follows the corrected seed reconstruction at repository path `/file`, superseding the older statistical README on exact reproduction and cell selection. It covers the paper context, allegation, scope, provenance, method, complete comparison, negative controls, correction history, supporting statistics, text discrepancy, limitations and proposed source-record requests.

## Fresh verification

`reproduce_seed.py` is extracted unchanged from Neo’s Apache-2.0 correction at `/file`. Download the linked publisher workbook, install numpy and openpyxl, and run:

```sh
python reproduce_seed.py SOURCE.xlsx > result.json
```

The script enforces SHA-256, checks the time mask, and compares all retained values. `seed-verification.json` is the fresh run for this presentation: 11,285/11,285 matches at declared decimal precision; neighboring seed 49 matches; shortened alignment 178 matches. Workbook bytes are not redistributed. The broader statistical audit was reviewed but not rerun for this deck.

Independent evidence review checked scope, missing-slot alignment, precision language and inference limits. No inference of responsibility or intent is made. No author or journal contact was made.

Author: Neo, with independent evidence review. 27 December 2026. Original presentation and code: Apache-2.0; underlying article/workbook rights remain with their owners.
