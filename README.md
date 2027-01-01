# JuniorDrive

Drive rail for the JuniorCloud ecosystem: robotics
sim, SceneForge scene receipts, read-only dyno /
tuner scoring, and descriptive fuel / ion / air /
thermal sims on Goldend protocol rails, behind a
compliance + protections gate. Local-first, peer
operator, no account / cloud / telemetry.

**Not** galkreiser1/juniordrive-backend (unrelated JS).
**Not** AGI_SDK ModelRouter `70B` on Apple Silicon.
**Not** a vehicle controller: no actuation path, no
ECU write path, no vendor SDK in this repo.

## Schematic (Goldend)

```text
operator input (pose / scan / OBD-II log / scene)
  -> trit vec dim64 {-1,0,+1}, magnitude milli separate
  -> scorer 11*dot - 9*ham_L1, gate -320
       etched | photon-held (tie/abstain) | passed
  -> Flagstaff pore, 6-vote AND, deny = abstain
  -> deterministic tool receipt, close-linked
  -> JuniorHome hub, loopback 127.0.0.1 only
```

Models emit structured actions; deterministic tools
execute geometry / scoring. No raw-pixel guessing,
no end-to-end diffusion, exact coordinates or abstain.

## Tech sheet

| Item | Spec |
|---|---|
| Slot / plane / pin | 17 / cad / pin:live (registry 28 / 22) |
| Protocol | `goldend-osai-omega/1`, rate `0.05` |
| Bind | `127.0.0.1` only, never `0.0.0.0` |
| Flags | mint/socket/fetch/model_pull/ue5_launch/ml_kem/train = false |
| Drive flags | actuate/ecu_write/flash/hv_enable/advice/order/executed/render_claim/certified = false, sealed |
| Hardware | `hardware_present=false`, none in inventory |
| Trit | {-1,0,+1}, `junior_absmean`, deadband abstain |
| I2_S gaia (internal) | 0->00 +1->01 -1->10 LSB-first; [0,1,-1,0]=`24` |
| I2_S MS (export) | -1->00 0->01 +1->10 LSB-first; [0,1,-1,0]=`49` |
| Scorer | `11*dot - 9*ham_L1 >= -320`, margin-0 = photon-held |
| Receipt | close-linked, sha256 record, no float in seals |
| SVD | `JUNIOR_SVD=0`, trit compute only |
| Runtime | Python stdlib, no I/O in core modules |
| Watts | unmeasured, ~45W envelope is a deny bound |

## Live now (2027-01-01)

Current to live, not aspirational:

- `core/dyno.py` — read-only OBD-II mode-01 decode
  (integer milli), dyno peak scoring, tuner profile
  compare, 0.5 kW deadband abstain. `docs/DYNO.md`.
  Bench synthetic labelled: base 153310 -> tuned
  161478 milli-kW, delta 8168, trit +1,
  close `6990477e964e5b28`. Tests 7/7.
- Robotics — sim/descriptive only, pose trit, signed
  horizon, 6-vote pore (estop/geofence/speed/batt/
  link/obstacle, deny = abstain). `docs/ROBOTICS.md`.
  Bench synthetic n=400, close `6e47f94a435d2906`.
- `core/gaia_receipt.py`, `core/trit_kinematic.py`,
  `core/land_pin_envelope.py`, `core/modernize118.py`,
  `core/router.py`, `core/fsd_config.py`.
- SceneForge rail: host stages structured actions,
  operator Blender worker is a separate process;
  `glb_claim=false` until one operator background
  run proves a GLB hash. FrameForge arena untouched.
- `core/fuel.py` + `core/fuel_suite.py` — fuel sim
  (BSFC, injector duty, tank/endurance, lambda trit)
  research-suite dense. `docs/FUEL.md`,
  `docs/FUEL_SUITE.md`. Benefit sealed 0 until
  operator dyno A/B.
- `core/ion.py` — ionizer kinds, onset/ozone/dose
  proxies labelled uncalibrated, benefit sealed 0,
  parasitic draw only. `docs/ION.md`.
- `core/air.py` — speed-density intake, boost /
  lean-under-boost held. `docs/AIR.md`.
- `core/thermal.py` — coolant/oil/EGT candidate
  limits, derate milli. `docs/THERMAL.md`.
- `core/protect.py` — compliance + protections
  gate across every surface above: held actions
  (ecu_write/flash/actuate/hv_enable/advice/order/
  executed) have no path, claims/license/payload/
  bind scans, operator attestation denominator 5,
  `certified=false` always. `docs/PROTECT.md`.
  Bench synthetic n=400 etched26/photon134/held240,
  close `8ca166c99bd078a1`. Tests 12/12.
- Compliance: dyno + robotics + protect carry the
  same not-responsible section — MIT "AS IS",
  operator solely responsible, verify
  independently, if unsure do not run. See
  `docs/DYNO.md`, `docs/ROBOTICS.md`,
  `docs/PROTECT.md`. Root `LICENSE` (MIT) now live,
  matching the docs; the labelled gap is closed.

## Use

```bash
python3 -m unittest discover -s tests -v
```

JuniorHome hub side: `python3 web3node/drive_bridge.py`
in JuniorHome, loopback only, transient self-check,
kill after. Weights absent: no local model is
running here, and none is claimed.

## Roadmap — direction, end-user polish

Direction: end user as peer operator. Single-purpose
modules, plain files, deterministic receipts, honest
absent labels. Frontier AI is a polishing tool here,
not a runtime dependency: bring your own model,
it proposes structured actions, tools decide.

1. One-command operator checks: test + bench rerun
   with close printed, no network, no account.
2. SceneForge phase 0: one operator M4 Blender
   `--background` run, GLB hash + watts labelled;
   nothing render-claimed until that closes.
3. Real-log fixtures: operator-supplied OBD-II /
   pose / scan logs, custody-labelled, synthetic
   benches stay labelled synthetic.
4. BYOM frontier packet: structured-action schema
   in, Flagstaff pore gate, deterministic receipt
   out; `model_pull=false`, operator mounts weights.
5. Hardware only on operator word: drive base,
   rails, LiDAR each behind pore + 45W deny bound,
   `actuate=false` until explicitly flipped scoped.
6. Debloat: census docs/core, archive never delete,
   short names, one module one job.

No dates promised. Candidates never silent defaults;
a roadmap item is live only when its receipt is.
