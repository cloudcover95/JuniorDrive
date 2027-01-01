# robotics — JuniorDrive

Use JuniorHome `web3node/robotics/`.
Input: pose.json `{x,y,z,yaw}` and/or depth.npy.
No vendor SDK in this repo.

Audit (2027-01-01): robotics slice is sim/descriptive
only — pose trit sign/deadband with magnitude milli
separate, signed horizon (legacy `q_mark` sign-blind
fixed), 6-vote safety pore (estop/geofence/speed/batt/
link/obstacle, deny = abstain, no command), trit
command capped milli, SceneForge scene receipt,
close-linked records. Bench synthetic labelled
n=400 sim380 abstain20 breach20, close `6e47f94a435d2906`
(drive161). No I/O, no socket, no vendor SDK, no
actuation path in this repo.
Hard bound: `actuate=false`, `fetch=false`,
`train=false`, `model_pull=false`, `ue5_launch=false`,
`render=false` sealed; `hardware_present=false` —
no drive base in recorded inventory. MIT, stdlib,
`JUNIOR_SVD=0`.

## Compliance / licensing — not responsible

MIT licensed; see repo `LICENSE`. Software is provided
"AS IS", without warranty of any kind. Authors and
copyright holders are not liable for any claim, damages,
or other liability arising from use of this module, to
the fullest extent the MIT license allows.

Descriptive, simulation-only tooling. Not robotics,
safety, or legal advice; not a safety system, and not
a certification that any robot, vehicle, motion, or
result is safe, accurate, or compliant. The pore /
estop / geofence votes are software checks, not a
rated safety function — they do not replace a hardware
estop, guarding, or a risk assessment.

Operator is solely responsible for their robot,
vehicle, hardware, workspace, calibration, and
compliance with all applicable laws and rules
(including safety, road-use, airspace, radio, and
venue rules) where they operate. Any actuation,
motor drive, or motion done outside this module is
the operator's own act, at their own risk — this
module provides no such path and does not authorize
one. Verify pose/scan readings independently before
acting on them; if unsure, do not run.
