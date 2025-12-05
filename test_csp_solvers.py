"""
Unit tests for CSP solvers
Tests BacktrackingSolver, HeuristicBacktrackingSolver, and VariableEliminationSolver
"""

import unittest
from factor_graph import (
    FactorGraph, BacktrackingSolver, HeuristicBacktrackingSolver,
    VariableEliminationSolver
)


class TestCSPSolvers(unittest.TestCase):
    """Test suite for CSP solvers"""
    
    def setUp(self):
        """Set up test fixtures"""
        # Create simple test problems
        self.simple_graph = self.create_simple_problem()
        self.sculpture_graph = self.create_sculpture_problem()
        self.exam_graph = self.create_exam_problem()
    
    def create_simple_problem(self):
        """Create a simple 2-variable problem for testing"""
        fg = FactorGraph()
        fg.add_variable('A', [1, 2])
        fg.add_variable('B', [1, 2])
        
        # Constraint: A != B
        def not_equal(a, b):
            return a != b
        
        fg.add_factor(['A', 'B'], not_equal)
        return fg
    
    def create_sculpture_problem(self):
        """Create sculpture arrangement problem"""
        fg = FactorGraph()
        rooms = ['RoomA', 'RoomB', 'RoomC']
        
        fg.add_variable('S1', rooms)
        fg.add_variable('S2', rooms)
        fg.add_variable('S3', rooms)
        fg.add_variable('S4', rooms)
        
        # S1 != S2
        def different_rooms(x, y):
            return x != y
        fg.add_factor(['S1', 'S2'], different_rooms)
        
        # S3 = RoomC
        def s3_in_room_c(room):
            return room == 'RoomC'
        fg.add_factor(['S3'], s3_in_room_c)
        
        # S4 != RoomC
        def s4_not_in_room_c(room):
            return room in ['RoomA', 'RoomB']
        fg.add_factor(['S4'], s4_not_in_room_c)
        
        return fg
    
    def create_exam_problem(self):
        """Create simplified exam scheduling problem"""
        fg = FactorGraph()
        
        fg.add_variable('E1', ['Day1', 'Day2'])
        fg.add_variable('E2', ['Day1', 'Day2'])
        
        # E1 != E2
        def different_days(x, y):
            return x != y
        
        fg.add_factor(['E1', 'E2'], different_days)
        return fg
    
    def test_backtracking_solver_basic(self):
        """Test basic backtracking solver"""
        solver = BacktrackingSolver(self.simple_graph)
        solution = solver.solve()
        
        self.assertIsNotNone(solution)
        self.assertEqual(solution['A'], 1)
        self.assertEqual(solution['B'], 2)
        self.assertEqual(solver.nodes_explored, 3)
    
    def test_backtracking_solver_find_all(self):
        """Test backtracking solver with find_all=True"""
        solver = BacktrackingSolver(self.simple_graph)
        solutions = solver.solve(find_all=True)
        
        self.assertEqual(len(solutions), 2)
        # Should find both (A=1, B=2) and (A=2, B=1)
        solution_set = set()
        for sol in solutions:
            solution_set.add((sol['A'], sol['B']))
        
        self.assertIn((1, 2), solution_set)
        self.assertIn((2, 1), solution_set)
    
    def test_heuristic_backtracking_solver(self):
        """Test heuristic backtracking solver"""
        solver = HeuristicBacktrackingSolver(self.simple_graph)
        solution = solver.solve()
        
        self.assertIsNotNone(solution)
        self.assertNotEqual(solution['A'], solution['B'])
        self.assertLess(solver.nodes_explored, 10)
    
    def test_heuristic_backtracking_solver_no_forward_checking(self):
        """Test heuristic solver without forward checking"""
        solver = HeuristicBacktrackingSolver(self.simple_graph, use_forward_checking=False)
        solution = solver.solve()
        
        self.assertIsNotNone(solution)
        self.assertNotEqual(solution['A'], solution['B'])
    
    def test_variable_elimination_solver(self):
        """Test variable elimination solver"""
        solver = VariableEliminationSolver(self.simple_graph)
        solution = solver.solve()
        
        self.assertIsNotNone(solution)
        self.assertNotEqual(solution['A'], solution['B'])
    
    def test_sculpture_problem_solvers(self):
        """Test all solvers on sculpture problem"""
        # Test basic backtracking
        bt_solver = BacktrackingSolver(self.sculpture_graph)
        bt_solution = bt_solver.solve()
        self.assertIsNotNone(bt_solution)
        self.assertEqual(bt_solution['S3'], 'RoomC')
        self.assertIn(bt_solution['S4'], ['RoomA', 'RoomB'])
        self.assertNotEqual(bt_solution['S1'], bt_solution['S2'])
        
        # Test heuristic backtracking
        hb_solver = HeuristicBacktrackingSolver(self.sculpture_graph)
        hb_solution = hb_solver.solve()
        self.assertIsNotNone(hb_solution)
        self.assertEqual(hb_solution['S3'], 'RoomC')
        
        # Test variable elimination
        ve_solver = VariableEliminationSolver(self.sculpture_graph)
        ve_solution = ve_solver.solve()
        self.assertIsNotNone(ve_solution)
        self.assertEqual(ve_solution['S3'], 'RoomC')
    
    def test_exam_problem_solvers(self):
        """Test all solvers on exam scheduling problem"""
        # Test basic backtracking
        bt_solver = BacktrackingSolver(self.exam_graph)
        bt_solution = bt_solver.solve()
        self.assertIsNotNone(bt_solution)
        self.assertNotEqual(bt_solution['E1'], bt_solution['E2'])
        
        # Test heuristic backtracking
        hb_solver = HeuristicBacktrackingSolver(self.exam_graph)
        hb_solution = hb_solver.solve()
        self.assertIsNotNone(hb_solution)
        self.assertNotEqual(hb_solution['E1'], hb_solution['E2'])
        
        # Test variable elimination
        ve_solver = VariableEliminationSolver(self.exam_graph)
        ve_solution = ve_solver.solve()
        self.assertIsNotNone(ve_solution)
        self.assertNotEqual(ve_solution['E1'], ve_solution['E2'])
    
    def test_no_solution_problem(self):
        """Test solver behavior on unsolvable problem"""
        # Create unsolvable problem: A must equal 1 and A must equal 2
        fg = FactorGraph()
        fg.add_variable('A', [1, 2])
        
        def must_be_1(x):
            return x == 1
        
        def must_be_2(x):
            return x == 2
        
        fg.add_factor(['A'], must_be_1)
        fg.add_factor(['A'], must_be_2)
        
        # Test all solvers return None
        bt_solver = BacktrackingSolver(fg)
        self.assertIsNone(bt_solver.solve())
        
        hb_solver = HeuristicBacktrackingSolver(fg)
        self.assertIsNone(hb_solver.solve())
        
        ve_solver = VariableEliminationSolver(fg)
        self.assertIsNone(ve_solver.solve())
    
    def test_solver_statistics(self):
        """Test that solver statistics are properly tracked"""
        solver = BacktrackingSolver(self.simple_graph)
        self.assertEqual(solver.nodes_explored, 0)
        
        solution = solver.solve()
        self.assertIsNotNone(solution)
        self.assertGreater(solver.nodes_explored, 0)
        
        # Test reset
        solver.reset_stats()
        self.assertEqual(solver.nodes_explored, 0)
    
    def test_factor_graph_consistency_checking(self):
        """Test factor graph consistency checking"""
        fg = self.simple_graph
        
        # Test consistent assignment
        self.assertTrue(fg.is_consistent('A', 1, {}))
        self.assertTrue(fg.is_consistent('B', 2, {'A': 1}))
        
        # Test inconsistent assignment
        self.assertFalse(fg.is_consistent('B', 1, {'A': 1}))
        
        # Test partial assignment
        self.assertTrue(fg.is_consistent('A', 1, {'B': 2}))
    
    def test_heuristic_performance(self):
        """Test that heuristics improve performance"""
        # Create a problem where heuristics should help
        fg = FactorGraph()
        for i in range(3):
            fg.add_variable(f'V{i}', [1, 2, 3])
        
        # Add some constraints to make it interesting but solvable
        def not_equal(x, y):
            return x != y
        
        fg.add_factor(['V0', 'V1'], not_equal)
        fg.add_factor(['V1', 'V2'], not_equal)
        
        # Compare performance
        bt_solver = BacktrackingSolver(fg)
        bt_solution = bt_solver.solve()
        bt_nodes = bt_solver.nodes_explored
        
        hb_solver = HeuristicBacktrackingSolver(fg)
        hb_solution = hb_solver.solve()
        hb_nodes = hb_solver.nodes_explored
        
        # Both should find solutions
        self.assertIsNotNone(bt_solution)
        self.assertIsNotNone(hb_solution)
        
        # Heuristic should explore fewer nodes (or equal)
        self.assertLessEqual(hb_nodes, bt_nodes)


