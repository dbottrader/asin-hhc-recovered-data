# ASIN-NCEA / CP8 Jitter Lineage — Google Drive Snapshots

This directory preserves the discovered ASIN-NCEA prototype lineage as external Google Drive provenance artifacts.

These files are Drive-sourced snapshots and should not be treated as canonical production claims until they are independently reviewed, built, tested, and promoted through the governance kernel.

## Restore the text snapshots

The repo stores `ASIN_NCEA_TEXT_SNAPSHOTS_20260706.tar.gz.b64` as a UTF-8-safe archive payload. To restore locally:

```bash
base64 -d ASIN_NCEA_TEXT_SNAPSHOTS_20260706.tar.gz.b64 > ASIN_NCEA_TEXT_SNAPSHOTS_20260706.tar.gz
tar -xzf ASIN_NCEA_TEXT_SNAPSHOTS_20260706.tar.gz
```

See `MANIFEST.json` for source Drive IDs, titles, timestamps, byte counts, and SHA-256 hashes for each text snapshot.
