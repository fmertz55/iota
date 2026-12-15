# QP-002 results (v0.1, tag qp-002-v0.1-frozen, commit f8f8940) — 2026-11-25
Run `python qp002.py run` on the tagged file; code and contract sha256 match the seal (f973dd57…, b8ba2b46…); 2 min 12 s.
Data: qp002_law.csv (486 cases), qp002_size.csv (9), qp002_validity.csv, summary.txt, run.log.
Tag note: the first push of `qp-002-v0.1-frozen` pointed by mistake at 951c161 (EXPLORE-QP-2 step 4 notes, no
contract or code, because the seal file was missing at `git add`). It was deleted and re-pushed on f8f8940 minutes
later, before any run. Nothing frozen changed.
## Verdict: V1-V4, H-HELD, H-LAW, H-SPREAD, H-SIZE all PASS.
| Check | Result | Rule |
|---|---|---|
| V1 | full-circuit match error 0 | < 1e-12 |
| V2 | unitarity error 7.0e-17 | < 1e-12 |
| V3 | block count equals sector size; spectrum error 1.1e-14 | < 1e-10 |
| V4 | one-coherence law error 9.7e-15 | < 1e-10 |
| H-HELD | max P_edge 2.1e-8 (486 LAW cases), 1.3e-7 (9 SIZE cases) | < 1e-6 at all |
| H-LAW | max law_err 1.3e-9 (mu 0.35, theta 0.8 pi); median 3.6e-15 | < 1e-6; median < 1e-12 |
| H-SPREAD | mean gap ratio mu 0.06 / mu 0.24 = 4.15, 4.19, 4.22 (theta/pi 0.4, 0.6, 0.8) | > 3 each theta |
| H-SIZE | abs(s - 1/2) at mu 0.06: 0.0012, 0.0015, 0.0017; at mu 0.24: 0.0197, 0.0240, 0.0275 | < 0.02 at 0.06, and smaller than at 0.24 |
## Descriptive (not pre-registered)
- s = mean gap x mu x sin(theta/2) by mu (theta/pi 0.4, 0.6, 0.8): 0.24 -> 0.480, 0.476, 0.473; 0.12 -> 0.495,
  0.494, 0.493; 0.06 -> 0.4988, 0.4985, 0.4983. The approach to 1/2 is from below.
- Mean gap at mu 0.06: 14.1, 10.3, 8.7 nodes. SIZE law errors <= 1.6e-8 (largest pair).
- Across pair speeds (LAW grid): at theta = 0.3 pi the pair is widest at rest (K = 0); at theta = 0.6 pi and 0.8 pi
  it is widest at the top pair speed (K = pi), e.g. mu 0.35, theta 0.8 pi: 4.3 nodes at K = pi.
## Reading
In the node-only rule (zero penalty flags), two coherences form a held pair at every tested setting and pair speed;
the pair's clock follows cos(clock) = (1-mu^2) cos K - mu^2 cos(theta) to round-off when the pair is small compared
with the ring; and as mu gets small the pair grows to many nodes, with size -> 1 / (2 mu sin(theta/2)) nodes while
staying held. So mu alone sets the pair-to-node size ratio; no extra layer is needed for wide quasi-particles.
Limits: two coherences, 1D, empty vacuum, mu supplied; the size rule is a confirmed fit, not derived; theta near pi
not tested; no shadows or drift toward slow clocks are possible in an empty vacuum. Prior art not searched.
