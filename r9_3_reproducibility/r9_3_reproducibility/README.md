# R9.3 — FD004 Reproducibility

The approved Revision 8 archive (20 December 2026) was compared with the isolated Revision 9 replay archive (22 December 2026). Original frozen artifacts were retained.

## Verification

- Published FD004 notebook: 46 sequential code-cell execution counts (1–46); shared utilities executed as cell 3; no saved error outputs. All 165 CV runs were resumed from signature-matched checkpoints; this was not a fresh 165-run CV training experiment. The selected final and five fold models were refit and serialized.
- Both archives independently verify all 23 entries in their own original manifests. Sixteen frozen files match byte-for-byte between archives.
- All six Keras containers have different outer SHA-256 digests, but all six internal `model.weights.h5` files are byte-for-byte identical. The serialized configurations match after canonicalizing only runtime-specific shared object IDs (preserving sharing relationships); save dates differ. The point-model manifest changes accordingly.
- All 53 CV results files, including OOF predictions, calibration intervals, qhat stability, and escalation outputs, match byte-for-byte. The six normalizers, difficulty/conformal parameters and run metadata match. All eight PNG figures match; the eight PDF and eight SVG files have nonidentical bytes.
- The original approved frozen artifact archive remains the source of truth. No new official test evaluation was performed.

## Files

- `verify_fd004_r93.py`: read-only reproducible SHA-256 comparison.
- `r93_comparison.json`: per-file original/replay hashes, inner Keras weight verification, configurations and CV file comparison.
- `r93_notebook_execution_check.json`: inspection of the saved GitHub notebook execution and checkpoint logs; the outputs are consistent with the reported clean run, not independent observation of the Colab runtime restart.

## Reproduce

From the repository root, using the two downloaded archives:

```bash
python r9_3_reproducibility/verify_fd004_r93.py --original cmapss_fd004_revision8_20261220T132157536621Z.zip --replay cmapss_fd004_revision8_20261222T124026325988Z.zip --output r93_reproduced.json
```

No training or model loading is needed. The script refuses to overwrite an existing report. The official FD004 test remains closed pending supervisor approval.
