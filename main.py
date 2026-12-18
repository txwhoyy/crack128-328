#!/usr/bin/env python3
"""Factor up to 128 integers below 2^62, fast, in pure Python.

Strategy, cheapest test first:
  1. One gcd against the primorial of the primes below 1000 strips every
     small factor at once (a single C-level gcd instead of 168 divisions).
  2. A deterministic Miller-Rabin test decides primality of what is left:
     bases 2, 7, 61 below 4,759,123,141, and the seven bases proven for
     every integer below 2^64 above that.  Primes therefore never reach
     the factor search, and no strong pseudoprime slips through.
  3. Perfect-square and perfect-cube checks split prime powers instantly.
  4. Pollard's rho with Brent's cycle search and batched gcds splits the
     remaining composites; both halves are factored recursively.

Duplicate inputs are answered from a cache.  The program reads every
*.in file in MAKEFUN_INPUT_DIR (default /input) and writes the matching
*.out file in MAKEFUN_OUTPUT_DIR (default /output): one line per input
number, its prime factors in non-decreasing order, space separated.
"""

import os
from math import gcd, isqrt


def _primes_below(limit):
    sieve = bytearray(b"\x01") * limit
    sieve[0:2] = b"\x00\x00"
    for i in range(2, isqrt(limit) + 1):
        if sieve[i]:
            step = i
            start = i * i
            sieve[start:limit:step] = b"\x00" * ((limit - 1 - start) // step + 1)
    return [i for i in range(limit) if sieve[i]]


_SMALL_PRIMES = _primes_below(1000)
_PRIMORIAL = 1
for _p in _SMALL_PRIMES:
    _PRIMORIAL *= _p

# Deterministic Miller-Rabin base sets.
_BASES_SMALL = (2, 7, 61)  # proven below 4,759,123,141
_BASES_64 = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)  # below 2^64


def _is_prime(n):
    """Deterministic primality for n < 2^64; n has no factor below 1000."""
    if n < 1009 * 1009:
        return n > 1
    d = n - 1
    s = ((d & -d).bit_length()) - 1
    d >>= s
    nm1 = n - 1
    bases = _BASES_SMALL if n < 4759123141 else _BASES_64
    for a in bases:
        x = pow(a, d, n)
        if x == 1 or x == nm1:
            continue
        for _ in range(s - 1):
            x = (x * x) % n
            if x == nm1:
                break
        else:
            return False
    return True


def _pollard_brent(n):
    """Return a non-trivial factor of composite n (no small factors)."""
    c = 1
    while True:
        y = 2 + c
        r = 1
        q = 1
        g = 1
        batch = 16
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                step = batch if batch < r - k else r - k
                for _ in range(step):
                    y = (y * y + c) % n
                    q *= x - y
                g = gcd(q % n, n)
                q = 1
                k += step
            r <<= 1
        if g == n:
            # The batch swallowed both factors; replay it step by step.
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = gcd(x - ys, n)
        if g != n:
            return g
        # Degenerate polynomial for this n; try the next constant/start.
        c += 1


def _factor_big(n, out):
    """Append prime factors of n (no factor below 1000) to out."""
    if n == 1:
        return
    if _is_prime(n):
        out.append(n)
        return
    root = isqrt(n)
    if root * root == n:
        _factor_big(root, out)
        _factor_big(root, out)
        return
    cube = round(n ** (1.0 / 3.0))
    for cand in (cube - 1, cube, cube + 1):
        if cand > 1 and cand * cand * cand == n:
            _factor_big(cand, out)
            _factor_big(cand, out)
            _factor_big(cand, out)
            return
    d = _pollard_brent(n)
    _factor_big(d, out)
    _factor_big(n // d, out)


def factor(n):
    """Return the sorted list of prime factors of n >= 2."""
    out = []
    g = gcd(n, _PRIMORIAL)
    if g > 1:
        for p in _SMALL_PRIMES:
            if g == 1:
                break
            if g % p == 0:
                while n % p == 0:
                    out.append(p)
                    n //= p
                g //= p
        if n == 1:
            return out
    _factor_big(n, out)
    out.sort()
    return out


def main():
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(output_dir, exist_ok=True)
    cache = {}
    for name in os.listdir(input_dir):
        if not name.endswith(".in"):
            continue
        with open(os.path.join(input_dir, name), "rb") as fh:
            data = fh.read().split()
        if not data:
            continue
        count = int(data[0])
        lines = []
        for token in data[1:1 + count]:
            n = int(token)
            line = cache.get(n)
            if line is None:
                line = " ".join(map(str, factor(n)))
                cache[n] = line
            lines.append(line)
        out_name = name[:-3] + ".out"
        with open(os.path.join(output_dir, out_name), "w") as fh:
            fh.write("\n".join(lines))
            fh.write("\n")


if __name__ == "__main__":
    main()
