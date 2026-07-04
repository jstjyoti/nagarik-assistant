"""Central config. One place to change the model, temperature, and scope."""
import os

# Stable, cheap, fast — the right default for a citizen-facing FAQ layer.
# Swap to "gemini-3.5-flash" for the newest model, "gemini-2.5-pro" for hard reasoning.
MODEL = os.getenv("NAGRIK_MODEL", "gemini-2.5-flash")

# Low temperature: civic answers should be consistent, not creative.
TEMPERATURE = float(os.getenv("NAGRIK_TEMPERATURE", "0.2"))

# The single job this assistant is allowed to do. Anything outside -> escalate.
SCOPE = "municipal services for the city of Bengaluru (BBMP)"

# Confidence below this -> route to a human instead of answering.
ESCALATE_BELOW = 0.55