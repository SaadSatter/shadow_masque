"""Evidence helper (G4-RC item 4): raise exactly one TR-3 inference error (the 3rd EncoderTR3.features call in this process)."""
def install(at=3):
    from agents.rl import tr3
    real, n = tr3.EncoderTR3.features, [0]
    def f(self, *a, **k):
        n[0] += 1
        if n[0] == at:
            raise RuntimeError("G4-RC: one injected TR-3 inference error")
        return real(self, *a, **k)
    tr3.EncoderTR3.features = f
    return n
