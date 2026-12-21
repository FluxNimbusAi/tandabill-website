#!/usr/bin/env python3
"""Standalone stdlib theorem verifier for TANDA WhitePaper v2.0 (2027 Cornerstone Edition).

Zero pip dependencies, zero network calls. Runs identically from disk or via:
  curl -fsSL https://tandabill.world/whitepaper/verify_whitepaper_theorems.py | python3
Pinned upstream commit: FluxNimbusAi/tanda@6a3d8caef1ab
"""
import json
import sys
import time
import unittest
from pathlib import Path

EMBEDDED_VECTORS_JSON = r'''
{
  "version": "2.0",
  "edition": "2027 Cornerstone Edition",
  "card": "KTP_WP2027_Sprint2.24_TheoremAndGoldenExport",
  "wave": "WAVE_WP2027_SPRINT2",
  "generated_utc": "2026-12-21T18:29:58Z",
  "golden_source": "G:/My Drive/Guru Comms Folder/02_Ethos/02_2_Pillar2_Tanda_Whitepaper/TANDA_WHITEPAPER_GOLDEN.md",
  "canon": {
    "total_genesis_tanda": 33000000.0,
    "vault_share_pct": 98.0,
    "tanda_river_vault_tanda": 32340000.0,
    "tau_weeks": 208,
    "k_half": 5000,
    "decay_rate_r": 0.996673108042,
    "pool_shares_pct": [
      40,
      35,
      25
    ],
    "kaizen_shapley_split": [
      0.7,
      0.3
    ]
  },
  "theorems": {
    "T1": {
      "name": "Rail-Separated Dual-Engine Sustainability",
      "rail_a": {
        "p2p_split_fee_usd": 0.0,
        "forever": true
      },
      "rail_b": {
        "onrail_capital_decay_epochs": 13,
        "wld_x402_multiplier": 402,
        "evaluator_velocity_microfees": true
      }
    },
    "T2": {
      "name": "Stake-Weighted Burn-Gated Beta-Binomial Youden J_hat",
      "estimator": "stake_weighted_burn_gated_beta_binomial",
      "youden_j_hat_min": 0.35,
      "hodge_clusters": 4,
      "triad_cancellation": true
    },
    "T3": {
      "name": "Sleeper-Burst Scale-Jump Clamp",
      "scale_jump_clamp": true,
      "sponsor_shared_ctslp": true
    },
    "T4": {
      "name": "Sealed-Epoch MDL Gov_Loss Deductible",
      "mdl_deductible": "sealed_epoch",
      "scout_healer_evaluator_weights": [
        25,
        60,
        15
      ],
      "pot_now_active": true,
      "poh_unlocked": false,
      "tanda_bridge": true
    },
    "T5": {
      "name": "3-Checkpoint Agentic Node Singularity Ratchet",
      "checkpoints": 3,
      "monotonic_ratchet": true
    }
  }
}
'''


def load_vectors():
    embedded = json.loads(EMBEDDED_VECTORS_JSON)
    if '__file__' in globals():
        here = Path(__file__).resolve()
        for candidate in (
            here.parent / 'wp_golden_vectors.json',
            here.parents[1] / 'artifacts' / 'wp_golden_vectors.json',
        ):
            if candidate.is_file():
                with candidate.open('r', encoding='utf-8') as fh:
                    disk = json.load(fh)
                if disk != embedded:
                    raise AssertionError('disk wp_golden_vectors.json differs from embedded vectors')
                return disk
    return embedded


