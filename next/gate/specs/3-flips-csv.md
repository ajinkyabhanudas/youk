# Download flips as CSV
`GET /api/v3/checks/<uuid>/flips.csv`
R1: It answers 200 with content type text/csv, a header row `timestamp,up`, and one row for each flip with the same values as the JSON flips call, newest first.
R2: It accepts the same `start`, `end` and `seconds` filters as the JSON call, with the same meaning, and answers 400 when one is invalid.
R3: It returns at most 1000 rows, the newest ones. When rows were left out, the answer has the header `X-Truncated: 1`; otherwise that header is absent.
R4: A read-only key works. A check of another project gives 403 and an unknown check gives 404.
R5: The header `Content-Disposition` makes it a download named `flips-<uuid>.csv`.
