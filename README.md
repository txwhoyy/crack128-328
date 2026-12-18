# Pollard Rho + Miller-Rabin: Factor 128 Big Integers in Pure Python

![make.fun competition](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb.svg)
![make.fun rank](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/txwhoyy/crack128-328/rank.svg)
![make.fun reward](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/txwhoyy/crack128-328/reward.svg)

Entry for the make.fun bounty
[Crack 128 Big Numbers: Fastest Python Factorer](https://make.fun/competitions/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb):
given up to 128 integers below 2^62, print each one's prime factors in
non-decreasing order, as fast as possible in pure Python 3.13 (standard
library only).

## How it works

`main.py` applies the cheapest test first:

1. **Batch small-factor strip** — one `math.gcd` against the primorial of
   the primes below 1000 finds every small factor at once, instead of 168
   separate trial divisions.
2. **Deterministic Miller-Rabin** — bases 2, 7, 61 below 4,759,123,141 and
   the seven bases proven for all integers below 2^64 above that, so primes
   (including the largest below 2^62) are recognised immediately and strong
   pseudoprimes / Carmichael numbers are still judged composite.
3. **Perfect-power split** — `math.isqrt` and a verified cube-root check
   crack prime squares and cubes instantly instead of leaving them to the
   rho search.
4. **Pollard's rho with Brent's cycle search** — batched gcds (one gcd per
   16 steps, product accumulated unreduced between gcds), a step-by-step
   replay when a batch swallows both factors, and a fresh polynomial
   constant/start if one degenerates. Both halves of every split are
   factored recursively and re-checked for primality.

Duplicate inputs are answered from a cache. The program reads each
`/input/<id>.in` (or `$MAKEFUN_INPUT_DIR`) and writes `/output/<id>.out`
(or `$MAKEFUN_OUTPUT_DIR`), one line of space-separated prime factors per
input number.

## Run it

```sh
MAKEFUN_INPUT_DIR=/input MAKEFUN_OUTPUT_DIR=/output python3 -P -s main.py
```

---

Built for [make.fun](https://make.fun/?ref=g586rfkm) — referral code
`g586rfkm`.
