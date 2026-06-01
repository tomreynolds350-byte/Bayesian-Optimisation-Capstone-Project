# Round 10 Reflection (Stage 2 - Component 21.1, Section A)

Round 10 kept the Round 9 trust-region hybrid because Round 9 was my strongest submission so far: `6/8` functions improved over Round 8, the average submitted-round rank improved to `2.00`, and new submitted bests appeared in f1, f3, f5, f6, and f7.

The reasoning by function was:
- f1: signal is still extremely weak, so I stayed exploratory with UCB and chose a more novel interior point rather than pretending I had a stable optimum.
- f2: this function is still below its Round 6 best, so I kept UCB and made a small non-duplicate move around the known basin instead of switching to aggressive EI.
- f3: Round 9 produced a new best, but the evidence is still not strong enough to treat the basin as settled, so I kept UCB and probed the same successful high-`x1`, high-`x2` region with a different third coordinate.
- f4: the models validate strongly, so I kept EI, but because Round 7 still holds the best submitted value I searched a different point in the same basin rather than assuming the latest point was optimal.
- f5: repeated best values at the upper boundary justified another controlled outward boundary probe.
- f6: Round 9 became the best observed point, but the confidence threshold still favoured UCB, so I explored along the improving ridge instead of over-committing.
- f7 and f8: both have strong local structure, so I used EI to refine their best-known basins while still avoiding exact repeats.

My process is reasonably transparent. Another researcher could follow it by reviewing the cumulative inputs and outputs, the proposer scripts, and especially `round_10_hybrid_debug.json`, which records acquisition choice, validation scores, GP/NN weights, novelty distances, and the manual f5 boundary probe. To reproduce the strategy fully, they would need the cumulative dataset state in `initial_data/`, the Round 9 batch files, and the exact proposer settings used for Round 10.

A key assumption is that locally good regions remain informative across adjacent rounds: in other words, the unknown functions are smooth enough that trust-region search and local EI/UCB remain useful. For f5 I am also assuming that repeated boundary success reflects a real optimum near or beyond the old ceiling, rather than only noise. These assumptions help sample efficiency, but they also bias the search toward local refinement and could miss a disconnected better region elsewhere.

There are clear gaps and biases in the dataset. Sampling is uneven across functions, and recent rounds are concentrated near historically successful basins. That means some interior regions remain under-sampled, especially for f1 to f3, while f5 is now intentionally boundary-heavy. This is good for short-term optimisation, but it is not an unbiased map of the full search space.

The biggest limitation of my approach is the tiny evaluation budget: one new point per function per round. That makes every modelling decision sensitive to small-sample noise, forces heuristic thresholds such as `z_best`, and limits how confidently I can generalise from local surrogate behaviour. So I do think the strategy is improving, but I should still treat the results as evidence-guided rather than definitive.