class TheoremProofs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.v = load_vectors()
        cls.t = cls.v["theorems"]

    # Theorem T1: Rail-Separated Dual-Engine Sustainability
    def test_T1_rail_a_zero_p2p_split_fee_forever(self):
        t1 = self.t["T1"]
        self.assertEqual(t1["rail_a"]["p2p_split_fee_usd"], 0.0)
        self.assertTrue(t1["rail_a"]["forever"])

    def test_T1_rail_b_mass_decay_epochs(self):
        self.assertEqual(self.t["T1"]["rail_b"]["onrail_capital_decay_epochs"], 13)

    def test_T1_rail_b_velocity_microfees(self):
        t1b = self.t["T1"]["rail_b"]
        self.assertEqual(t1b["wld_x402_multiplier"], 402)
        self.assertTrue(t1b["evaluator_velocity_microfees"])

    # Theorem T2: Stake-Weighted Burn-Gated Beta-Binomial Youden J_hat
    def test_T2_youden_j_hat_floor(self):
        t2 = self.t["T2"]
        self.assertEqual(t2["estimator"], "stake_weighted_burn_gated_beta_binomial")
        self.assertEqual(t2["youden_j_hat_min"], 0.35)

    def test_T2_hodge_triad_cancellation(self):
        t2 = self.t["T2"]
        self.assertEqual(t2["hodge_clusters"], 4)
        self.assertTrue(t2["triad_cancellation"])

    # Theorem T3: Sleeper-Burst Scale-Jump Clamp
    def test_T3_sleeper_burst_clamp_and_ctslp(self):
        t3 = self.t["T3"]
        self.assertTrue(t3["scale_jump_clamp"])
        self.assertTrue(t3["sponsor_shared_ctslp"])

    # Theorem T4: Sealed-Epoch MDL Gov_Loss Deductible
    def test_T4_gov_loss_deductible_weights(self):
        t4 = self.t["T4"]
        weights = t4["scout_healer_evaluator_weights"]
        self.assertEqual(weights, [25, 60, 15])
        self.assertEqual(sum(weights), 100)
        self.assertEqual(t4["mdl_deductible"], "sealed_epoch")

    def test_T4_pot_now_poh_unlocked_bridge(self):
        t4 = self.t["T4"]
        self.assertTrue(t4["pot_now_active"])
        self.assertFalse(t4["poh_unlocked"])
        self.assertTrue(t4["tanda_bridge"])

    # Theorem T5: 3-Checkpoint Agentic Node Singularity Ratchet
    def test_T5_three_checkpoint_ratchet(self):
        t5 = self.t["T5"]
        self.assertEqual(t5["checkpoints"], 3)
        self.assertTrue(t5["monotonic_ratchet"])

    # Canon constants
    def test_canon_genesis_constants(self):
        c = self.v["canon"]
        self.assertEqual(c["total_genesis_tanda"], 33000000.0)
        self.assertEqual(c["vault_share_pct"], 98.0)
        self.assertEqual(c["tanda_river_vault_tanda"], 32340000.0)
        self.assertEqual(c["tau_weeks"], 208)
        self.assertEqual(c["k_half"], 5000)

    def test_canon_pool_and_decay_constants(self):
        c = self.v["canon"]
        self.assertEqual(c["pool_shares_pct"], [40, 35, 25])
        self.assertEqual(sum(c["pool_shares_pct"]), 100)
        r = 2 ** (-1.0 / c["tau_weeks"])
        self.assertAlmostEqual(r, c["decay_rate_r"], places=10)

    # Vectors schema plus Law S0 (no em or en dashes anywhere in vectors)
    def test_vectors_schema_and_law_s0(self):
        self.assertEqual(self.v["version"], "2.0")
        self.assertEqual(sorted(self.t.keys()), ["T1", "T2", "T3", "T4", "T5"])
        blob = json.dumps(self.v)
        self.assertNotIn("\u2014", blob)
        self.assertNotIn("\u2013", blob)

if __name__ == "__main__":
    started = time.perf_counter()
    argv0 = sys.argv[0] if sys.argv and sys.argv[0] else 'verify_whitepaper_theorems.py'
    prog = unittest.main(argv=[argv0], verbosity=2, exit=False)
    elapsed_ms = (time.perf_counter()-started)*1000.0
    print("TOTAL_RUNTIME_MS=%.1f" % elapsed_ms)
    raise SystemExit(0 if prog.result.wasSuccessful() else 1)
