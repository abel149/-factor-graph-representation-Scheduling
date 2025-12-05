"""
Factor Graph Representation for Constraint Satisfaction Problems

"""

from typing import Dict, List, Set, Tuple, Callable, Optional, Any
from collections import defaultdict
import copy
from abc import ABC, abstractmethod


class Variable:
    """Represents a variable in a factor graph"""
    
    def __init__(self, name: str, domain: List[Any]):
        self.name = name
        self.domain = domain
    
    def __repr__(self):
        return f"Variable({self.name}, domain={self.domain})"
    
    def __eq__(self, other):
        return isinstance(other, Variable) and self.name == other.name
    
    def __hash__(self):
        return hash(self.name)


class Factor:
    """Represents a factor (constraint) in a factor graph"""
    
    def __init__(self, variables: List[Variable], constraint_func: Callable):
        self.variables = variables
        self.constraint_func = constraint_func
    
    def __repr__(self):
        var_names = [v.name for v in self.variables]
        return f"Factor({var_names})"
    
    def is_satisfied(self, assignment: Dict[str, Any]) -> bool:
        """Check if the constraint is satisfied given current assignment"""
        # Extract values for variables in this factor
        args = []
        for var in self.variables:
            if var.name in assignment:
                args.append(assignment[var.name])
            else:
                # If any variable in this factor is not assigned, constraint is not violated
                return True
        
        return self.constraint_func(*args)


class FactorGraph:
    """Main factor graph representation for CSPs"""
    
    def __init__(self):
        self.variables: Dict[str, Variable] = {}
        self.factors: List[Factor] = []
        self.adjacency: Dict[str, List[Factor]] = defaultdict(list)
    
    def add_variable(self, name: str, domain: List[Any]) -> Variable:
        """Add a variable to the factor graph"""
        var = Variable(name, domain)
        self.variables[name] = var
        return var
    
    def add_factor(self, variable_names: List[str], constraint_func: Callable) -> Factor:
        """Add a factor (constraint) to the factor graph"""
        vars_in_factor = [self.variables[name] for name in variable_names]
        factor = Factor(vars_in_factor, constraint_func)
        self.factors.append(factor)
        
        # Update adjacency list
        for var in vars_in_factor:
            self.adjacency[var.name].append(factor)
        
        return factor
    
    def get_neighbors(self, var_name: str) -> List[str]:
        """Get all variables that share factors with the given variable"""
        neighbors = set()
        for factor in self.adjacency[var_name]:
            for var in factor.variables:
                if var.name != var_name:
                    neighbors.add(var.name)
        return list(neighbors)
    
    def get_factors_involving(self, var_name: str) -> List[Factor]:
        """Get all factors that involve the given variable"""
        return self.adjacency[var_name]
    
    def is_consistent(self, var_name: str, value: Any, assignment: Dict[str, Any]) -> bool:
        """Check if assigning value to var_name is consistent with all constraints"""
        # Create a new assignment with the proposed value
        new_assignment = assignment.copy()
        new_assignment[var_name] = value
        
        # Check all factors involving this variable
        for factor in self.get_factors_involving(var_name):
            if not factor.is_satisfied(new_assignment):
                return False
        
        return True
    
    def __repr__(self):
        return f"FactorGraph({len(self.variables)} variables, {len(self.factors)} factors)"


class CSPSolver(ABC):
    """Abstract base class for CSP solvers"""
    
    def __init__(self, factor_graph: FactorGraph):
        self.factor_graph = factor_graph
        self.nodes_explored = 0
    
    @abstractmethod
    def solve(self) -> Optional[Dict[str, Any]]:
        """Solve the CSP and return assignment or None if no solution"""
        pass
    
    def reset_stats(self):
        """Reset solver statistics"""
        self.nodes_explored = 0


