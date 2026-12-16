"""Declared provenance and hidden common causes in a two-party audit."""

from dataclasses import asdict, dataclass, replace
from gnn_research.runtime import digest, rng

SPEC = dict(
    question="When can a graph of declared inputs distinguish reproduction from a copied answer?",
    finding="False acceptance of dependent expectations under an incomplete chain of custody",
    limitation="Synthetic dependency graphs contain a hidden common cause. No local digest authenticates an undeclared input.",
    unit="incorrect decisions per audit",
    baseline="pinned",
    proposal="ancestry",
    direction="min",
    development="declared",
    heldout="concealed",
    roles={},
    parameters=dict(correct_probability=0.86, unbiased_recheck=0.93, common_probability=0.6),
)


@dataclass(frozen=True)
class Node:
    name: str
    producer: str
    revision: str
    tree: str
    command: str
    inputs: tuple
    answer: int
    receipt: str


def issue(name, actor, parents, value):
    return Node(
        name,
        actor,
        digest([actor, "revision"]),
        digest([actor, "tree"]),
        "check " + name,
        tuple((p.name, digest(asdict(p))) for p in parents),
        value,
        digest([name, value]),
    )


def pinned(node):
    return (
        node.revision == digest([node.producer, "revision"])
        and node.tree == digest([node.producer, "tree"])
        and node.command == "check " + node.name
        and node.receipt == digest([node.name, node.answer])
    )


def lineage(graph, root):
    seen = set()

    def walk(key, stack):
        if key in stack or key not in graph:
            raise ValueError("cyclic or incomplete ancestry")
        node = graph[key]
        if key != node.name or not pinned(node):
            raise ValueError("incorrect pin")
        if key not in seen:
            for parent, h in node.inputs:
                walk(parent, stack | {key})
                if h != digest(asdict(graph[parent])):
                    raise ValueError("parent content changed")
            seen.add(key)

    walk(root, set())
    return seen


def decide(graph):
    a, b = graph["result"], graph["expectation"]
    same = a.answer == b.answer
    pins = same and a.producer != b.producer and pinned(a) and pinned(b)
    try:
        left, right = lineage(graph, a.name), lineage(graph, b.name)
        roots = all(
            any(
                k not in {"design", a.name, b.name}
                and len(graph[k].inputs) == 1
                and graph[k].inputs[0][0] == "design"
                for k in branch
            )
            for branch in (left, right)
        )
        independent = roots and not (left & right - {"design"})
    except ValueError:
        independent = False
    return dict(agreement=same, pinned=pins, ancestry=pins and independent)


def construct(mode, answer, other):
    common = issue("design", "public", (), 0)
    x = issue("calculation", "method-a", (common,), answer)
    y = issue("checkdata", "method-b", (common,), other)
    a = issue("result", "producer", (x,), answer)
    if mode in ("shared", "concealed", "circular"):
        other = answer
        y = issue("checkdata", "method-b", (common,), other)
    b = issue("expectation", "evaluator", ({"shared": x, "circular": a}.get(mode, y),), other)
    if mode == "pin":
        b = replace(b, tree=digest(["obsolete"]))
    if mode == "tamper":
        y = replace(y, answer=1 - y.answer)
    graph = {n.name: n for n in (common, x, y, a, b)}
    if mode == "missing":
        del graph["checkdata"]
    return graph


def world(seed, scenario):
    if scenario not in (SPEC["development"], SPEC["heldout"]):
        raise ValueError(scenario)
    params = SPEC["parameters"]
    group = rng(seed, "group").random()
    if group < params["common_probability"]:
        mode = rng(seed, "dependence").choice(["shared", "circular"])
        if scenario == SPEC["heldout"] and rng(seed, "conceal").random() < 0.75:
            mode = "concealed"
    else:
        mode = rng(seed, "failures").choice(["clean"] * 5 + ["pin", "tamper", "missing"])
    truth = rng(seed, "value").randrange(2)
    result = truth ^ int(rng(seed, "a").random() >= params["correct_probability"])
    other = truth ^ int(rng(seed, "b").random() >= params["unbiased_recheck"])
    graph = construct(mode, result, other)
    actions = decide(graph)
    eligible = mode == "clean" and result == other
    return dict(
        scores={k: int(v != eligible) for k, v in actions.items()},
        recovery=dict(
            false_accept=int(actions["ancestry"] and not eligible),
            concealed=int(mode == "concealed"),
            wrong_agreement=int(actions["agreement"] and result != truth),
            eligible=int(eligible),
        ),
        public=dict(nodes={k: asdict(n) for k, n in graph.items()}, decisions=actions),
        truth=dict(mode=mode, value=truth, eligible=eligible),
    )


def microcase():
    clean = construct("clean", 1, 1)
    shared = construct("shared", 1, 1)
    hidden = construct("concealed", 1, 0)
    return dict(
        observable_collision=int(clean == hidden),
        disclosed_acceptance=int(decide(shared)["ancestry"]),
        mistaken_pin_acceptance=int(decide(shared)["pinned"]),
    )
