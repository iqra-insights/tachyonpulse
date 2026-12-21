# Detection proof: hidden 50 ms blocking call
Date: [date]  Command: `python scripts\detection_proof.py`
Injected blockers: [n] x [50] ms   Stalls reported matching: [n]   Result line printed: [DETECTED / NOT RELIABLY DETECTED]
Top frame reported: [paste, e.g. workloads.py:blocking_sleep]
Scope (be honest): this proves the IN-PROCESS detector. The mentor's wording "without modifying the target code" needs external Tachyon attach: [done / pending / not possible on my machine, because ...]
