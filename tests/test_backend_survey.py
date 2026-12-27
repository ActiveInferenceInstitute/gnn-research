"""Synthetic fixtures for the non-scoring survey audit."""

import unittest

from scripts.audit_backend_survey import audit


def sample():
    identity = {"source": "a.md", "model_id": "a", "source_sha256": "a" * 64}
    energy = {
        "family": "categorical",
        "units": "nats",
        "vfe": [1.0],
        "complexity": [0.3],
        "expected_negative_log_likelihood": [0.7],
        "predictive_surprisal": [0.8],
        "posterior_kl_gap": [0.2],
        "posterior_entropy": [0.5],
        "efe_by_action": [[1, 0.6]],
        "risk": [[0.5, 0.4]],
        "ambiguity": [[0.5, 0.2]],
        "information_gain": [[0.1, 0.2]],
    }
    return {
        "schema": "gnn.backend_survey/v1",
        "run_id": "test",
        "frameworks": ["first", "second"],
        "model_count": 1,
        "counts": {"posterior": 1, "unsupported": 1},
        "rows": [
            dict(
                identity,
                framework="first",
                status="posterior",
                artifact_sha256="1" * 64,
                seconds=2.5,
                energy=energy,
                views={"state": {"steps": 1, "family": "categorical"}},
            ),
            dict(identity, framework="second", status="unsupported"),
        ],
    }


class SurveyTests(unittest.TestCase):
    def test_audit(self):
        result = audit(sample())
        self.assertEqual(result["posterior_median_seconds"], {"first": 2.5, "second": None})
        self.assertEqual(len(result["filter_checks"]), 1)

    def test_receipt_faults(self):
        for fault in ("missing", "repeat", "source", "unsupported", "count", "invalid"):
            data = sample()
            rows = data["rows"]
            if fault == "missing":
                rows.pop()
            if fault == "repeat":
                rows.append(rows[0])
            if fault == "source":
                rows[1]["source_sha256"] = "c" * 64
            if fault == "unsupported":
                rows[1]["energy"] = {}
            if fault == "count":
                data["counts"] = {}
            if fault == "invalid":
                rows[0]["seconds"] = float("nan")
            with self.subTest(fault=fault), self.assertRaises(ValueError):
                audit(data)

    def test_bad_decompositions(self):
        for name, value in (
            ("complexity", [1]),
            ("vfe", [False]),
            ("ambiguity", [[1, 2]]),
            ("risk", [[0.5]]),
            ("posterior_kl_gap", [-1]),
            ("vfe", []),
        ):
            data = sample()
            data["rows"][0]["energy"][name] = value
            with self.subTest(name=name), self.assertRaises(ValueError):
                audit(data)


def stan_sample():
    data = sample()
    data["frameworks"][0] = "stan"
    row = data["rows"][0]
    row.update(
        framework="stan",
        validation=dict.fromkeys(
            (
                "all_valid",
                "conditional_f_ok",
                "rhat_ok",
                "ebfmi_ok",
                "ess_bulk_ok",
                "ess_tail_ok",
                "no_depth_hits",
                "no_divergences",
            ),
            True,
        ),
        native={
            "stan_conditional_f": {
                "values": [1.4],
                "index": "observation",
                "convention": "cost (nats)",
            }
        },
        stan_fit=dict(
            num_a_est_parameters=4,
            log_marginal_mean=-1.4,
            rhat_max_A_est=1.002,
            conditional_f_quantiles={"q05": [1.2], "q95": [1.7]},
            diagnostics=dict(
                profile="diagnostic",
                chains=4,
                warmup_per_chain=800,
                draws_per_chain=1000,
                coordinates=4,
                sampling_seed=5,
                rhat_max=1.002,
                ess_bulk_min=945,
                ess_tail_min=453,
                ebfmi=[0.8, 0.89, 1.02, 1.08],
                divergences=0,
                depth_hits=0,
            ),
        ),
    )
    return data


class StanTests(unittest.TestCase):
    def test_separate_fitted_cost(self):
        record = audit(stan_sample())
        self.assertEqual(len(record["filter_checks"]), 1)
        self.assertEqual(record["stan_checks"][0]["conditional_sum_nats"], 1.4)
        self.assertEqual(record["stan_checks"][0]["draws"], 4000)
        self.assertEqual(audit(sample())["stan_checks"], [])

    def test_chain_refusals(self):
        for field, value in (
            ("chains", 1),
            ("ess_bulk_min", 399),
            ("ess_tail_min", float("inf")),
            ("rhat_max", 1.01),
            ("ebfmi", [1, 1, 1, 0.299]),
            ("coordinates", 3),
            ("depth_hits", 1),
            ("divergences", False),
        ):
            data = stan_sample()
            data["rows"][0]["stan_fit"]["diagnostics"][field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                audit(data)

    def test_cost_refusals(self):
        for field, value in (
            ("index", "iteration"),
            ("values", [1.3]),
            ("values", [1, 0.4]),
            ("convention", "bits"),
        ):
            data = stan_sample()
            data["rows"][0]["native"]["stan_conditional_f"][field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                audit(data)
        data = stan_sample()
        data["rows"][0]["stan_fit"]["conditional_f_quantiles"]["q05"] = [2.0]
        with self.assertRaises(ValueError):
            audit(data)

    def test_map_and_gaussian(self):
        data = stan_sample()
        row = data["rows"][0]
        fit = row["stan_fit"]
        row["views"]["state"]["family"] = "gaussian"
        del row["energy"]
        fit["diagnostics"]["coordinates"] = 1
        fit["obs_noise_scale_rhat"] = fit.pop("rhat_max_A_est")
        fit["log_lik_mean"] = fit.pop("log_marginal_mean")
        self.assertEqual(audit(data)["stan_checks"][0]["residual_nats"], 0)
        data = stan_sample()
        row = data["rows"][0]
        row["validation"] = dict(all_valid=True, conditional_f_ok=True, map_converged=True)
        row["stan_fit"] = dict(
            log_marginal_mean=-1.4, diagnostics=dict(profile="map", sampling_seed=5)
        )
        self.assertNotIn("draws", audit(data)["stan_checks"][0])
        row["stan_fit"]["diagnostics"]["chains"] = 4
        with self.assertRaises(ValueError):
            audit(data)
