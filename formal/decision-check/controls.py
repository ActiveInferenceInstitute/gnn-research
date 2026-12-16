"""Small hand-constructed ledgers checked by the study evaluators, with no random drawing."""

from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from math import isclose
import json
import sys


def load(repo, key):
    path = repo / "studies" / key
    spec = spec_from_file_location("boundary_" + key, path / "validation.py")
    module = module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module, json.loads((path / "design.json").read_bytes())["parameters"]


def checks(repo):
    sys.path[:0] = [str(repo / "vendor"), str(repo)]
    first, p = load(repo, "primary")
    second, q = load(repo, "second")
    output = {"primary": {}, "second": {}}

    def expect(which, name, measured, target):
        if name in output[which] or not isclose(
            measured, target, rel_tol=1e-12, abs_tol=1e-12
        ):
            raise ValueError((repo.name, which, name, measured, target))
        output[which][name] = target

    if repo.name == "gnn-domain-ants":

        def backlog(cap, selected):
            case = dict(active_capacity=[cap], reserve_capacity=[1])
            return first.score(
                dict(conditions=[case], task_demand=[1]),
                dict(reserve_assignment=[[selected]]),
                p,
            )["score"]

        # At saturation, moving capacity even to the busier queue may only add a charge.
        expect("primary", "saturation", backlog([0, 1], 1) - backlog([0, 1], 0), 0.18)
        expect("primary", "relief", backlog([1, 1], 0) - backlog([1, 1], 1), 0.82)

        def route(right, party):
            return second.score(
                dict(route_yield=[(0.8, right)]),
                dict(forager_allocation=[[5 - party, party]]),
                q,
            )["score"]

        expect("second", "move_two", route(0.3, 3) - route(0.3, 1), 1)
        expect("second", "equal_yields", route(0.8, 3) - route(0.8, 1), 0)

    elif repo.name == "gnn-domain-astronomy":

        def star(label, observe):
            d = dict(
                labels=[label, 0], exposures=[0 if observe else -1], posteriors=[0.5, 0]
            )
            return first.score(dict(classes=[1, 0]), d, p)["score"]

        abstain = star(None, False)

        def change(a):
            return a * star(1, True) + (1 - a) * star(0, True) - abstain

        expect("primary", "break_even", change(0.785), 0)
        expect("primary", "above_boundary", change(0.795), -0.01)
        field = dict(objects=[(int(i < 3), 0, 0) for i in range(10)])
        low, high = [second.score(field, dict(prevalence=t), q) for t in (0.2, 0.3)]
        expect("second", "population_worse", high["score"] - low["score"], 0.006)
        expect("second", "field_better", high["recovery"] - low["recovery"], -0.1)

    elif repo.name == "gnn-domain-bees":

        def success(quorum, site):
            case = dict(routes=[2, 5], quorum=quorum)
            world = dict(hesitation=[0] * 4, conditions=[case], site_quality=[0, 1])
            return first.score(world, dict(dispatch_site=[site]), p)["score"]

        expect("primary", "new_quorum", success(3, 1) - success(5, 1), 1)
        expect("primary", "wrong_dispatch", success(3, 0) - success(5, 0), 0)

        def patch(a, b, x):
            return second.score(
                dict(patch_reward=[(a, b)], turnover=0), dict(forager_share=[x]), q
            )["score"]

        expect(
            "second", "rich_first", patch(0.83, 0.33, 0.25) - patch(0.83, 0.33, 0.75), 2
        )
        expect(
            "second",
            "rich_second",
            patch(0.33, 0.83, 0.25) - patch(0.33, 0.83, 0.75),
            -2,
        )

    elif repo.name == "gnn-domain-case-law":
        records = [dict(published=1, name=str(i), relevant=(i == 0)) for i in range(3)]

        def reads(n):
            return first.score(
                dict(records=records), dict(reads=[str(i) for i in range(n)]), p
            )

        expect("primary", "same_utility", reads(3)["score"] - reads(0)["score"], 0)
        expect(
            "primary", "miss_reduction", reads(0)["recovery"] - reads(3)["recovery"], 1
        )
        expect("primary", "gain", reads(2)["score"] - reads(0)["score"], 1)

        def penalty(day, released, successor):
            rules = [dict(key=f"S0R{i}", published=i * 9, series=0) for i in range(2)]
            edge = dict(
                previous="S0R0", successor="S0R1", effective=day, released=released
            )
            return second.score(
                dict(scope=0, rules=rules, notices=[edge]),
                dict(selected=f"S0R{successor}"),
                q,
            )["score"]

        expect("second", "effective_at_cutoff", penalty(10, 9, 1), 2)
        expect("second", "effective_before", penalty(9, 9, 1), 0)
        expect("second", "withheld_successor", penalty(9, 11, 0) - penalty(9, 11, 1), 2)

    elif repo.name == "gnn-domain-causal-discovery":

        def risk(probability, key):
            d = dict(probability=probability, predict_fork=probability >= 0.5)
            return sum(
                m * first.score(dict(fork=i), d, p)[key]
                for i, m in enumerate((0.3, 0.7))
            )

        expect(
            "primary",
            "equal_classification",
            risk(0.9, "score") - risk(0.7, "score"),
            0,
        )
        expect(
            "primary",
            "excess_brier",
            risk(0.9, "recovery") - risk(0.7, "recovery"),
            0.04,
        )
        n = q["per_arm"]
        for gap in (44, 45, 46):
            rows = [[z, int(i < z * gap), z] for z in (0, 1) for i in range(n)]
            estimate, fallback = second._estimate(rows, q["min_first_stage"])
            expect("second", f"fallback_{gap}", int(fallback), int(gap < 45))
            loss = second.score(dict(effect=0.2), dict(estimate=estimate), q)
            expect(
                "second",
                f"squared_error_{gap}",
                loss["score"],
                0.04 if gap < 45 else 0.64,
            )
        expect(
            "second",
            "unclipped_improvement",
            second.score(dict(effect=0.2), dict(estimate=0.3), q)["score"] - 0.04,
            -0.03,
        )

    elif repo.name == "gnn-domain-music":

        def music(period):
            return first.score(
                dict(conditions=[dict(beat_period=[500, 500, 500])]),
                dict(period_forecast=[period]),
                p,
            )

        result = music([490, 510])
        expect("primary", "opposed_bias", result["bias"], 0)
        expect("primary", "absolute_loss", result["score"], 10)
        expect(
            "primary",
            "midpoint_tie",
            music([490] * 2)["score"] - music([510] * 2)["score"],
            0,
        )

        def hit(key):
            return second.score(dict(tonal_center=[0]), dict(key_estimate=[key]), q)

        expect("second", "same_miss", hit(11)["score"] - hit(6)["score"], 0)
        expect(
            "second",
            "different_distance",
            hit(6)["semitones"] - hit(11)["semitones"],
            5,
        )
        expect("second", "correct_label", hit(0)["score"], 0)

    elif repo.name == "gnn-domain-proof-repair":

        def utility(probe, accepted):
            world = dict(
                checks={"t": dict(scope=1, accepted=accepted)},
                scope=1,
                probes={"p": True},
            )
            trace = ([("probe", "p")] if probe else []) + [("check", "t")]
            d = dict(
                trace=trace, work=2 + int(probe), verified="t" if accepted else None
            )
            return first.score(world, d, p)["score"]

        expect(
            "primary", "extra_probe", utility(True, True) - utility(False, True), -0.12
        )
        expect("primary", "failed_check", utility(False, False), -0.24)

        def cost(nodes):
            return second.score(
                dict(imports=[[], [0], []], incompatible=[0]), dict(checks=nodes), q
            )["score"]

        expect("second", "check_descendant", cost([0, 1]) - cost([0]), (0.32 - 2) / 3)
        expect("second", "check_healthy", cost([0, 1, 2]) - cost([0, 1]), 0.32 / 3)

    elif repo.name == "gnn-domain-replication-design":

        def choice(sign, audited, deploy, fee):
            d = dict(
                source="stop",
                audited=audited,
                deploy=deploy,
                fee=fee * audited,
                probability=0.5,
            )
            return first.score(dict(effect=sign), d, p | dict(audit_price=fee))["score"]

        def oracle(fee):
            return (choice(1, True, True, fee) + choice(-1, True, False, fee)) / 2

        expect("primary", "oracle_break_even", oracle(0.3), 0)
        expect("primary", "oracle_gain", oracle(0.29), 0.01)
        expect(
            "primary",
            "fixed_decision",
            choice(1, True, True, 0.005) - choice(1, False, True, 0.005),
            -0.005,
        )

        def absence(sign, neg):
            return sum(second._law(q | dict(publish_negative=neg), sign, 0)[2:])

        expect("second", "selective", absence(-1, 0.3) - absence(1, 0.3), 0.264)
        expect("second", "ignorable", absence(-1, 0.9) - absence(1, 0.9), 0)

    elif repo.name == "gnn-domain-supply-chains":

        def cost(high, order, buy):
            d = dict(order_time=5, purchase=4 if buy else None, quantity=order)
            return first.score(dict(regimes=[high]), d, p)["score"]

        blind = min((cost(1, n, False) + cost(0, n, False)) / 2 for n in (4, 14))

        def reading(a):
            return (
                a * (cost(0, 4, True) + cost(1, 14, True))
                + (1 - a) * (cost(0, 14, True) + cost(1, 4, True))
            ) / 2

        expect("primary", "terminal_break_even", reading(0.64) - blind, 0)
        expect("primary", "terminal_gain", reading(0.65) - blind, -0.25)

        def shelf(n):
            return second.score(dict(demand=[[1, 0, False]]), dict(orders=[[n, 0]]), q)

        expect("second", "less_unmet", shelf(3)["recovery"] - shelf(0)["recovery"], -1)
        expect("second", "more_waste", shelf(3)["discarded"] - shelf(0)["discarded"], 2)
        expect("second", "higher_cost", shelf(3)["score"] - shelf(0)["score"], 1.8)

    elif repo.name == "gnn-domain-transit":

        def stop(through, hold):
            event = dict(transfer=1, ready=15, gap=120, through=through)
            return first.score(dict(events=[event]), dict(holds=[hold]), p)["score"]

        expect("primary", "cheap_hold", stop(2, 35) - stop(2, 0), -15)
        expect("primary", "costly_hold", stop(3, 35) - stop(3, 0), 20)

        def corridor(trip, hold):
            return second.score(
                dict(segment_times=[[trip]]),
                dict(holds=[[hold]]),
                q | dict(stops=1, buses=1, dwell_per_rider=0),
            )

        earlier, later = corridor(325, 0), corridor(325, 10)
        expect("second", "better_spacing", later["platform"] - earlier["platform"], -6)
        expect("second", "worse_total", later["score"] - earlier["score"], 44)
        expect("second", "clipped", corridor(550, 0)["platform"], 0.06 * 360 * 360 / 2)
    if any(len(items) < 2 for items in output.values()):
        raise ValueError("missing controls for " + repo.name)
    return output


if __name__ == "__main__":
    print(
        json.dumps(checks(Path(sys.argv[1]).resolve()), allow_nan=False, sort_keys=True)
    )
