# Stage 2 Component 23.2 Presentation Draft

Paste-ready content for `.tmp/BBO capstone project presentation template.pdf`.

## 1. Overview of my BBO approach

The aim of this capstone is to maximise eight unknown black-box functions with very limited feedback. Each function accepts a different number of inputs, from 2D to 8D, and each round gives only one new result per function. In plain terms, I am trying to learn where the best-performing regions are without being able to see the true shape of the functions.

My workflow is append-only and evidence led. After each portal result, I add the new input-output pair to the dataset, compare the result against previous rounds, fit/update surrogate models, and generate one new query for each function. The current strategy combines Gaussian Process modelling, a small neural-network regressor, logistic/SVM classification of strong regions, local trust regions, novelty checks, and boundary checks.

The process fits together as a repeated feedback loop: observe, update, model, choose, submit, and reflect. I use the model outputs to guide the next query, but I also check whether the recommendation makes practical sense against recent results, known high-performing clusters, and the risk of overfitting to one lucky point.

## 2. How the strategy has evolved

In the early rounds, my approach was much more exploratory: I used broader candidate pools, UCB-style acquisition, and novelty weighting to avoid committing too early. That was useful when the dataset was small, but by the later rounds there was enough evidence to see local structure.

The biggest shift was moving from one global surrogate to a trust-region hybrid. From around Round 9, I started modelling distinct high-performing neighbourhoods instead of assuming one smooth global surface would explain everything. I also made the GP/NN weighting adaptive, so the model that validates better on a given function has more influence.

The changes were driven by observed feedback. f5 repeatedly improved near the upper boundary, so I relaxed the old boundary rule and allowed controlled outward probes. f7 improved through local refinement, so I treated its basin as worth exploiting. f3 and f6 showed that some promising-looking moves can still fail, so I kept UCB and recovery logic active.

My current heuristics are: exploit only when repeated evidence supports a basin, use UCB where the signal is unstable, keep candidates non-duplicate, treat boundary success as evidence rather than an automatic problem, and use PCA/clustering diagnostics to identify which movements are meaningful rather than noisy.

## 3. Patterns, data and insights

The most important pattern is that the functions behave very differently. Round 11 improved `5/8` functions over Round 10 and set new all-time bests for f5 and f7, but f1, f3, and f6 moved backwards. That means there is no single policy that works equally well across all eight functions.

f5 is the clearest success. The best points all sit near the high-high-high-high corner, and the Round 12 PCA diagnostics show that PC1 explains about `61.5%` of standardised input variance and correlates `+0.892` with output. That supports the decision to keep probing the upper boundary.

f7 also has a strong local pattern: lower early coordinates combined with `x6` around the successful region have produced the best scores so far. f8 has a stable high-performing family with low early coordinates and high `x5`/`x6`. f4 has a tight central basin close to its Round 7 and Round 11 high values.

The weaker areas are just as informative. f1 remains hard because most outputs are effectively zero, so apparent improvements are fragile. f3 and f6 show that a region can look plausible but still underperform, which makes recovery toward older best basins important.

## 4. Decision-making and iteration

I balance exploration and exploitation by matching the acquisition style to the evidence. Where the data is unsettled, I favour UCB and novelty so the search does not collapse too early. Where repeated observations point to a strong basin, I allow EI and trust-region refinement.

One successful decision was f5 boundary relaxation. Earlier safeguards discouraged extreme boundary points, but the data repeatedly showed that high f5 values came from the upper corner. Treating that as real evidence, rather than as a modelling error, produced new bests in later rounds, including Round 11.

One less successful decision was continuing some f3 and f6 probes after earlier promise. Round 11 worsened both. I handled that by treating the failed points as information: for Round 12, f3 moved back toward the high-`x2` family, and f6 tested a nearby recipe ridge rather than repeating the weaker Round 11 pattern.

Uncertainty is handled through redundancy in the decision process. I do not rely on a single model score. I compare GP validation, NN validation, classification probability, novelty distance, top-cluster distance, boundary distance, and now PCA-style variance diagnostics before accepting a candidate.

## 5. Next steps and reflection

For the final round, I would use Round 12 feedback to decide which basins deserve a final exploit move and which functions need recovery. If f5 or f7 improve again, the final submission should probably refine those same regions. If f3 or f6 fail again, I would simplify and move closer to their older best-known points.

The broader ML lesson is that low-data optimisation is as much about disciplined feedback loops as it is about model choice. This resembles many real ML systems: models guide decisions, but monitoring, diagnostics, and human judgement prevent overreaction to noise. The PCA and clustering work also mirrors real-world feature reduction, where the goal is to keep the signal that explains performance and remove redundant movement.

For a non-technical stakeholder, I would describe the result as a structured search process. We are testing one new setting at a time, learning which regions consistently perform well, and using each result to make the next test more targeted. The key message is not that the model knows the hidden functions perfectly, but that the search is becoming more efficient and better justified with each round.
