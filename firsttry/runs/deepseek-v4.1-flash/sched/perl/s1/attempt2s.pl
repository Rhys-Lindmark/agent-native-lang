The issue: `BOOST` with negative `d` decreases priority, so the element may need to sift up (not down) — wait, no: decreasing priority means it should move DOWN the max-heap. But also the seq change to a larger value (worse for ties) can push it down too. Increasing priority: sift up. Decreasing priority: sift down. That part is correct.

But there's a subtle bug: when `d` is negative but small, priority might still make it need to go up relative to tie-breaking? No — decreasing priority can only make it worse or equal. If priority stays same (d=0), the seq changed to larger (worse for ties), so it should sift down. My code does sift_down for d<0, but for d==0 it does sift_up — wrong. Actually with d=0, seq becomes larger (worse), so it should sift down.

Wait, but for d==0 the priority is unchanged but seq is worse — must sift down. For d>0, priority better but seq worse — could go either way, need to check both directions. Safest: always sift_up then sift_down (or check both). Let me just do: after updating, sift_up, then sift_down — but one call may not be enough if it needs to go the other way.

Actually the robust fix: since we changed the element, do sift_up first (in case it improved), then sift_down (in case it worsened). But if we sift_up and it moves, then sift_down from new position — that works because sift_up only moves it up if better than parent; if it's worse than children it won't move up, then sift_down handles it. Let me just call sift_up then sift_down unconditionally.

Let me check the example: BOOST b 0 — b has prio 9, seq 1; c has prio 9, seq 2. After boost b 0: prio 9, seq new (say 3). Now c (prio 9, seq 2) beats b (prio 9, seq 3). So RUN should give c. Expected output: RUN gives c, then RUN gives b. ✓

With my original code: d=0, sift_up called. b is at some position; sift_up compares with parent — if b is worse than parent, no move. But if b is better than parent (higher prio), it moves up — but that's wrong because we want it to potentially go down. So bug confirmed. Fix: do both sift_up and sift_down.

Actually cleanest: sift_up then sift_down. Let me verify order works: if element became better, sift_up moves it up correctly. Then sift_down from new position: it's already in valid position relative to children (since it was moved up, children below are worse). sift_down won't move it. Good. If element became worse, sift_up does nothing (worse than parent), sift_down moves it down. Good.

Let me also double check the `better` function and heap logic — looks fine.

Let me rewrite with the fix.