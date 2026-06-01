# Results Summary

## Final Position

The final submitted round was the strongest whole round by average submitted rank. It set best submitted values for four of the eight functions and came second-best for three more.

| Function | Best submitted round | Best submitted output | Final round output | Final round rank |
| --- | ---: | ---: | ---: | ---: |
| f1 | 13 | `8.756477e-11` | `8.756477e-11` | 1 |
| f2 | 6 | `0.648889` | `0.497721` | 8 |
| f3 | 9 | `-0.026754` | `-0.041988` | 2 |
| f4 | 12 | `0.511953` | `0.511918` | 2 |
| f5 | 13 | `236959482.082500` | `236959482.082500` | 1 |
| f6 | 13 | `-0.232668` | `-0.232668` | 1 |
| f7 | 13 | `2.337469` | `2.337469` | 1 |
| f8 | 7 | `9.954251` | `9.953610` | 2 |

## Score Evolution

The strongest turning points were:

- Round 6: first controlled-exploitation jump after the exploration-heavy opening phase.
- Round 9: trust-region hybrid introduced; new bests appeared for f1, f3, f5, f6 and f7.
- Round 12: strongest pre-final whole round by rank, with new bests for f4 and f5.
- Round 13: final exploit round, with submitted bests for f1, f5, f6 and f7.

The final Round 13 average submitted rank was `2.25`, lower being better.

## Interpretation

The raw final score is dominated by Function 5 because the final out-of-hypercube probe returned about `236.96 million`, compared with the previous f5 best of about `8,450`. That result matters, but the rank-based view is more balanced because it shows the final round also performed strongly across several other functions.

## Figures

- `figures/round_average_rank.png`: average rank by submitted round.
- `figures/function_outputs_by_round.png`: output trajectories for all eight functions.
- `figures/function_5_final_jump.png`: Function 5 trajectory on a symlog scale.

## Main Technical Takeaway

The most successful strategy was not simply "use Bayesian optimisation". The useful pattern was: start broad, move to model-guided search, introduce local trust regions when the global surrogate became too blunt, and relax assumptions only when repeated evidence justified it.
