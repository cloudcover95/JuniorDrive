# core/dev.py -- MIT, stdlib, no I/O.
# What JuniorDrive (slot 17) should develop from
# MCE x integrations. Roadmap only: done=0, each
# item closes only on its proof gate, never a claim.
# Open source vs OEM, labelled: ROS 2 core is
# Apache-2.0 (culled here, never vendored), EtherCAT
# stacks IgH/SOEM are GPL (operator separate process,
# same boundary as Blender), CAN FD is an ISO
# standard with GPL/LGPL tooling (log files only,
# no socket in core), OEM smart drives are closed
# (MCU kHz loop stays in the drive, external).
# JuniorDrive ships MIT interface + packet + receipt
# only. Goldend bench protocol: not trained, not
# future proof, weights/hardware absent.
import hashlib
import json

FLAGS = {"mint": False, "socket": False, "fetch": False,
         "model_pull": False, "ue5_launch": False,
         "ml_kem": False, "train": False,
         "actuate": False, "ecu_write": False,
         "flash": False, "render": False}
JUNIOR_SVD = 0
PROTOCOL = "goldend-osai-omega/1"
RATE_MILLI = 50
SLOT = 17  # JuniorDrive, registry 28 / 22 pin:live
STATUS = "roadmap_done_0"

# licence class: what may enter this MIT repo.
# mit = vendor ok; interface = schema/packet only,
# code operator-mounted; separate = operator process
# only (GPL boundary); external = never in repo.
LICENCES = ("mit", "interface", "separate", "external")

# id, layer, licence, status, proof gate, deps
ITEMS = (
    ("license-root", "repo", "mit", "absent",
     "LICENSE at root byte-matches docs claim", ()),
    ("mce-packet", "servo", "mit", "staged",
     "mce/drive.py landed, tests green in repo",
     ("license-root",)),
    ("bus-budget", "servo", "mit", "absent",
     "worst-case cycle+jitter checker, refuse unholdable",
     ("mce-packet",)),
    ("ros2-bridge", "plan", "interface", "absent",
     "setpoint schema only, apache culled not vendored, "
     "never servo loop", ("mce-packet",)),
    ("ethercat-adapter", "servo", "separate", "absent",
     "operator GPL stack separate process, skip_absent, "
     "packet receipt only", ("bus-budget",)),
    ("canfd-log", "distributed", "interface", "absent",
     "operator capture-file parser read-only, no socket",
     ("mce-packet",)),
    ("rs485-log", "legacy", "interface", "absent",
     "operator servo-log parser read-only, polled labelled",
     ("mce-packet",)),
    ("drive-loop", "drive", "external", "external",
     "kHz current loop in OEM MCU, never claimed here",
     ()),
    ("real-logs", "data", "mit", "absent",
     "operator OBD/pose/scan fixtures custody-labelled, "
     "synthetic stays synthetic", ("canfd-log",)),
    ("scene-phase0", "scene", "separate", "unproven",
     "one operator Blender background run, GLB hash + "
     "watts labelled", ("license-root",)),
    ("byom-packet", "plan", "interface", "absent",
     "structured-action schema in, pore gate, receipt "
     "out, model_pull=false", ("ros2-bridge",)),
    ("one-command", "repo", "mit", "absent",
     "test+bench rerun one command, zero tests exits 2",
     ("license-root",)),
    ("hardware", "drive", "external", "absent",
     "operator word only, pore + 45W deny, actuate=false "
     "until scoped flip", ("bus-budget", "real-logs")),
    ("debloat", "repo", "mit", "absent",
     "census core/docs, archive never delete, short names",
     ("one-command",)),
)


def validate(items=ITEMS):
    ids = [i[0] for i in items]
    assert len(ids) == len(set(ids)), "dup id"
    seen = set()
    for ident, layer, lic, status, gate, deps in items:
        assert lic in LICENCES, ident
        assert status in ("absent", "staged", "unproven",
                          "external"), ident
        assert gate, ident
        for d in deps:  # deps earlier = acyclic, ordered
            assert d in seen, (ident, d)
        seen.add(ident)
    return True


def vendorable(item):
    """Only MIT enters the repo. Apache/GPL/OEM never."""
    return item[2] == "mit"


def bench():
    validate()
    counts = {}
    for i in ITEMS:
        counts[i[3]] = counts.get(i[3], 0) + 1
    body = {"items": len(ITEMS), "done": 0,
            "status": counts,
            "vendorable": sum(map(vendorable, ITEMS)),
            "flags": FLAGS, "slot": SLOT,
            "evidence": "synthetic_labelled"}
    canon = json.dumps(body, sort_keys=True).encode()
    body["close"] = hashlib.sha256(canon).hexdigest()[:16]
    return body


if __name__ == "__main__":
    print(json.dumps(bench(), sort_keys=True))
