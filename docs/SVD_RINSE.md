# SVD Rinse — JuniorCloud Trit Kinematic Core

Protocol: goldend-osai-omega/1

## What changed

The previous FSD path used `scipy.linalg.svd` for:
- gravity well (rank-1 energy)
- structural deviation
- spectral entropy / void detection

That path is replaced by `core/trit_kinematic.py`:

- Winsor-P95 → trit → I2_S pack (same protocol as the trit MCP kernel)
- Active-trit ratio as structural score
- Stdlib kinematic fold and collision horizon
- No scipy, no external SVD

## Mapping

- Telemetry still lands in the JuniorHome **cad** runtime via `kernel/engines/drive_adapter.py`
- Packed scans can be inserted into the tritvec DB for indexing
- Gaia receipts can be emitted from the Home side

## What stays operator-local

Full multi-modal fusion, f110_gym wrapper, PPO training, and ONNX export remain on the operator box. The public/repo surface is now the trit core.
