/**
 * Deterministic cross-platform PRNG (mulberry32).
 *
 * Byte-for-byte compatible with the Python implementation in
 * `python/uca_engine/core/rng.py` and docs/SEMANTICS.md section 7.
 */

export class Mulberry32 {
  private a: number;

  constructor(seed: number) {
    if (!Number.isInteger(seed)) {
      throw new TypeError("seed must be an int");
    }
    this.a = seed | 0;
  }

  nextU32(): number {
    this.a = (this.a + 0x6d2b79f5) | 0;
    const a = this.a >>> 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return (t ^ (t >>> 14)) >>> 0;
  }

  getState(): number {
    return this.a >>> 0;
  }

  setState(value: number): void {
    if (!Number.isFinite(value) || !Number.isInteger(value)) {
      throw new TypeError("rng state must be an integer");
    }
    this.a = value | 0;
  }

  random(): number {
    return this.nextU32() / 4294967296;
  }

  /**
   * Fisher-Yates permutation drawn from this generator, using the same
   * descending-loop convention as the Python engine:
   * for i = n-1 .. 1: j = floor(random() * (i + 1)); swap perm[i], perm[j].
   */
  permutation(n: number): number[] {
    const perm = new Array<number>(n);
    for (let i = 0; i < n; i++) perm[i] = i;
    for (let i = n - 1; i > 0; i--) {
      const j = Math.floor(this.random() * (i + 1));
      const tmp = perm[i];
      perm[i] = perm[j];
      perm[j] = tmp;
    }
    return perm;
  }
}
