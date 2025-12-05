# Factor Graph Representation for Constraint Satisfaction Problems

This repository implements factor graph representations and various CSP solving algorithms based on Stanford CS221 lectures on Constraint Satisfaction Problems.

## Overview

Factor graphs are bipartite graphical models that represent the factorization of functions. In the context of Constraint Satisfaction Problems (CSPs), they provide an elegant way to represent variables and their constraints.

### Key Concepts

- **Variable Nodes**: Represent variables with their domains
- **Factor Nodes**: Represent constraints over subsets of variables  
- **Backtracking**: Systematic search for variable assignments
- **MRV Heuristic**: Minimum Remaining Values - choose most constrained variable
- **LCV Heuristic**: Least Constraining Value - choose value that eliminates fewest options
- **Variable Elimination**: Advanced inference technique

## Implementation

### Core Classes

1. **Variable**: Represents a CSP variable with domain
2. **Factor**: Represents constraints between variables
3. **FactorGraph**: Main container for variables and factors
4. **CSPSolver**: Abstract base class for solvers
5. **BacktrackingSolver**: Basic backtracking implementation
6. **HeuristicBacktrackingSolver**: MRV + LCV heuristic implementation
7. **VariableEliminationSolver**: Bonus variable elimination implementation

### Example Problems

- **Map Coloring**: Color Australian regions with no adjacent regions sharing colors
- **N-Queens**: Place N queens on N×N chessboard without attacks
- **Job Scheduling**: Schedule tasks in time slots with constraints
- **Room Assignment**: Assign rooms to students with preferences

## Usage

### Basic Example

```python
from factor_graph import create_map_coloring_problem, HeuristicBacktrackingSolver

# Create a map coloring problem
factor_graph = create_map_coloring_problem()

# Solve using heuristic backtracking
solver = HeuristicBacktrackingSolver(factor_graph)
solution = solver.solve()

print(f"Solution: {solution}")
print(f"Nodes explored: {solver.nodes_explored}")
```

### Custom Problem

```python
from factor_graph import FactorGraph, HeuristicBacktrackingSolver

# Create custom factor graph
fg = FactorGraph()

# Add variables
fg.add_variable("X", [1, 2, 3])
fg.add_variable("Y", [1, 2, 3])

# Add constraint (X + Y = 4)
def sum_equals_four(x, y):
    return x + y == 4

fg.add_factor(["X", "Y"], sum_equals_four)

# Solve
solver = HeuristicBacktrackingSolver(fg)
solution = solver.solve()
```

## Running the Demo

Execute the main demonstration to see all solvers in action:

```bash
python demo.py
```

This will:
- Solve multiple CSP problems
- Compare different solver performances
- Show execution time and nodes explored
- Display solution quality metrics

### Generate Visualizations

```bash
python visualization.py
```

This creates visual representations of:
- Factor graph structures
- Solution assignments
- Performance comparisons
- Problem-specific visualizations (chess boards, maps, timelines)

## Algorithm Details

### Basic Backtracking
1. Select unassigned variable (simple ordering)
2. Try each domain value
3. Check consistency with constraints
4. Recurse or backtrack

### Heuristic Backtracking (MRV + LCV)
1. **MRV**: Select variable with fewest remaining legal values
2. **LCV**: Order values by how many options they eliminate for neighbors
3. Combines fail-fast variable selection with succeed-fast value ordering

### Variable Elimination
1. Eliminate variables systematically
2. Combine factors during elimination
3. Detect inconsistency early
4. Fall back to backtracking for actual assignment


## Key Insights

1. **Factor graphs** provide clean separation between variables and constraints
2. **Heuristics dramatically improve performance** - often 5-10x speedup
3. **MRV + LCV combination** is surprisingly effective despite apparent contradiction
4. **Variable elimination** excels at consistency checking
5. **Problem structure** significantly impacts solver choice

## Dependencies

- Python 3.7+
- matplotlib (for visualizations)
- networkx (for graph visualization)
- numpy (for numerical operations)

Install dependencies:
```bash
pip install matplotlib networkx numpy
```

## File Structure

```
├── factor_graph.py         # Core implementation
├── demo.py                 # Demonstration and testing
├── specific_visualization.py # Visualization utilities  
├── README.md               # This file
└── specific_problems       # Additional example problems
```

## Extensions

Possible extensions for further exploration:
- Add more sophisticated heuristics (forward checking, arc consistency)
- Implement probabilistic factor graphs
- Add optimization capabilities (weighted CSPs)
- Parallel solver implementations
- Real-world problem domains (scheduling, resource allocation)

## Academic Context

This implementation is based on Stanford CS221 lectures covering:
- Constraint Satisfaction Problems
- Factor graph representations
- Variable and value ordering heuristics
- Inference techniques and variable elimination

The MRV and LCV heuristics implement the "fail-fast" and "succeed-fast" principles discussed in the lectures, providing a practical demonstration of these theoretical concepts.
