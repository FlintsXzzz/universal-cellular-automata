"""Deterministic cross-platform PRNG (mulberry32).

Byte-for-byte compatible with the TypeScript implementation in
``web/src/simulation/rng.ts``. See docs/SEMANTICS.md section 7.
"""

from __future__ import annotations

import numpy as np

M32 = 0xFFFFFFFF
_U32 = np.uint32


class Mulberry32:
    """32-bit wrapping mulberry32 generator."""

    __slots__ = ("a",)

    def __init__(self, seed: int = 0) -> None:
        if not isinstance(seed, int):
            raise TypeError("seed must be an int")
        self.a = seed & M32

    def next_u32(self) -> int:
        a = (self.a + 0x6D2B79F5) & M32
        self.a = a
        t = ((a ^ (a >> 15)) * (1 | a)) & M32
        t = ((t + (((t ^ (t >> 7)) * (61 | t)) & M32)) & M32) ^ t
        t &= M32
        return (t ^ (t >> 14)) & M32

    def get_state(self) -> int:
        """Return the current one-word state as an unsigned 32-bit integer."""
        return self.a

    def set_state(self, value: int) -> None:
        """Set the current one-word state, wrapping to unsigned 32-bit."""
        if not isinstance(value, int) or isinstance(value, bool):
            raise TypeError("rng state must be an int")
        self.a = value & M32

    def random(self) -> float:
        return self.next_u32() / 4294967296.0

    def randoms(self, n: int) -> np.ndarray:
        """Draw ``n`` floats in row-major order as a float64 array."""
        if n == 0:
            return np.empty(0, dtype=np.float64)
        # Vectorised but still exact: mulberry32 is sequential, so we must
        # iterate. Kept in a tight loop with local bindings.
        out = np.empty(n, dtype=np.float64)
        a = self.a
        for i in range(n):
            a = (a + 0x6D2B79F5) & M32
            t = ((a ^ (a >> 15)) * (1 | a)) & M32
            t = ((t + (((t ^ (t >> 7)) * (61 | t)) & M32)) & M32) ^ t
            t &= M32
            out[i] = ((t ^ (t >> 14)) & M32) / 4294967296.0
        self.a = a
        return out
