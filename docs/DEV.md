# JuniorDrive developments — MCE x integrations

Roadmap, done=0. `core/dev.py` + `docs/DEV.md`.
MIT, stdlib, no I/O. Slot 17, registry 28/22.
Goldend bench protocol: not trained, not future
proof, weights/hardware absent, flags false sealed
incl. actuate/ecu_write/flash/render, JUNIOR_SVD=0.

## Open source or OEM?

| integration | licence reality | repo rule |
|---|---|---|
| ROS 2 / DDS | core Apache-2.0 | culled, never vendored; setpoint schema only |
| EtherCAT IgH/SOEM | GPL, ETG spec | operator separate process, skip_absent |
| CAN FD tooling | ISO std, GPL/LGPL tools | capture-log parser only, no socket |
| RS-485 servos | vendor protocols | log parser only, polled labelled |
| OEM smart drive | closed firmware | kHz loop external, never claimed |
| Blender/OpenSCAD | GPL | operator worker, GLB hash proof |
| JuniorDrive core | MIT | packet, pore, receipt, scoring |

## Developments, in order

1. license-root — LICENSE at root (docs cite it,
   none live yet).
2. mce-packet — land MCE strand packet (temporals/
   actives, bare refused, trit dim64, gate-320,
   Flagstaff pore deny=held, close-linked).
3. bus-budget — worst-case cycle+jitter checker;
   refuse a cycle a bus cannot hold, no downgrade.
4. ros2-bridge — plan layer setpoints 1-100ms,
   never servo loop, interface only.
5. ethercat-adapter — servo 100us-1ms, separate
   process, receipt only.
6. canfd-log / rs485-log — read-only operator log
   parsers, custody-labelled fixtures.
7. real-logs — OBD/pose/scan real fixtures;
   synthetic benches stay labelled synthetic.
8. scene-phase0 — one operator Blender background
   run, GLB hash + watts; glb_claim=false until then.
9. byom-packet — frontier model proposes structured
   actions, pore decides, deterministic receipt.
10. one-command — test+bench, zero tests is failure.
11. hardware — only on operator word, pore + ~45W
    deny-not-trim, actuate=false until scoped flip.
12. debloat — census, archive never delete.

Each item closes only on its proof gate in
`dev.py`, never on a claim. Candidates never
silent defaults.

## Compliance / licensing — not responsible

MIT "AS IS", no warranty, authors not liable to
the fullest extent MIT allows. Descriptive packet/
receipt only; not robotics/safety/legal advice,
not a safety system or certification. Pore logic
is not a rated safety function, no substitute for
hardware estop, guarding, or risk assessment.
Operator solely responsible for robot, hardware,
workspace, calibration and applicable law. Any
actuation outside this module is the operator's
own act at their own risk; this module provides
no such path and authorizes none. Verify
independently; if unsure, do not run.
