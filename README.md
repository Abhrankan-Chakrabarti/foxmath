# FoxMath 🦊

**Minimalist CLI & library for number theory and cryptography: Shanks's square forms factorization (SQUFOF), Quadratic Sieve (QS) integer factorization, Dixon's random squares integer factorization, Lenstra's ECM elliptic curve factorization, Two-stage Pollard's p-1 factoring, Lucas-Lehmer Mersenne primality test & perfect numbers, Fermat's difference of squares, RSA & Diffie-Hellman cryptosystems, BSGS discrete log solver, arithmetic functions (μ, σ, τ), Jacobi symbol & Solovay–Strassen test, Pollard's ρ factorization, totient & Carmichael functions, Tonelli-Shanks roots, interactive REPL, Weierstrass elliptic curves, Chinese Remainder Theorem, and continued fractions.**

**More about me / other projects:** [abhrankan.duckdns.org](https://abhrankan.duckdns.org)

One binary. Clean output. Zero footguns. Educational by design.

Built with curiosity — for students, tinkerers, and crypto/math enthusiasts.

## Features
- Shanks's square forms factorization (SQUFOF): unconditionally deterministic O(n^(1/4)) binary quadratic form factoring (squfof)
- Quadratic Sieve (QS) integer factorization: polynomial sieving over [-M, M] with Tonelli-Shanks root initialization and GF(2) linear algebra (qs)
- Dixon's random squares integer factorization: sub-exponential integer factorization with quadratic residue factor base and GF(2) linear algebra (dixon)
- Lenstra's elliptic curve factorization (ECM): multi-curve two-stage factoring with Weierstrass curves and SplitMix64 PRNG (ecm)
- Two-stage Pollard's p-1 integer factorization: Stage 1 prime-power exponentiation with automatic prime backtracking and Stage 2 prime difference table (pm1)
- Lucas–Lehmer deterministic primality test for Mersenne numbers M_p = 2^p - 1 and live-streaming prime exponent search (--list) (mersenne)
- Euclid–Euler perfect number generator and test: 2^(p-1) * (2^p - 1) (perfect)
- Fermat's difference of squares factorization: fast factoring when factors are close, with configurable precision, interval, and iteration offset (fermat)
- Textbook RSA cryptosystem: key generation, encryption, CRT-accelerated decryption, and multi-method modulus crack (Pollard's ρ & Fermat's attack) (rsa)
- Diffie-Hellman key exchange: key generation, RFC 3526 peer key bounds validation (2 <= y <= p - 2), shared secret derivation, and BSGS discrete log attack (dh)
- Legendre symbol
- Jacobi symbol (jacobi)
- Solovay–Strassen probabilistic primality test (solovay)
- Modular square root via Tonelli-Shanks (sqrtmod)
- Miller-Rabin primality test: deterministic for n < 3.3 × 10²⁴ via 13 bases, strong probable prime above (isprime)
- Prime factorization via Pollard's rho & trial division with early stderr composite advisory (factor)
- Discrete logarithm solver via Baby-step Giant-step (dlog)
- Euler's totient φ(n) and Carmichael λ(n) (totient)
- Multiplicative order and primitive roots (order)
- Classical arithmetic functions: Möbius μ(n), divisor count τ(n), divisor sum σ(n)
- Extended Euclidean algorithm (egcd) & Bézout coefficients
- Modular multiplicative inverse (modinv)
- Euler/Hermann Machin-like π approximation
- Interactive Python REPL with all functions preloaded (repl)
- Elliptic curve point addition (over finite fields), including
  named curves (secp256k1) with on-curve result validation
- Elliptic curve scalar multiplication k·P (double-and-add), including
  the point at infinity as a first-class result
- Chinese Remainder Theorem solver (handles non-coprime moduli)
- Continued fraction expansion and convergents
- Challenge/quiz mode — practice problems with scoring, or a
  worksheet mode for self-study (Legendre, Jacobi, CRT, SqrtMod, Factor, Totient, DLog, RSA, DH, Mersenne, Perfect, PM1, ECM, Dixon, QS, SQUFOF)
- Symlink-friendly (foxmath-lookup, foxmath-submit, foxmath-stats, foxmath-recent, foxmath-graph, foxmath-qs, foxmath-squfof, foxmath-dixon, foxmath-ecm, foxmath-pm1, foxmath-mersenne, foxmath-perfect, foxmath-fermat, foxmath-rsa, foxmath-dh,
  foxmath-legendre, foxmath-jacobi, foxmath-solovay, foxmath-repl,
  foxmath-sqrtmod, foxmath-isprime, foxmath-factor, foxmath-totient,
  foxmath-order, foxmath-dlog, foxmath-mobius, foxmath-sigma,
  foxmath-tau, foxmath-egcd, foxmath-modinv, foxmath-pi,
  foxmath-ecadd, foxmath-ecmul, foxmath-crt, foxmath-cf,
  foxmath-challenge)
- FactorDB knowledge layer & Research Graph integration (`lookup [--tree]`, `submit`, `stats`, `recent`, `graph`, plus `--factordb` / `--submit` on factoring commands)
- JSON output mode

## Installation

```bash
pip install foxmath
```

Or from source:
```bash
git clone https://github.com/Abhrankan-Chakrabarti/foxmath.git
cd foxmath
pip install -e .
```

Check which version you have installed:
```bash
foxmath --version
```
```
foxmath 0.23.0
```

## Usage Examples

```bash
# Toy RSA: keygen, encrypt, decrypt (with CRT), and Pollard's rho crack
foxmath rsa keygen --bits 32 --seed 42
```
```
RSA 32-bit Keypair:
  Modulus   (n) = 2369625997
  Public  e     = 65537
  Private d     = 18514673
  Prime p       = 48817
  Prime q       = 48541
  Euler phi     = 2369528640
  Carmichael λ  = 197460720
```

```bash
foxmath rsa encrypt 42 17 3233
```
```
Ciphertext c = 2557
```

```bash
foxmath rsa decrypt 2557 413 3233 --p 61 --q 53
```
```
Decrypted message m = 42 (CRT accelerated)
```

```bash
# Factor modulus n (auto-picks Fermat or Pollard's rho), recover d, and decrypt ciphertext
foxmath rsa crack 3233 17 2790
```
```
Factored n = 3233:
  p = 61
  q = 53
  Method       = fermat
  Euler phi    = 3120
  Carmichael λ = 780
  Recovered d  = 413
  Decrypted m  = 65
```

```bash
# Diffie-Hellman: keygen, shared secret derivation, and BSGS discrete log attack
foxmath dh keygen 23 5 --priv 4
```
```
Diffie-Hellman Keypair (p=23, g=5):
  Private key (a) = 4
  Public key  (A) = 4
```

```bash
foxmath dh derive 4 8 23
```
```
Shared secret S = 2
```

```bash
# Recover Alice's private key a from public key A = 4 via BSGS
foxmath dh crack 5 4 23
```
```
Discrete logarithm solved via BSGS:
  Recovered private key a = 4
  Verification: 5^4 ≡ 4 (mod 23)
```

```bash
foxmath factor 360
```
```
360 = 2^3 * 3^2 * 5
```

```bash
# Fermat's difference of squares factorization (fast when factors are close)
foxmath fermat 5959
```
```
✅ Factors of 5959:
p = 59
q = 101
Iterations = 2
⏱️  Execution time: 0.000030 seconds
```

```bash
# Factor via stdin or hex modulus
echo 5959 | foxmath fermat
foxmath fermat -n 0x1747 --quiet
```
```
✅ Factors of 5959:
p = 59
q = 101
Iterations = 2
⏱️  Execution time: 0.000028 seconds
```

```bash
# Custom precision (-p), progress interval (-i), or iteration offset (-s)
foxmath fermat -n 5959 -p 6 -i 100000 -s 1
```

```bash
# Lucas–Lehmer deterministic primality test for Mersenne numbers (M_p = 2^p - 1)
foxmath mersenne 13
```
```
M_13 = 2^13 - 1 = 8191
  ✓ Prime (Lucas-Lehmer test passed)
  Corresponding perfect number: 33550336
```

```bash
# List all Mersenne prime exponents up to limit (streams live as primes are found)
foxmath mersenne --list --limit 31
```
```
Mersenne prime exponents p <= 31:
  2, 3, 5, 7, 13, 17, 19, 31 (8 primes)
```

```bash
# Euclid–Euler perfect numbers: 2^(p-1) * (2^p - 1)
foxmath perfect 33550336
```
```
33550336 is a perfect number (sum of proper divisors equals 33550336)
```

```bash
# Generate perfect number from prime exponent p
foxmath perfect 13 --from-p
```
```
Even perfect number for p = 13:
  2^12 * (2^13 - 1) = 33550336
```

```bash
# Two-stage Pollard's p-1 integer factorization (B1=20, B2=100)
foxmath pm1 1393429 --b1 20 --b2 100
```
```
Factor found: p = 1009
Cofactor:     q = 1381
Stage:        1
Bounds:       B1 = 20, B2 = 100
p - 1:        1008 = 2^4 * 3^2 * 7
Steps:        4
Time:         78 µs
```

```bash
# Lenstra's ECM elliptic curve factorization (B1=50, curves=20)
foxmath ecm 1393429 --b1 50 --curves 20 --seed 42
```
```
Factor found: p = 1009
Cofactor:     q = 1381
Curve index:  1 (of 1 tested)
Stage:        1
Bounds:       B1 = 50, B2 = 500
Curve params: a = 963403, b = 80231
Steps:        5
Time:         162 µs
```

```bash
# Quadratic Sieve integer factorization (B=60, M=3000)
foxmath qs 84923 --b 60 --m 3000
```
```
Factor found: p = 163
Cofactor:     q = 521
Bound B:      60 (Factor base size: 8)
Radius M:     3000
Relations:    18 of 18 needed
Congruence:   84625² ≡ 20021² (mod 84923)
Candidates:   168 sieve candidates checked
Time:         1570 µs
```

```bash
# Shanks's Square Forms Factorization (SQUFOF)
foxmath squfof 84923
```
```
Factor found: p = 163
Cofactor:     q = 521
Multiplier:   k = 1
Cycle 1:      10 steps
Cycle 2:      6 steps
Square Q:     289 (sqrt = 17)
Time:         22 µs
```

```bash
# Dixon's random squares integer factorization (B=30)
foxmath dixon 84923 --b 30
```
```
Factor found: p = 163
Cofactor:     q = 521
Bound B:      30 (Factor base size: 4)
Relations:    14 of 14 needed
Congruence:   505² ≡ 16² (mod 84923)
Steps:        4176
Time:         2634 µs
```

```bash
# Exact deterministic for n < 3.3e24; strong probable prime above
foxmath isprime 104729
```
```
104729 is prime
```

```bash
foxmath isprime 561
```
```
561 is composite
```

```bash
foxmath pi --terms 200
```
```
π ≈ 3.1415926535897932384626433832795028841971693993752  (200 terms)
```

```bash
foxmath legendre 5 17
```
```
Legendre (5/17) = -1
```

```bash
foxmath jacobi 10 13
```
```
Jacobi (10/13) = 1
```

```bash
foxmath solovay 104729
```
```
104729 is probably prime (Solovay-Strassen, 20 rounds)
```

```bash
foxmath sqrtmod 10 13
```
```
sqrt(10) = +/-7 (mod 13)
```

`sqrtmod` uses the Tonelli-Shanks algorithm to find modular square roots
when they exist. It reports an error when the input is a quadratic
non-residue modulo the given odd prime.

```bash
foxmath egcd 30 50
```
```
gcd(30, 50) = 10 = 30*(2) + 50*(-1)
```

```bash
foxmath modinv 3 11
```
```
3^-1 ≡ 4 (mod 11)
```

```bash
foxmath totient 360
```
```
phi(360) = 96
lambda(360) = 12
```

```bash
foxmath order 3 7
```
```
ord_7(3) = 6 (primitive root)
```

```bash
foxmath dlog 3 6 7
```
```
3^3 ≡ 6 (mod 7)
```

```bash
foxmath mobius 30
```
```
mu(30) = -1
```

```bash
foxmath sigma 12
```
```
sigma(12) = 28
```

```bash
foxmath tau 12
```
```
tau(12) = 6
```

```bash
# Interactive REPL (all functions preloaded)
foxmath repl
```
```
FoxMath 0.15.0 Interactive REPL 🦊
All math functions loaded. Type exit() or Ctrl-Z + Enter to quit.
>>> lucas_lehmer(13)
True
>>> perfect_number(13)
33550336
>>> is_perfect(33550336)
True
>>> mersenne_primes(31)
[2, 3, 5, 7, 13, 17, 19, 31]
>>> keys = rsa_keygen(bits=32, seed=42)
>>> rsa_encrypt(42, keys["e"], keys["n"])
2557
```

```bash
# Symlinks (optional)
foxmath-ecadd --x1 1 --y1 2 --x2 3 --y2 4 --p 17
```
```
Result point: (14, 2)
```

```bash
# Named curve (secp256k1) — computes 2G by default
foxmath ecadd --curve secp256k1
```
```
Result point: (89565891926547004231252920425935692360644145829622209833684329913297188986597, 12158399299693830322967808612713398636155367887041628176798871954788371653930)
  ✓ on curve
```

```bash
# Scalar multiplication — same curves, O(log k) double-and-add
foxmath ecmul --curve toy193 --k 7
```
```
Result point: (66, 24)
  ✓ on curve
```

```bash
# toy193: y² = x³ + x + 5 (mod 193), #E = 193 (prime) — small enough to
# hand-verify, structured exactly like secp256k1. G = (1, 59).
# k = 0 or a multiple of the group order lands on the identity:
foxmath ecmul --curve toy193 --k 193
```
```
Result: point at infinity (identity)
```

```bash
# Chinese Remainder Theorem
foxmath crt --r 2 3 2 --m 3 5 7
```
```
x ≡ 23 (mod 105)
```

```bash
# Continued fraction expansion + convergents
foxmath cf --num 355 --den 113
```
```
[3; 7, 16]
  3/1
  22/7
  355/113
```

```bash
# Challenge/quiz mode — worksheet (no prompting)
foxmath challenge --topic legendre --count 2 --seed 1 --reveal
```
```
1. Legendre symbol (10/13)
   Answer: 1
2. Legendre symbol (3/7)
   Answer: -1
```

```bash
# Baby-size discrete log: given G and Q = k·G, recover k.
# Easy at this scale — the same problem at secp256k1's ~10^77 is why ECDSA works.
foxmath challenge --topic ecdlp --count 1 --seed 9 --reveal
```
```
1. On y² = x³ + 1x + 5 (mod 193) with G = (1, 59): find k (2 ≤ k ≤ 20) such that k·G = (60, 171)
   Answer: 16
```

Drop `--reveal` to answer interactively instead, with scoring at the end.
`--topic` accepts `rsa`, `dh`, `pm1`, `ecm`, `dixon`, `qs`, `squfof`, `mersenne`, `perfect`, `legendre`, `jacobi`, `crt`, `ecdlp`, `sqrtmod`, `factor`, `totient`, `dlog`, or `mixed` (default).

```bash
# JSON output
foxmath pi --terms 100 --json
```
```json
{
  "tool": "foxmath",
  "command": "pi",
  "terms": 100,
  "approx": "3.1415926535897932384626433832795028841971693993752"
}
```

## FactorDB Integration

Query the persistent `crypto-lab` FactorDB knowledge layer directly from the CLI or Python:

```bash
# Look up an integer and display its ASCII factor tree
foxmath lookup 1000036000099 --tree

# Aggregate database stats and recently updated records
foxmath stats
foxmath recent --limit 10

# Submit newly discovered factors (HTTP Basic Auth)
foxmath submit 8051 83 --method fermat --user <user> --password <pass>

# Close the loop on factoring commands: check FactorDB first and/or submit discoveries
foxmath squfof 84923 --factordb --submit

# Explore the Research Graph API (`crypto-lab >= 0.32.0 / 0.33.0`)
foxmath graph --category workbench --level advanced
foxmath graph --node workbench:gnfs --level advanced
foxmath graph --from track:foundations --to record:RSA-155 --json
```

Python Research Graph client (typed responses, pure stdlib, zero impact on offline math functions):

```python
from foxmath import (
    FactorDbBadRequestError,
    FactorDbConnectionError,
    FactorDbNotFoundError,
    FactorDbResponseError,
    FactorDbTimeoutError,
    factordb_graph_catalog,
    factordb_graph_node,
    factordb_graph_path,
)

catalog = factordb_graph_catalog(category="workbench", level="advanced", limit=10)
node = factordb_graph_node("workbench:gnfs", level="advanced")
route = factordb_graph_path("track:foundations", "record:RSA-155", level="advanced")
```

Environment variables:
- `FOXMATH_FACTORDB_URL` — override the default endpoint (`https://abhrankan.duckdns.org/crypto-api/v1/factordb`)
- `FOXMATH_FACTORDB_USER` / `FOXMATH_FACTORDB_PASS` — Basic auth credentials for `submit` / `--submit`

## What's New in v0.23.0

- Typed Python client for `crypto-lab` `/v1/factordb/graph` (`factordb_graph`, `factordb_graph_catalog`, `factordb_graph_node`, `factordb_graph_path`, and `format_factordb_graph`)
- New `foxmath graph` CLI subcommand and `foxmath-graph` entry point supporting catalog, node, and path exploration (`--json` and human-readable views)
- Structured FactorDB exception hierarchy (`FactorDbBadRequestError`, `FactorDbNotFoundError`, `FactorDbTimeoutError`, `FactorDbConnectionError`, `FactorDbResponseError`) inheriting from `FactorDbError(RuntimeError)`
- Pure Python standard library (`dependencies = []`) with offline math APIs unchanged

## Why FoxMath?
Because math and cryptography are more fun when you can play with them instantly in the terminal — with the same reliability as [FoxPipe](https://github.com/foxhackerzdevs/FoxPipe) and [fox-vault](https://github.com/foxhackerzdevs/fox-vault).

**Simple. Practical. Reliable.**

## License
MIT © Abhrankan Chakrabarti

---

**Star if you find it useful!** Issues and PRs welcome.
