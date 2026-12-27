"""Stage a literal GNN and exact oracle for the binary passive control only.

Run on an existing public models/reference.gnn.md. Accept one fixed equation
set without evaluating model text. Derived simulations may have different
observations from the specified two-reading control.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
from pathlib import Path

SHAPES = """s[2,type=float]
o[2,type=int]
u[1,type=int]
A[2,2,type=float]
B[2,2,1,type=float]
C[2,type=float]
D[2,type=float]
t[1,type=int]"""

EQUATIONS = """D = [prior_yes,1-prior_yes]
A[0,:] = [emission_yes,emission_no]
A[1,:] = 1 - A[0,:]
B[0,:,0] = [stay_yes,enter_yes]
B[1,:,0] = 1 - B[0,:,0]
C = log([0.5,0.5])
q0 = normalize(A[0,:] * D)
predicted = B[:,:,0] @ q0
q1 = normalize(A[1,:] * predicted)"""

REQUIRED = {
    "GNNSection": "ActInfPOMDP",
    "GNNVersionAndFlags": "GNN v1",
    "StateSpaceBlock": SHAPES,
    "Connections": "D>s\ns-A\nA-o\ns-B\nu>B",
    "Equations": EQUATIONS,
    "Time": "Dynamic\nDiscreteTime\nModelTimeHorizon=2",
}
KEYS = {"prior_yes", "emission_yes", "emission_no", "stay_yes", "enter_yes"}


def parameters(text: str) -> dict[str, float]:
    sections = {}
    for part in re.split(r"(?m)^## ", text)[1:]:
        name, _, block = part.partition("\n")
        if name in sections:
            raise ValueError(f"Duplicate section {name}")
        sections[name] = block.strip()
    if sections.keys() - {
        "ModelName",
        "ModelAnnotation",
        "ActInfOntologyAnnotation",
        "Footer",
    } != REQUIRED.keys() | {"InitialParameterization"}:
        raise ValueError("Unexpected binary control sections")
    for key, expected in REQUIRED.items():
        if sections[key] != expected:
            raise ValueError(f"Unsupported binary control {key}")
    values = {}
    for line in sections["InitialParameterization"].splitlines():
        name, _, token = line.partition("=")
        if name in values or name not in KEYS or not re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", token):
            raise ValueError("Expected one decimal literal per named probability")
        p = float(token)
        if not 0 <= p <= 1:
            raise ValueError("Probability outside the unit interval")
        values[name] = p
    if values.keys() != KEYS:
        raise ValueError("Missing probability")
    return values


def distribution(p: float) -> tuple[float, float]:
    return p, 1 - p


def project(raw: bytes) -> tuple[bytes, dict]:
    p = parameters(raw.decode("utf-8"))
    a = (p["emission_yes"], p["emission_no"])
    b = (p["stay_yes"], p["enter_yes"])
    prior = distribution(p["prior_yes"])
    # Enumerate the four latent paths for the specified observations (0, 1).
    first = [prior[i] * a[i] for i in range(2)]
    joint = [[first[i] * distribution(b[i])[j] * (1 - a[j]) for j in range(2)] for i in range(2)]
    z0 = math.fsum(first)
    z = math.fsum(map(math.fsum, joint))
    if z <= 0:
        raise ValueError("The declared observations have zero probability")
    q0 = [x / z0 for x in first]
    smooth = [math.fsum(row) / z for row in joint]
    q1 = [math.fsum(col) / z for col in zip(*joint, strict=True)]
    sha = hashlib.sha256(raw).hexdigest()
    likelihood = (a, (1 - a[0], 1 - a[1]))
    transitions = (((b[0],), (b[1],)), ((1 - b[0],), (1 - b[1],)))
    costs = [-math.log(z0), -math.log(z / z0)]
    # Use GNN's braces for the outer tensor and keep the action dimension.
    model = f"""# Passive binary control

## GNNSection
ActInfPOMDP

## GNNVersionAndFlags
GNN v1

## ModelName
Passive binary control {sha[:12]}

## ModelAnnotation
Synthetic instrument with a single passive action. Source SHA256 {sha}.
The reference episode observes zero then one. Other simulations can differ.

## StateSpaceBlock
{SHAPES}

## Connections
{REQUIRED["Connections"]}

## InitialParameterization
A={{{likelihood[0]}, {likelihood[1]}}}
B={{{transitions[0]}, {transitions[1]}}}
C={{{(math.log(0.5), math.log(0.5))}}}
D={{{prior}}}

## Time
{REQUIRED["Time"]}

## ActInfOntologyAnnotation
s=HiddenState
o=Observation
u=Action
A=LikelihoodMatrix
B=TransitionMatrix
C=LogPreferenceVector
D=PriorOverHiddenStates
t=Time

## ModelParameters
num_hidden_states: 2
num_obs: 2
num_actions: 1
num_timesteps: 2
b_tensor_order: next_state_previous_state_action
simulation_params: {{"thrml":{{"observations":[0,1],"transition_actions":[0]}}}}
""".encode()
    return model, {
        "schema": "gnn-research.passive-control/v1",
        "source_sha256": sha,
        "derived_sha256": hashlib.sha256(model).hexdigest(),
        "parameters": p,
        "observations": [0, 1],
        "transition_actions": [0],
        "filtering": [q0, q1],
        "smoothing": [smooth, q1],
        "predictive_surprisal_nats": costs,
        "negative_log_evidence_nats": -math.log(z),
    }


def stage(source: Path, destination: Path) -> None:
    model, receipt = project(source.read_bytes())
    destination.mkdir(parents=True, exist_ok=False)
    (destination / "model.md").write_bytes(model)
    (destination / "oracle.json").write_text(json.dumps(receipt, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    stage(args.source, args.destination)
