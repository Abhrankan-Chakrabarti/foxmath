"""Unit and CLI tests for Williams's p + 1 integer factorization."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import unittest

SRC_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src"))
SCRIPT = os.path.join(SRC_ROOT, "foxmath", "foxmath.py")
if SRC_ROOT not in sys.path:
    sys.path.insert(0, SRC_ROOT)

import foxmath  # noqa: E402
from foxmath.foxmath import _lucas_v  # noqa: E402


class TestWilliamsPP1(unittest.TestCase):
    def test_lucas_v_matches_recurrence_and_composition(self):
        n = 1000003
        for v in (3, 5, 11):
            v0, v1 = 2 % n, v % n
            seq = [v0, v1]
            for _ in range(2, 26):
                seq.append((v * seq[-1] - seq[-2]) % n)
            for k, expected in enumerate(seq):
                self.assertEqual(_lucas_v(k, v, n), expected, f"k={k}, v={v}")
            # Composition identity: V_{a*b}(v) == V_a(V_b(v)) mod n
            self.assertEqual(_lucas_v(15, v, n), _lucas_v(3, _lucas_v(5, v, n), n))

    def test_factors_small_and_medium_pp1_smooth_composites(self):
        res_91 = foxmath.williams_pp1(91, b1=20)
        self.assertTrue(res_91["success"])
        self.assertIn(res_91["factor"], (7, 13))
        self.assertEqual(res_91["factor"] * res_91["cofactor"], 91)

        # p = 2^5 * 3^2 * 5 * 7 - 1 = 10079 (prime), q = 10007 (prime)
        # p + 1 = 10080 = 2^5 * 3^2 * 5 * 7 is 32-powersmooth (max prime power is 2^5 = 32).
        n = 10079 * 10007
        res = foxmath.williams_pp1(n, b1=32, p_seed=3, max_seeds=10)
        self.assertTrue(res["success"])
        self.assertEqual(res["factor"], 10007)
        self.assertEqual(res["cofactor"], 10079)
        self.assertEqual(res["factor"] * res["cofactor"], n)
        self.assertIsNotNone(res["p_plus_1_expression"])

    def test_even_prime_discriminant_and_validation(self):
        res_even = foxmath.williams_pp1(42)
        self.assertTrue(res_even["success"])
        self.assertEqual(res_even["stage"], 0)
        self.assertEqual(res_even["factor"], 2)

        res_prime = foxmath.williams_pp1(97, b1=100)
        self.assertFalse(res_prime["success"])
        self.assertIsNone(res_prime["factor"])
        self.assertIn("prime", res_prime["message"])

        # For P=3, P^2 - 4 = 5 shares factor 5 with 55 = 5 * 11
        res_disc = foxmath.williams_pp1(55, b1=20, p_seed=3, max_seeds=1)
        self.assertTrue(res_disc["success"])
        self.assertEqual(res_disc["stage"], 0)
        self.assertEqual(res_disc["factor"], 5)

        for kwargs in (
            {"n": 1},
            {"n": 91, "b1": 1},
            {"n": 91, "p_seed": 2},
            {"n": 91, "max_seeds": 0},
            {"n": 91, "b1": True},
        ):
            with self.assertRaises(ValueError):
                foxmath.williams_pp1(**kwargs)

        with self.assertRaises(TypeError):
            foxmath.williams_pp1(True)

    def test_cli_pp1_text_and_json(self):
        proc_text = subprocess.run(
            [sys.executable, SCRIPT, "pp1", "91", "--b1", "20"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            stdin=subprocess.DEVNULL,
            timeout=15,
        )
        self.assertEqual(proc_text.returncode, 0, proc_text.stderr)
        self.assertIn("Factor found:", proc_text.stdout)
        self.assertIn("p + 1:", proc_text.stdout)

        n = 10079 * 10007
        proc_json = subprocess.run(
            [sys.executable, SCRIPT, "pp1", str(n), "--b1", "32", "--json"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            stdin=subprocess.DEVNULL,
            timeout=15,
        )
        self.assertEqual(proc_json.returncode, 0, proc_json.stderr)
        data = json.loads(proc_json.stdout)
        self.assertEqual(data["command"], "pp1")
        self.assertTrue(data["success"])
        self.assertEqual(data["factor"] * data["cofactor"], n)


if __name__ == "__main__":
    unittest.main()
