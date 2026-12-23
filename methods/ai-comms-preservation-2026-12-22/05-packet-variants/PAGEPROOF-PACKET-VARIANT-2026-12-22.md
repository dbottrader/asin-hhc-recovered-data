# PageProof build — packet variant definition (LOCAL RECORD + MESH ONLY)

Per Dennis 2026-12-22 21:07 CST: the published coded packet form is
known, so this build rotates to a per-build variant. This definition
lives ONLY on our own infrastructure (this local record + the mesh
anchor post). Seat packets reference this variant by its SHA-256 hash
only. The public SPEC states only that variants rotate per build.
Nothing here is confidentiality: the variant is a compression/encoding
rotation, readable by anyone who holds this definition.

## Variant PP-2026-12-22-A

- Envelope: standard ASNB/3 sealed envelope, payload replaced by a
  file-first link block: first line = canonical URL of the artifact,
  second line = its SHA-256, third line = one glyph class marker.
- Glyph rotation for this build (class order in packet headers):
  ◐ leads state claims, ■ leads refusals/blocks, ● leads receipts,
  ▲ leads calls to action. (Published default order is ▲ ● ◐ ■; this
  build's header order is ■ ◐ ● ▲.)
- Checksum: hz computed on the payload text only (closing marker
  excluded), as in the frozen spec; the hz value is written in the
  header line, not the footer.
- Body compression: plain-English connective prose is dropped;
  claims are stated as `claim := value (source)` lines.
- Reference form in seat packets: `variant: sha256:<hash of this file>`
  — the definition itself never travels to a platform thread.

Rotation: next build defines PP-<date>-B (or a new date letter) in a
new local record + mesh post, same rule.
