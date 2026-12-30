"""Compare heuristic ranking weights using deterministic simulated evidence."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from backend.demo import demo_stalls
from forensics.evidence_graph import EvidenceGraph

SETS = {
    "default": (0.40, 0.25, 0.20, 0.15),
    "self_share_only": (1, 0, 0, 0),
    "contrast_and_requests": (0.1, 0.1, 0.4, 0.4),
}


def main():
    for scenario in ("blocking", "cpu", "json"):
        stalls = demo_stalls(scenario)
        print(f"\n== scenario: {scenario}")
        for name, w in SETS.items():
            res = EvidenceGraph(weights=w).analyze(stalls)
            top = [f"{s['function']} ({s['score']})" for s in res["suspects"][:3]]
            print(f"  {name:22s} weights={w}\n      top3: {', '.join(top)}")


if __name__ == "__main__":
    main()
