"""Module 5: EvidenceGraph - explainable ranking of suspected bottlenecks.

Inputs : stall events (with stack evidence), request log, optional extra stack samples,
         optional baseline (normal-period) samples.
Output : ranked suspects, each with score parts, confidence label and plain-English reasons,
         plus a node/edge graph and explicit limitations.

Score (0..1) = 0.40*self_share + 0.25*consistency + 0.20*contrast + 0.15*request_overlap
  self_share      duration-weighted share of stall samples where the function is the LEAF
  consistency     fraction of stalls in which the function appears in >=50% of samples
  contrast        how much more often it appears during stalls than in baseline samples
  request_overlap fraction of slow requests overlapping a stall where it appears

IMPORTANT: this is correlation, NOT proof of causation.
"""
from dataclasses import dataclass, field
import math
from forensics.stall_detector import StallEvent
from profiler.models import StackSample

DEFAULT_IGNORE = ("main", "uvicorn", "asyncio", "<module>", "run_forever", "_run_once",
                  "run_until_complete", "select", "threading.py", "runners.py", "base_events.py",
                  "routing.py", "_tasks.py", "applications.py")

LIMITATIONS = [
    "Correlation is not causation: a function present during stalls may be a victim, not the cause.",
    "Sampling can miss short-lived functions; low sample counts give unstable rankings.",
    "Only stalls above the configured threshold are analysed.",
    "Request overlap uses wall-clock timestamps; clock skew can mis-assign requests.",
    "Scores are heuristic weights, not calibrated probabilities.",
]


@dataclass
class Suspect:
    function: str
    score: float
    confidence: str
    stalls_seen: int
    parts: dict
    reasons: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {"function": self.function, "score": round(self.score, 3),
                "confidence": self.confidence, "stalls_seen": self.stalls_seen,
                "score_parts": {k: round(v, 3) for k, v in self.parts.items()},
                "reasons": self.reasons}


def _ignored(fn: str, ignore) -> bool:
    return any(tok in fn for tok in ignore)


class EvidenceGraph:
    def __init__(self, ignore=DEFAULT_IGNORE, slow_request_ms: float = 20.0,
                 weights=(0.40, 0.25, 0.20, 0.15)):
        """Weights: self-share, consistency, contrast and request overlap."""
        try:
            w = tuple(float(x) for x in weights)
        except (TypeError, ValueError) as exc:
            raise ValueError("weights must be four finite non-negative numbers") from exc
        if len(w) != 4 or any(not math.isfinite(x) or x < 0 for x in w) or not any(w):
            raise ValueError("weights must be four finite non-negative numbers, not all zero")
        scaled = tuple(x / max(w) for x in w)
        self.w = tuple(x / sum(scaled) for x in scaled)
        self.ignore, self.slow_request_ms = ignore, slow_request_ms

    def analyze(self, stalls: list[StallEvent], requests: list[dict] | None = None,
                extra_samples: list[StackSample] | None = None,
                baseline_samples: list[StackSample] | None = None) -> dict:
        requests = requests or []
        total_ms = sum(s.duration_ms for s in stalls)
        base_presence = self._presence(baseline_samples or [])
        slow = [r for r in requests if r["latency_ms"] >= self.slow_request_ms]

        per_fn: dict[str, dict] = {}
        for idx, st in enumerate(stalls):
            samples = list(st.stacks) + [s for s in (extra_samples or [])
                                         if st.start_ts <= s.ts <= st.end_ts]
            if not samples:
                continue
            n = len(samples)
            presence: dict[str, int] = {}
            leaf: dict[str, int] = {}
            for s in samples:
                frames = [f for f in s.frames if not _ignored(f, self.ignore)]
                for fn in set(frames):
                    presence[fn] = presence.get(fn, 0) + 1
                if frames:
                    leaf[frames[-1]] = leaf.get(frames[-1], 0) + 1
            overlapping = [r for r in slow if r["ts"] <= st.end_ts and r["ts"] + r["latency_ms"] / 1000 >= st.start_ts]
            for fn, c in presence.items():
                d = per_fn.setdefault(fn, {"stalls": set(), "self_ms": 0.0, "samples": 0,
                                           "pres_sum": 0.0, "req": set(), "paths": set()})
                p = c / n
                d["samples"] += c
                d["pres_sum"] += p
                d["self_ms"] += st.duration_ms * (leaf.get(fn, 0) / n)
                if p >= 0.5:
                    d["stalls"].add(idx)
                    for r in overlapping:
                        d["req"].add((r["ts"], r["path"]))
                        d["paths"].add(r["path"])

        n_stalls = len(stalls) or 1
        suspects = []
        for fn, d in per_fn.items():
            self_share = d["self_ms"] / (total_ms or 1.0)
            consistency = len(d["stalls"]) / n_stalls
            mean_pres = d["pres_sum"] / n_stalls
            contrast = max(0.0, mean_pres - base_presence.get(fn, 0.0))
            req_ratio = (len(d["req"]) / len(slow)) if slow else 0.0
            score = (self.w[0] * self_share + self.w[1] * consistency
                     + self.w[2] * contrast + self.w[3] * req_ratio)
            conf = self._confidence(len(stalls), d["samples"], consistency)
            reasons = [
                f"Leaf (executing) function for ~{self_share:.0%} of total stalled time.",
                f"Present in >=50% of samples in {len(d['stalls'])} of {len(stalls)} stalls.",
            ]
            if baseline_samples:
                reasons.append(f"Seen {mean_pres:.0%} of the time during stalls vs "
                               f"{base_presence.get(fn, 0.0):.0%} in baseline.")
            if d["paths"]:
                reasons.append("Overlaps slow requests on: " + ", ".join(sorted(d["paths"])) + ".")
            reasons.append(f"Confidence '{conf}' based on {len(stalls)} stalls / {d['samples']} samples.")
            suspects.append(Suspect(fn, score, conf, len(d["stalls"]),
                                    {"self_share": self_share, "consistency": consistency,
                                     "contrast": contrast, "request_overlap": req_ratio}, reasons))
        suspects.sort(key=lambda s: (-s.score, s.function))
        return {"stall_count": len(stalls), "total_stalled_ms": round(total_ms, 1),
                "suspects": [s.to_dict() for s in suspects],
                "graph": self._graph(stalls, suspects[:5]),
                "limitations": LIMITATIONS}

    @staticmethod
    def _presence(samples: list[StackSample]) -> dict[str, float]:
        if not samples:
            return {}
        c: dict[str, int] = {}
        for s in samples:
            for fn in set(s.frames):
                c[fn] = c.get(fn, 0) + 1
        return {fn: v / len(samples) for fn, v in c.items()}

    @staticmethod
    def _confidence(n_stalls: int, n_samples: int, consistency: float) -> str:
        if n_stalls >= 5 and n_samples >= 50 and consistency >= 0.8:
            return "high"
        if n_stalls >= 3 and n_samples >= 20:
            return "medium"
        return "low"

    @staticmethod
    def _graph(stalls, top: list[Suspect]) -> dict:
        nodes = [{"id": f"stall-{i}", "type": "stall", "duration_ms": round(s.duration_ms, 1)}
                 for i, s in enumerate(stalls)]
        nodes += [{"id": f"fn:{s.function}", "type": "function", "score": round(s.score, 3)} for s in top]
        edges = []
        for s in top:
            for i, st in enumerate(stalls):
                if any(s.function == f for smp in st.stacks for f in smp.frames):
                    edges.append({"from": f"fn:{s.function}", "to": f"stall-{i}", "relation": "present_during"})
        return {"nodes": nodes, "edges": edges}
