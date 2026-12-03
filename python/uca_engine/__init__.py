"""UCA Engine - Universal Cellular Automata Simulation Engine.

    from uca_engine import Simulation
    from uca_engine.models import GameOfLife

    sim = Simulation(model=GameOfLife(), shape=(100, 100), seed=42)
    sim.randomize(density=0.3)
    sim.step(100)
    print(sim.statistics())
"""

from .core import Mulberry32, Simulation, SpecError, load_library, validate_model
from .core.spec import load_model_file

__version__ = "1.0.0"

__all__ = [
    "Simulation",
    "SpecError",
    "Mulberry32",
    "load_library",
    "load_model_file",
    "validate_model",
    "__version__",
]
