# core/fsd_config.py
"""JCLLC-DRIVE kinematic configuration.
Protocol: goldend-osai-omega/1
"""

class DriveConfig:
    def __init__(self, branch="C"):
        self.branch = branch
        self.reset_to_defaults()

    def reset_to_defaults(self):
        if self.branch == "A":
            self.q_threshold, self.z_safe = 0.90, 1.5
        elif self.branch == "B":
            self.q_threshold, self.z_safe = 0.95, 1.0
        else:
            self.q_threshold, self.z_safe = 0.85, 2.5

    def update(self, params):
        self.q_threshold = float(params.get("q", self.q_threshold))
        self.z_safe = float(params.get("z_safe", self.z_safe))
