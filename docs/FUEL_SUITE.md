# fuel suite — JuniorDrive

Fuel236 dyno sim aligned to the research suite,
capability-dense, one standalone file beside
`core/fuel.py`. Cloud 2027-01-01.

Surfaces, all integer milli, float/bool refused:

- Fuel core cloned from fuel236, formula parity
  (power, fuel flow, BSFC, duty, tank, endurance,
  air-side estimator, lambda trit deadband).
- Plane rows: 6 planes x dim64, channels
  os=power, vault=BSFC, notes=lambda, media=duty,
  cad=fuel mg/s, stock=cc/min; bucket64 mean bins,
  `junior_absmean` Winsor-P95 quantize, gamma milli
  outside, `present_mask`, absent plane null never
  a measured zero row, hard `split_id`.
- Mask scorer `11dot-9ham`, gate-320, tie
  photon-held; pos/neg uint64 masks; Gaia I2_S
  `0x24` internal, MS `0x49` export-only labelled;
  bit-sliced column fold.
- Glass folds: Descartes reflect x/y/z + invert
  diagnostics, denominator present x 4,
  analogue only, no etch/laser/hardware claim.
- Quant ledger: close-linked per-plane records,
  embed tied, `float_bytes=0`, trit bytes counted,
  gamma per-channel, chain verify, tamper breaks.
- Research desk: descriptive consensus across
  gasoline/e85/diesel/methanol on the same
  samples, paper only, abstentions in denominator,
  outcome hit/miss/abstain scoring. No advice,
  no executed calls.
- Desktop one-tab shape: telemetry row, MCE
  `temporals`/`actives` rails strand-qualified
  (bare `mce` refused), pipe chips with honest
  denominators.
- Variables registry: sealed gate/horizon/scorer/
  train/ecu/flash/actuate/advice; candidate
  margin/present/duty dials; unknown or sealed
  override raises, no silent flip.
- Inference record `juniorllm-inference-run/1`
  carrying plane, channel, masks, packed row,
  split_id, summary, folds, desk, telemetry,
  rails, pipes, probes; vote_mask pore
  deny=held, candidate, not wired.
- Probe mlx/metal/neon/c11 `skip_absent`; native
  only after bit-exact parity vs this oracle;
  watts unmeasured.

Bounds: descriptive sim only, synthetic labelled
in bench, no accuracy claim. Idle/accessory/
transient fuel not modelled; efficiency is an
operator input. Not tuning, repair, safety,
emissions, or legal advice; not a certification
that any vehicle, tune, or result is safe,
accurate, road-legal, or emissions-compliant.

Hard bound: `ecu_write=false`, `flash=false`,
`actuate=false`, `advice=false`, `train=false`
sealed; no write, flash, actuation, or advice
path exists. `hardware_present=false`,
weights absent, `JUNIOR_SVD=0`, goldend slot28
protocol consumed never forked, registry 28/22,
JuniorDrive slot17. MIT, stdlib, no I/O.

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

Paths: `core/fuel.py`, `core/fuel_suite.py`,
`docs/FUEL.md`, `docs/FUEL_SUITE.md`,
`tests/test_fuel.py`, `tests/test_fuel_suite.py`.
