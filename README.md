# LE2: Structural Properties of Dependency DAGs in Natural Languages
**Authors:** Subhajit Khan (241046), Priyam (240801), Aditya Krishna (240057)

## Abstract
This repository contains the `DependencyDAGAnalyzer`, an empirical testing engine designed to evaluate the structural constraints of human language. By extracting syntactic dependency trees from the SUD (Surface-Syntactic Universal Dependencies) corpus, we contrast natural language structures against a baseline of randomly generated Directed Acyclic Graphs (DAGs). The objective is to computationally verify the hypothesis of dependency length minimization in cognitive processing.

## Algorithmic Architecture
The core analysis is driven by `analysis_engine.py`, which processes `.conllu` syntactic annotations and models them as `networkx.DiGraph` objects. 

To isolate linguistic constraints from purely topological ones, the engine generates an Erdős–Rényi style random DAG for every parsed sentence. The random baseline is constructed using a forward-topological edge generation probability ($p = 0.15$) over an identical node count ($N$), ensuring the configuration space remains mathematically comparable.

## Evaluated Metrics
The engine computes and compares distributions across three graph-theoretic properties:
1.  **Arity (Mean Out-Degree):** Tests the hypothesis that human languages bound the number of syntactic dependents governed by a single lexical head.
2.  **Graph Depth:** Calculates the longest path from root to leaf, evaluating hierarchical nesting limits.
3.  **Graph Density:** The ratio of observed dependencies to the theoretical maximum ($\frac{N(N-1)}{2}$), measuring overall structural sparsity.

## Cross-Linguistic Scope
To prevent localized sampling bias, the experiment processes sentence samples across four distinct linguistic families:
* **English** (Indo-European, Germanic)
* **Hindi** (Indo-Aryan)
* **Spanish** (Indo-European, Romance)
* **Russian** (Indo-European, Slavic)

## Repository Structure
* `/data/` - Target directory for SUD `.conllu` corpus files (Ignored via `.gitignore`).
* `/reports/` - Output directory for statistical visualizations and tabular data.
* `analysis_engine.py` - The primary execution script for parsing, generation, and computation.
* `requirements.txt` - Python environment dependencies.

## Execution
Ensure all dependencies (`networkx`, `conllu`, `pandas`, `seaborn`, `matplotlib`) are installed.
```bash
pip install -r requirements.txt
python analysis_engine.py