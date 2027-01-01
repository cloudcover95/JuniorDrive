# dyno — JuniorDrive

Dyno / tuner / ECU, end-user slice. People need it in
JuniorDrive (Cloud 2027-01-01), not VanBuild-only.
Source set in Drive (DYNO/TUNER docs, `dyno.py`,
`ecu obd teeny`) stays there — not bundled, not fetched.

- Read-only OBD-II mode-01 decode, integer milli units:
  rpm `0x0C`, speed `0x0D`, coolant `0x05`, intake `0x0F`,
  throttle `0x11`, MAP `0x0B`. Unknown PID refused.
- Dyno run scoring: peak power/torque + rpm at peak,
  `P = torque x omega` integer milli-kW.
- Tuner profiles: named runs, descriptive compare,
  trit gain/loss with 0.5 kW deadband abstain.
- Close-linked run ledger, tamper-detecting, no wall clock.
- 6-vote pore, deny = held.

Hard bound: `ecu_write=false`, `flash=false`,
`actuate=false` sealed. No write/flash path exists in
this module; a write-claiming profile is refused.
Operator hardware (OBD adapter / Teensy / dyno) is
theirs; `hardware_present=false` in recorded inventory.
MIT, stdlib, no I/O, `JUNIOR_SVD=0`.

Paths: `core/dyno.py`, `docs/DYNO.md`,
`tests/test_dyno.py`.

## Compliance / licensing — not responsible

MIT licensed; see repo `LICENSE`. Software is provided
"AS IS", without warranty of any kind. Authors and
copyright holders are not liable for any claim, damages,
or other liability arising from use of this module, to
the fullest extent the MIT license allows.

Descriptive, read-only tooling only. Not tuning, repair,
safety, emissions, or legal advice; not a certification
that any vehicle, tune, dyno run, or result is safe,
accurate, road-legal, or emissions-compliant.

Operator is solely responsible for their vehicle,
hardware, dyno setup, calibration, and compliance with
all applicable laws and rules (including emissions,
safety, road-use, and venue rules) where they operate.
Any ECU write, flash, tune change, or actuation done
outside this module is the operator's own act, at their
own risk — this module provides no such path and does
not authorize one. Verify readings independently before
acting on them; if unsure, do not run.