class TestFactorGraph(unittest.TestCase):
    """Test suite for FactorGraph class"""
    
    def test_variable_addition(self):
        """Test adding variables to factor graph"""
        fg = FactorGraph()
        var = fg.add_variable('X', [1, 2, 3])
        
        self.assertIn('X', fg.variables)
        self.assertEqual(var.name, 'X')
        self.assertEqual(var.domain, [1, 2, 3])
    
    def test_factor_addition(self):
        """Test adding factors to factor graph"""
        fg = FactorGraph()
        fg.add_variable('X', [1, 2])
        fg.add_variable('Y', [1, 2])
        
        def constraint(x, y):
            return x != y
        
        factor = fg.add_factor(['X', 'Y'], constraint)
        
        self.assertIn(factor, fg.factors)
        self.assertIn(factor, fg.adjacency['X'])
        self.assertIn(factor, fg.adjacency['Y'])
    
    def test_neighbors_and_factors(self):
        """Test neighbor and factor lookup"""
        fg = FactorGraph()
        fg.add_variable('X', [1, 2])
        fg.add_variable('Y', [1, 2])
        fg.add_variable('Z', [1, 2])
        
        def constraint(x, y):
            return x != y
        
        fg.add_factor(['X', 'Y'], constraint)
        fg.add_factor(['Y', 'Z'], constraint)
        
        # Test neighbors
        x_neighbors = fg.get_neighbors('X')
        y_neighbors = fg.get_neighbors('Y')
        z_neighbors = fg.get_neighbors('Z')
        
        self.assertIn('Y', x_neighbors)
        self.assertIn('X', y_neighbors)
        self.assertIn('Z', y_neighbors)
        self.assertIn('Y', z_neighbors)
        
        # Test factors
        x_factors = fg.get_factors_involving('X')
        y_factors = fg.get_factors_involving('Y')
        
        self.assertEqual(len(x_factors), 1)
        self.assertEqual(len(y_factors), 2)


if __name__ == '__main__':
    unittest.main()
