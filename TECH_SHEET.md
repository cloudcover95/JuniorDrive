# JuniorDrive — Tech Sheet
<!-- adroit-equal: MIT where LICENSE present; loopback-only; goldend-osai-omega/1 -->
| Field | Value |
|---|---|
| Slot / plane / role | 17 / cad / sim |
| Pin / image | pin:live / full |
| Registry binding | `kernel/engines/fsd_drive_rail.py sim-to-real` |
| Protocol | `goldend-osai-omega/1` rate `0.05` bind `127.0.0.1` |
| Flags | mint/socket/fetch/model_pull/ue5_launch/ml_kem = false |
| Python files / test files | 8 / 1 |
| README bytes | 278 |
| LICENSE file | present (MIT) |
| Gaia modules | `core/gaia_receipt.py` |

## Run / test (verified paths, not executed here)
- Entry candidates: `README.md`, `lean_read.py`
- Tests: `tests/test_smoke.py`
- Test cmd: `python3 -m pytest -q` if pytest installed, else sandbox swarm plane vote.
- Serve: loopback only; never 0.0.0.0. Transient self-check, kill after.

## Honest labels
- Watts measured=false unless wall-measured on named host.
- I2_S internal gaia mapping (-1→10,0→00,+1→01 LSB-first); MS mapping only at GGUF/bitnetd export.
- No commits from automation; milestone pack/email deployment.
