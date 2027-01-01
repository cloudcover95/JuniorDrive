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
