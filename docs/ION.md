# ION — ionizers, JuniorDrive fuel expansion

MIT. Stdlib, pure, no I/O. `python3 ion.py`,
`python3 -m unittest test_ion`.

Kinds: corona_needle, bipolar, plasma_corona,
electrostatic, ion_sense (sensor only, generates
nothing). Onset field and ozone coefficient per
kind are labelled approximations; operator
override is recorded in `custom_mask`.

Model, integer milli: field kV/mm, density-scaled
onset, saturating ion fraction, residence and
rational decay survival, dose, ozone proxy
milli-ppm (uncalibrated), parasitic power.
Below onset is `passed` — no ionization claimed.
Ozone over the candidate bound, power over the
45W envelope, or field over the density-scaled
breakdown approximation is `held`, never trimmed.
Tight ozone is `photon`.

Benefit claim is sealed at 0. Intake/fuel ionizer
economy gain is unproven in this module; net is
parasitic draw only until operator dyno A/B data
with abstention denominators says otherwise. Desk
consensus across kinds is descriptive, paper only,
abstentions in the denominator. No advice.

Research suite shape: 6 planes x dim64
(os field, vault power, notes dose, media ozone,
cad residence, stock net), present_mask absent
null, junior_absmean Winsor-P95, mask scorer
11dot-9ham gate-320 tie photon-held, Gaia I2_S
0x24 internal / MS 0x49 export-only, glass folds
analogue, quant ledger float_bytes=0, telemetry,
MCE rails strand-qualified, pipes, variables
sealed vs candidate, vote_mask pore deny=held
candidate not wired, inference-run record, probe
skip_absent.

Bounds: hv_enable/actuate/ecu_write/flash/advice/
train false sealed, JUNIOR_SVD=0, weights and
hardware absent, watts unmeasured, goldend slot28
consumed never forked, registry 28/22,
JuniorDrive slot17. High-voltage hardware is
operator domain: interlocked, measured, never
enabled by this module. Ozone is a respiratory
hazard; the proxy bound is not a safety cert.

AS IS, not responsible. No accuracy, economy,
emissions, or safety claim.
