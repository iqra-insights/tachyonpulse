# EvidenceGraph weights experiment (my original work)
Question: does the top-ranked suspect change if the weights change?
Default weights: self_share 0.40, consistency 0.25, contrast 0.20, request_overlap 0.15
Data used: [synthetic stalls from SimulatedAdapter / other]

| Weight set | Weights | Top suspect | Confidence |
|---|---|---|---|
| default | 0.40/0.25/0.20/0.15 | [..] | [..] |
| set B | [..] | [..] | [..] |
| set C | [..] | [..] | [..] |

What I found: [honest result, even if "no change"]
What this does NOT show: weights are still not validated on real applications.
Tests I added: [file names]
