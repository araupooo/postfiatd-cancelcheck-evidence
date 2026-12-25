# CancelCheck evidence pack

Source evidence for the `CancelCheck` (`CheckCancel`, type 18) transaction in
`postfiatorg/postfiatd` at pinned commit
`0085a1ff885d6a446369cf73a4430f75af22be55`. The report covers the
transaction format and its single required field, the `featureChecks` gate,
the base flag mask (no transactor override), the unconditional own
preflight, the ordered preclaim checks (entry existence, then the
expiry/permission matrix for source, destination, and third party), and the
apply path (destination and owner directory removal, source owner-count
decrement, entry erasure, no transfer), plus result codes, negative cases,
and limitations. A synthetic standard-library harness mirrors that branch
order in 58 cases; it does not execute postfiatd and observes no ledger.

Evidence lives in `evidence/2026-12-26-cancelcheck/`:
`REPORT.md` (cited analysis), `INDEX.md` (one row per harness case),
`harness/model.py`, `logs/harness.json` and `logs/harness.log` (unedited
harness output), `scripts/verify-upstream-pin.sh` (fresh-fetch anchor
check against the pinned commit), `clean-clone-transcript.txt`, and
`MANIFEST.sha256` covering seven files.

CI (`.github/workflows/ci.yml`) runs on push and manual dispatch: it
reruns the harness and asserts overall pass while printing
passed/total/digest, verifies the upstream pin anchors, checks the
manifest, confirms that a one-byte tamper of `REPORT.md` in a copy is
detected, and reruns the harness plus manifest check in a clean clone of
the pushed commit. `.github/workflows/tamper-abort.yml` is a manual
expected-failure workflow performing the same tamper check on its own.

See `ci-evidence.md` for the local verification record and the hosted
verification placeholder to be completed after push.
