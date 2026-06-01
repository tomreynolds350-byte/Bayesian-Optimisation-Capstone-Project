# Technical Foundations

## Objective

This document explains why the final black-box optimisation approach is technically justified and how the repository documents those decisions.

## Core Approach

The final workflow is a hybrid Bayesian optimisation system:

- Gaussian Process surrogate for predictive mean and uncertainty.
- MLP surrogate for non-linear local response structure.
- Logistic regression and RBF SVM for high-versus-low region classification.
- UCB and EI acquisition functions for exploration and exploitation.
- Novelty, duplicate and boundary checks for practical candidate control.
- Local trust regions for late-stage basin refinement.
- Cluster and PCA diagnostics for final-round reasoning.

## Why This Was Appropriate

Bayesian optimisation is designed for expensive black-box objectives with small evaluation budgets. That matches the capstone setting: one new candidate per function per round, no access to the hidden formulae, and functions that may be non-linear, noisy or multi-modal.

The final strategy used a hybrid stack because no single model was reliable across all eight functions. A GP was strong where local smoothness and uncertainty estimates were useful. MLP and classifier cues helped where local structure was non-linear or where the task was better framed as "is this region promising?" Trust regions reduced the risk of one global surrogate over-smoothing distinct basins.

## Research Basis

Key references used to shape the approach:

1. Snoek, Larochelle and Adams (2012), *Practical Bayesian Optimization of Machine Learning Algorithms*.
2. Shahriari et al. (2016), *Taking the Human Out of the Loop: A Review of Bayesian Optimization*.
3. Bergstra et al. (2011), *Algorithms for Hyper-Parameter Optimization*.
4. Eriksson et al. (2019), *Scalable Global Optimization via Local Bayesian Optimization (TuRBO)*.
5. Cowen-Rivers et al. (2022), *HEBO: Pushing the Limits of Sample-Efficient Hyperparameter Optimisation*.
6. Sazanovich et al. (2021), *Solving Black-Box Optimization Challenge via Learning Search Space Partition for Local Bayesian Optimization*.
7. Liu, Tunguz and Titericz (2020), *GPU Accelerated Exhaustive Search for Optimal Ensemble of Black-Box Optimization Algorithms*.

External repositories and papers were used as method references only. They are linked, not copied into this public repository:

- HEBO: https://github.com/huawei-noah/HEBO
- NVIDIA RAPIDS BBO solution: https://github.com/daxiongshu/rapids-ai-BBO-2nd-place-solution
- JetBrains/SPBOpt NeurIPS solution paper

## Library Choices

- `numpy`: array handling and data storage.
- `scipy`: probability functions for acquisition calculations.
- `scikit-learn`: GP, MLP, logistic regression, SVM and validation utilities.
- `matplotlib`: result visualisation.
- `jupyterlab`: notebook presentation.

This stack was chosen because it is fast to iterate with, strong in small-data settings and easier to audit than a heavier custom deep-learning workflow.

## Practical Lessons

The most important technical lesson was that optimisation quality came from the whole decision system, not just the acquisition function. The strongest results emerged when the workflow combined model evidence, observed reward history, local basin stability, boundary behaviour and careful artefact validation.

The Function 5 final result is the clearest example: the GP/cluster evidence suggested a strong boundary direction, but the decisive improvement required challenging the assumed input range after class evidence showed the wider region was accepted. That is a technical and operational lesson: constraints should be respected, but also tested when evidence suggests they may be self-imposed rather than real.
