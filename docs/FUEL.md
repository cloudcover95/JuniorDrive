# fuel — JuniorDrive

Dyno fuel sim, beside `core/dyno.py` (dyno173).
Cloud 2027-01-01: add fuel sim to dyno live,
codified against the lean optimizations found
previously (lean233, mask232, opt220).

- Integer milli only; float/bool refused at the
  boundary. Fuel constants one tuple table
  (gasoline/e85/diesel/methanol: stoich, density,
  LHV, approx textbook; operator override in
  `prepare()`, labelled `custom_mask`).
- `prepare()` validates once; `step()` returns an
  int tuple, no dict/bool soup per step;
  `summary()` skips dict/seal (`close=None`, not a
  record); `record()` seals once per run.
- Power formula dyno173 parity:
  `torque*rpm*10472//100000000` milli-kW.
- Fuel flow from power + brake efficiency:
  `fuel_mg_s = P_w*1e6/(eta_milli*lhv_milli)`;
  BSFC, injector cc/min + duty milli, tank use
  integrated over `dt_ms`, endurance at average.
  Air-side estimator `air/(stoich*lambda)`
  cross-checks.
- Lambda trit, 20 milli deadband abstain
  (+1 lean, -1 rich). Duty >850 milli photon
  (candidate threshold), >1000 held, never
  trimmed. Zero power passed, no fuel call.
- `vote_mask` 6-bit AND, bools only at record
  boundary; close-linked seal, tamper breaks
  `verify()`. Fuel compare trit, 0.5 L deadband.

Model bound, labelled: idle, accessory, and
transient enrichment fuel are not modelled;
efficiency is an operator input, not measured.
Descriptive sim only — not tuning, repair, safety,
emissions, or legal advice, and not a certification
that any vehicle, tune, or result is safe, accurate,
road-legal, or emissions-compliant.

Hard bound: `ecu_write=false`, `flash=false`,
`actuate=false`, `advice=false` sealed; no write,
flash, or actuation path exists in this module.
Operator hardware is theirs;
`hardware_present=false` in recorded inventory.
MIT, stdlib, no I/O, `JUNIOR_SVD=0`, weights absent.

## Compliance / licensing — not responsible

MIT licensed; see repo `LICENSE`. Software is
provided "AS IS", without warranty of any kind.
Authors and copyright holders are not liable for
any claim, damages, or other liability arising
from use of this module, to the fullest extent
the MIT license allows. Operator is solely
responsible for their vehicle, hardware, dyno
setup, calibration, and compliance with all
applicable laws and rules where they operate.
Any ECU write, flash, tune change, or actuation
done outside this module is the operator's own
act, at their own risk — this module provides no
such path and does not authorize one. Verify
readings independently before acting on them;
if unsure, do not run.

Paths: `core/fuel.py`, `docs/FUEL.md`,
`tests/test_fuel.py`.
