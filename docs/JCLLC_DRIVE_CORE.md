# JCLLC-DRIVE Core (landed)

Protocol: goldend-osai-omega/1

## Landed

- `core/fsd_config.py` — branch A/B/C thresholds
- Home cad mapping remains in JuniorHome `kernel/engines/drive_adapter.py`

## Still operator-local (large / external deps)

- Full `fsd_math.py` (SVD, spectral entropy, multi-modal fusion)
- `environments/jcllcdrive_env.py` (f110_gym wrapper)
- `sandbox_node.py` + dashboard
- Training / ONNX export scripts
- Omni_Vault recordings and f1tenth_gym clone

These stay on the operator box until a smaller, stdlib-only subset is extracted. No model pull. Loopback only.