class BacktrackingSolver(CSPSolver):
    """Basic backtracking solver for CSPs"""
    
    def __init__(self, factor_graph: FactorGraph):
        super().__init__(factor_graph)
        self.assignment = {}
        self._collect_all = False
        self._all_solutions: List[Dict[str, Any]] = []
    
    def solve(self, find_all: bool = False) -> "Union[Optional[Dict[str, Any]], List[Dict[str, Any]]]":
        """Solve CSP using basic backtracking.

        Args:
            find_all: When True, enumerate every satisfying assignment.

        Returns:
            Single solution dict by default, or list of all solutions if find_all.
        """
        self.reset_stats()
        self.assignment = {}
        self._collect_all = find_all
        self._all_solutions = []
        
        result = self._backtrack()
        return self._all_solutions if self._collect_all else result
    
    def _backtrack(self) -> Optional[Dict[str, Any]]:
        """Recursive backtracking algorithm"""
        self.nodes_explored += 1
        
        # Check if assignment is complete
        if len(self.assignment) == len(self.factor_graph.variables):
            solution = self.assignment.copy()
            if self._collect_all:
                self._all_solutions.append(solution)
                return None
            return solution
        
        # Select unassigned variable (simple order)
        unassigned_var = self._select_unassigned_variable()
        
        # Try each value in the variable's domain
        for value in unassigned_var.domain:
            if self.factor_graph.is_consistent(unassigned_var.name, value, self.assignment):
                # Make assignment
                self.assignment[unassigned_var.name] = value
                
                # Recurse
                result = self._backtrack()
                if not self._collect_all and result is not None:
                    return result
                
                # Backtrack
                del self.assignment[unassigned_var.name]
        
        return None
    
    def _select_unassigned_variable(self) -> Variable:
        """Select next unassigned variable (simple ordering)"""
        for var in self.factor_graph.variables.values():
            if var.name not in self.assignment:
                return var
        raise ValueError("No unassigned variables found")


class HeuristicBacktrackingSolver(CSPSolver):
    """Backtracking solver with MRV, LCV, and Forward Checking"""
    
    def __init__(self, factor_graph: FactorGraph, use_forward_checking: bool = True):
        super().__init__(factor_graph)
        self.assignment = {}
        self.domains = {}  
        self.use_forward_checking = use_forward_checking
        self._collect_all = False
        self._all_solutions: List[Dict[str, Any]] = []
        
        # Initialize domains
        for var_name, var in factor_graph.variables.items():
            self.domains[var_name] = var.domain.copy()
    
    def solve(self, find_all: bool = False) -> Optional[Dict[str, Any]] | List[Dict[str, Any]]:
        """Solve CSP using heuristic backtracking with propagation heuristics"""
        self.reset_stats()
        self.assignment = {}
        self._collect_all = find_all
        self._all_solutions = []
        
        # Reset domains
        for var_name, var in self.factor_graph.variables.items():
            self.domains[var_name] = var.domain.copy()
        
        result = self._backtrack()
        return self._all_solutions if self._collect_all else result
    
    def _backtrack(self) -> Optional[Dict[str, Any]]:
        """Recursive backtracking with heuristics and forward checking"""
        self.nodes_explored += 1
        
        # Check if assignment is complete
        if len(self.assignment) == len(self.factor_graph.variables):
            return self.assignment.copy()
        
        # Select variable using MRV heuristic
        var = self._select_variable_mrv()
        
        # Order values using LCV heuristic
        ordered_values = self._order_values_lcv(var)
        
        # Try values in order
        needs_domain_snapshot = self.use_forward_checking
        for value in ordered_values:
            if not self.factor_graph.is_consistent(var.name, value, self.assignment):
                continue
            # Make assignment
            self.assignment[var.name] = value
            
            # Save current domains for restoration
            saved_domains = {}
            if needs_domain_snapshot:
                for var_name in self.domains:
                    saved_domains[var_name] = self.domains[var_name].copy()
                self.domains[var.name] = [value]
            
            propagation_ok = True
            if self.use_forward_checking:
                propagation_ok = self._forward_check(var.name, value)
            
            if propagation_ok:
                result = self._backtrack()
                if not self._collect_all and result is not None:
                    return result
            
            # Backtrack - restore assignment and domains
            del self.assignment[var.name]
            if needs_domain_snapshot:
                self.domains = saved_domains
        
        return None
    
    def _select_variable_mrv(self) -> Variable:
        """Select variable with Minimum Remaining Values (MRV)"""
        min_remaining = float('inf')
        selected_var = None
        
        for var in self.factor_graph.variables.values():
            if var.name not in self.assignment:
                # Use current domain size (reduced by forward checking)
                remaining_values = len(self.domains[var.name])
                
                if remaining_values < min_remaining:
                    min_remaining = remaining_values
                    selected_var = var
        
        return selected_var
    
    def _forward_check(self, var_name: str, value: Any) -> bool:
        """Apply forward checking: prune domains of unassigned variables"""
        # Get neighbors of the assigned variable
        neighbors = self.factor_graph.get_neighbors(var_name)
        
        for neighbor_name in neighbors:
            if neighbor_name not in self.assignment:
                # Prune domain of neighbor
                original_domain = self.domains[neighbor_name].copy()
                self.domains[neighbor_name] = []
                
                for neighbor_value in original_domain:
                    # Check if neighbor_value is consistent with current assignment
                    temp_assignment = self.assignment.copy()
                    temp_assignment[neighbor_name] = neighbor_value
                    
                    if self.factor_graph.is_consistent(neighbor_name, neighbor_value, temp_assignment):
                        self.domains[neighbor_name].append(neighbor_value)
                
                # If neighbor's domain is empty, this assignment fails
                if len(self.domains[neighbor_name]) == 0:
                    return False
        
        return True
    
    def _order_values_lcv(self, variable: Variable) -> List[Any]:
        """Order values using Least Constraining Value (LCV) heuristic"""
        value_constraints = []
        
        # Use current domain (may be pruned by forward checking)
        for value in self.domains[variable.name]:
            if not self.factor_graph.is_consistent(variable.name, value, self.assignment):
                continue
            
            # Count how many options this value eliminates for neighbors
            constraints_count = 0
            temp_assignment = self.assignment.copy()
            temp_assignment[variable.name] = value
            
            for neighbor_name in self.factor_graph.get_neighbors(variable.name):
                if neighbor_name not in self.assignment:
                    neighbor_var = self.factor_graph.variables[neighbor_name]
                    for neighbor_value in self.domains[neighbor_name]:
                        if not self.factor_graph.is_consistent(neighbor_name, neighbor_value, temp_assignment):
                            constraints_count += 1
            
            value_constraints.append((constraints_count, value))
        
        # Sort by least constraining (fewest constraints)
        value_constraints.sort()
        return [value for _, value in value_constraints]


