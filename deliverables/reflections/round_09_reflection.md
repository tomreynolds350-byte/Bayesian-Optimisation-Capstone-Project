# Round 09 Reflection (Stage 2 - Component 20.1, Section A)

In this round, I changed the strategy more meaningfully instead of only retuning the old global GP+NN workflow. The two biggest changes were a simplified trust-region search and adaptive GP-versus-NN weighting per function. I also relaxed my old boundary rule for function 5 because the data increasingly suggested that my earlier `0.98` ceiling might be blocking a better solution.

## 1) How scaling laws influence my current query choices
With 18 data points now available for the lower-dimensional functions and much larger sample counts for the higher-dimensional ones, I do see diminishing returns from simply fitting one global surrogate and searching more candidates around it. More data still helps, but the gain is no longer proportional to the extra modelling effort if the model class stays unchanged. That is why I shifted compute toward local trust regions rather than only increasing global search.

So my interpretation of scaling laws here is practical rather than theoretical: scaling the amount of data and candidate search helps only if the model architecture can use that extra information well. In this capstone, the stronger move was not just “more of the same”, but a better allocation of modelling effort to the most promising local basins.

## 2) Where emergent behaviours may alter expectations
The clearest emergent behaviour is that some functions suddenly look much more structured once enough points accumulate, while others still behave unevenly. Function 5 is the strongest example: repeated high values in the same corner suggest a boundary-dominated basin that only became obvious after several rounds. Functions 4, 7, and 8 also show that a basin can become reliable quite suddenly, while weaker functions such as 1 and 3 still do not justify the same confidence.

To prepare for this, I now balance a global model with local trust regions. That is my way of handling non-stationarity: I do not assume that a point far away should influence local decisions too strongly. I also keep a mixed acquisition policy. Stronger basins get EI, while weaker or less-settled functions remain on UCB.

## 3) Trade-offs between cost, robustness, and performance
The new method costs more compute than the earlier weekly scripts because I now fit local models and compute adaptive weights. But it is still far cheaper than the exhaustive or very large ensemble strategies described in the NeurIPS competition summaries. I accepted that extra local compute because it improves robustness: if one global model is slightly misspecified, the whole round is no longer driven by that single view of the search space.

Performance is still the main goal, but I am trying to improve it in a controlled way. The adaptive GP/NN weighting means I rely more on GP when the GP validates well, and allow more NN influence only when the NN genuinely earns it on that function. That is more robust than fixing the same blend for every case.

## 4) Balancing predictable optimisation with uneven emergent capability
My balance now is: keep most functions on steady, evidence-based optimisation, but allow one or two targeted higher-risk moves when the evidence is strong. The best example is function 5. I did not randomly chase the boundary. I relaxed it because several top outputs were already pinned to the old ceiling, which made the old boundary look like my own modelling artifact rather than a property of the unknown function.

So the Round 9 policy combines predictable optimisation with selective risk-taking. Trust regions and adaptive weights are the predictable part. The controlled outward probe on function 5 is the risk-taking part. In a black-box setting, that feels like the right compromise: do not gamble everywhere, but do not let a conservative heuristic block a potentially better region when the data repeatedly points there.