class VariableEliminationSolver(CSPSolver):
    """Variable elimination solver"""
    
    def __init__(self, factor_graph: FactorGraph):
        super().__init__(factor_graph)
    
    def solve(self) -> Optional[Dict[str, Any]]:
        """Solve CSP using variable elimination"""
        self.reset_stats()
        
        # For CSPs, we can use variable elimination to check consistency
        # and then backtrack to find actual assignment
        if self._is_consistent_by_elimination():
            # Fall back to heuristic backtracking to find actual assignment
            heuristic_solver = HeuristicBacktrackingSolver(self.factor_graph)
            return heuristic_solver.solve()
        
        return None
    
    def _is_consistent_by_elimination(self) -> bool:
        """Check consistency using variable elimination"""
        # Create working copy of factors
        working_factors = copy.deepcopy(self.factor_graph.factors)
        
        # Eliminate variables one by one
        var_order = self._compute_elimination_order()
        
        for var_name in var_order:
            if not self._eliminate_variable(var_name, working_factors):
                return False
        
        return True
    
    def _compute_elimination_order(self) -> List[str]:
        """Compute variable elimination order """
        # Use degree heuristic 
        return sorted(self.factor_graph.variables.keys(), 
                     key=lambda x: len(self.factor_graph.get_neighbors(x)))
    
    def _eliminate_variable(self, var_name: str, factors: List[Factor]) -> bool:
        """Eliminate a variable by projecting combined factors"""
        relevant_factors = [f for f in factors if any(v.name == var_name for v in f.variables)]
        if not relevant_factors:
            return True
        
        for factor in relevant_factors:
            factors.remove(factor)
        
        other_vars: List[str] = []
        for factor in relevant_factors:
            for var in factor.variables:
                if var.name != var_name and var.name not in other_vars:
                    other_vars.append(var.name)
        
        # If no remaining variables, ensure at least one supported value exists
        if not other_vars:
            assignment: Dict[str, Any] = {}
            if not self._factor_combination_has_support(relevant_factors, var_name, assignment):
                return False
            return True
        
        new_variables = [self.factor_graph.variables[name] for name in other_vars]
        constraint_func = self._build_projected_constraint(other_vars, var_name, relevant_factors)
        factors.append(Factor(new_variables, constraint_func))
        return True
    
    def _build_projected_constraint(self, other_vars: List[str], eliminated_var: str, factors: List[Factor]) -> Callable:
        def constraint(*values):
            assignment = {var: val for var, val in zip(other_vars, values)}
            return self._factor_combination_has_support(factors, eliminated_var, assignment)
        return constraint
    
    def _factor_combination_has_support(self, factors: List[Factor], eliminated_var: str, assignment: Dict[str, Any]) -> bool:
        domain = self.factor_graph.variables[eliminated_var].domain
        for elim_value in domain:
            extended_assignment = assignment.copy()
            extended_assignment[eliminated_var] = elim_value
            if all(self._is_factor_satisfied_with_assignment(factor, extended_assignment) for factor in factors):
                return True
        return False
    
    def _is_factor_satisfied_with_assignment(self, factor: Factor, assignment: Dict[str, Any]) -> bool:
        try:
            values = [assignment[var.name] for var in factor.variables]
        except KeyError:
            # Missing variable assignment implies the factor isn't fully defined yet
            return True
        return factor.constraint_func(*values)

