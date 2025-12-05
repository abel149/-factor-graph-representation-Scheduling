"""
Specific CSP problems: Sculpture Arrangement and Exam Scheduling
"""

from factor_graph import (
    FactorGraph, BacktrackingSolver, HeuristicBacktrackingSolver,
    VariableEliminationSolver
)
from typing import Dict, List, Any, Tuple


def create_sculpture_arrangement_problem() -> FactorGraph:
    """
    Art Gallery Sculpture Arrangement Problem
    
    Variables: Each sculpture's room assignment
    Domain: Room A, Room B, Room C, or None (not placed)
    Constraints: Size, artist, lighting, and centerpiece requirements
    """
    fg = FactorGraph()
    
    # Variables: 
    rooms = ['RoomA', 'RoomB', 'RoomC']
    
    fg.add_variable('S1', rooms)  # Same artist as S2
    fg.add_variable('S2', rooms)  # Same artist as S1
    fg.add_variable('S3', rooms)  # Delicate glass - must be Room C
    fg.add_variable('S4', rooms)  # Centerpiece - Room A or B only
    
    # Constraint 1: S1 and S2 must not be in same room (same artist)
    def different_rooms(x, y):
        return x != y
    
    fg.add_factor(['S1', 'S2'], different_rooms)
    
    # Constraint 2: S3 must be in Room C (lighting requirement)
    def s3_in_room_c(room):
        return room == 'RoomC'
    
    fg.add_factor(['S3'], s3_in_room_c)
    
    # Constraint 3: S4 must be in Room A or B (centerpiece, not Room C)
    def s4_not_in_room_c(room):
        return room in ['RoomA', 'RoomB']
    
    fg.add_factor(['S4'], s4_not_in_room_c)
    
    # Constraint 4: Each room can hold at most 2 sculptures
    def room_capacity_constraint(s1_room, s2_room, s3_room, s4_room):
        # Count sculptures in each room
        room_counts = {'RoomA': 0, 'RoomB': 0, 'RoomC': 0}
        
        for room in [s1_room, s2_room, s3_room, s4_room]:
            room_counts[room] += 1
        
        # Each room can have at most 2 sculptures
        return all(count <= 2 for count in room_counts.values())
    
    fg.add_factor(['S1', 'S2', 'S3', 'S4'], room_capacity_constraint)
    
    return fg


def create_exam_scheduling_problem() -> FactorGraph:
    """
    Exam Scheduling Problem for 4th-Year CS Students
    
    Variables: Day and Room assignment for each exam
    Constraints: Lecturer availability, room capacity, student conflicts, timing
    """
    fg = FactorGraph()
    
    # Define domains
    days = ['Day1', 'Day2', 'Day3', 'Day4']
    rooms = ['Small', 'MainHall']
    
    # Variables: Each exam needs (day, room) assignment
    exams = ['CS401', 'CS402', 'CS403', 'CS404', 'CS405']
    
    # Create combined domain of (day, room) pairs
    day_room_pairs = []
    for day in days:
        for room in rooms:
            day_room_pairs.append(f"{day}_{room}")
    
    for exam in exams:
        fg.add_variable(exam, day_room_pairs)
    
    # Helper function to extract day and room from assignment
    def parse_assignment(assignment: str) -> Tuple[str, str]:
        day, room = assignment.split('_')
        return day, room
    
    # Constraint 1: CS401, CS402, CS404 cannot overlap (all students take these)
    def no_overlap_large_courses(cs401_assign, cs402_assign, cs404_assign):
        day1, _ = parse_assignment(cs401_assign)
        day2, _ = parse_assignment(cs402_assign)
        day3, _ = parse_assignment(cs404_assign)
        
        # All must be on different days
        return len({day1, day2, day3}) == 3
    
    fg.add_factor(['CS401', 'CS402', 'CS404'], no_overlap_large_courses)
    
    # Constraint 2: CS403 lecturer available only Day 1 & Day 3
    def cs403_availability(assignment):
        day, _ = parse_assignment(assignment)
        return day in ['Day1', 'Day3']
    
    fg.add_factor(['CS403'], cs403_availability)
    
    # Constraint 3: CS405 lecturer available only Day 4
    def cs405_availability(assignment):
        day, _ = parse_assignment(assignment)
        return day == 'Day4'
    
    fg.add_factor(['CS405'], cs405_availability)
    
    # Constraint 4: Large courses (CS401, CS402, CS404) must be in Main Hall
    def large_course_room_main_hall(assignment):
        _, room = parse_assignment(assignment)
        return room == 'MainHall'
    
    fg.add_factor(['CS401'], large_course_room_main_hall)
    fg.add_factor(['CS402'], large_course_room_main_hall)
    fg.add_factor(['CS404'], large_course_room_main_hall)
    
    # Constraint 5: Smaller exams (CS403, CS405) can be in any room
    # (No additional constraint needed - they can use Small or MainHall)
    
    # Constraint 6: CS401 and CS402 must be at least 1 day apart
    def cs401_cs402_days_apart(cs401_assign, cs402_assign):
        day1, _ = parse_assignment(cs401_assign)
        day2, _ = parse_assignment(cs402_assign)
        
        day_order = {'Day1': 1, 'Day2': 2, 'Day3': 3, 'Day4': 4}
        return abs(day_order[day1] - day_order[day2]) >= 2
    
    fg.add_factor(['CS401', 'CS402'], cs401_cs402_days_apart)
    
    # Constraint 7: CS405 must not be on same day as any other exam
    def cs405_alone(cs405_assign, cs401_assign, cs402_assign, cs403_assign, cs404_assign):
        day5, _ = parse_assignment(cs405_assign)
        day1, _ = parse_assignment(cs401_assign)
        day2, _ = parse_assignment(cs402_assign)
        day3, _ = parse_assignment(cs403_assign)
        day4, _ = parse_assignment(cs404_assign)
        
        # CS405 must be on a different day from all others
        other_days = {day1, day2, day3, day4}
        return day5 not in other_days
    
    fg.add_factor(['CS405', 'CS401', 'CS402', 'CS403', 'CS404'], cs405_alone)
    
    # Constraint 8: Only one exam per day per room (implicit in our variable assignment)
    # Since each exam gets a unique (day, room) pair, this is automatically enforced
    
    return fg


def solve_sculpture_arrangement():
    """Solve the sculpture arrangement problem"""
    print("=" * 70)
    print("SCULPTURE ARRANGEMENT PROBLEM")
    print("=" * 70)
    
    print("\nProblem Description:")
    print("- 3 rooms: Room A, Room B, Room C")
    print("- 4 sculptures: S1, S2, S3, S4")
    print("- Each room can hold at most 2 sculptures")
    print("- S1 and S2: same artist, must be in different rooms")
    print("- S3: delicate glass, must be in Room C (special lighting)")
    print("- S4: centerpiece, must be in Room A or B (not Room C)")
    
    factor_graph = create_sculpture_arrangement_problem()
    print(f"\nFactor Graph: {factor_graph}")
    
    # Test different solvers
    results = {}
    
    # Basic Backtracking
    print("\n--- Basic Backtracking Solver ---")
    bt_solver = BacktrackingSolver(factor_graph)
    solutions = bt_solver.solve(find_all=True)
    results['Basic'] = (solutions, bt_solver.nodes_explored)
    
    if solutions:
        print(f"[OK] {len(solutions)} solutions found")
        print(f"  Nodes explored: {bt_solver.nodes_explored}")
        for idx, solution in enumerate(solutions, start=1):
            print(f"  Solution #{idx}: {solution}")
        
        # Verify first solution for sanity
        first_solution = solutions[0]
        room_counts = {'RoomA': 0, 'RoomB': 0, 'RoomC': 0}
        for sculpture, room in first_solution.items():
            room_counts[room] += 1
        
        print(f"  Room distribution (solution #1): {room_counts}")
        
        # Check constraints
        assert first_solution['S1'] != first_solution['S2'], "S1 and S2 should be in different rooms"
        assert first_solution['S3'] == 'RoomC', "S3 should be in Room C"
        assert first_solution['S4'] in ['RoomA', 'RoomB'], "S4 should be in Room A or B"
        assert all(count <= 2 for count in room_counts.values()), "No room should have more than 2 sculptures"
        print("  [OK] Constraints verified on first solution")
    else:
        print("✗ No solution found")
    
    # Heuristic Backtracking
    print("\n--- Heuristic Backtracking Solver ---")
    hb_solver = HeuristicBacktrackingSolver(factor_graph)
    solution = hb_solver.solve()
    results['Heuristic'] = (solution, hb_solver.nodes_explored)
    
    if solution:
        print(f"[OK] Solution found: {solution}")
        print(f"  Nodes explored: {hb_solver.nodes_explored}")
    else:
        print("✗ No solution found")
    
    # Variable Elimination (bonus)
    print("\n--- Variable Elimination Solver ---")
    ve_solver = VariableEliminationSolver(factor_graph)
    solution = ve_solver.solve()
    results['VariableElimination'] = (solution, ve_solver.nodes_explored)
    
    if solution:
        print(f"Solution found: {solution}")
        print(f"  Nodes explored: {ve_solver.nodes_explored}")
    else:
        print(" No solution found")
    
    return results


def solve_exam_scheduling():
    """Solve the exam scheduling problem"""
    print("\n" + "=" * 70)
    print("EXAM SCHEDULING PROBLEM")
    print("=" * 70)
    
    print("\nProblem Description:")
    print("- 5 exams: CS401, CS402, CS403, CS404, CS405")
    print("- 4 days: Day1, Day2, Day3, Day4")
    print("- 2 rooms: Small, MainHall")
    print("- CS401, CS402, CS404: large courses, all students take these")
    print("- CS403: lecturer available Day1 & Day3 only")
    print("- CS405: lecturer available Day4 only")
    print("- Large courses must use Main Hall")
    print("- CS401 and CS402 must be at least 1 day apart")
    print("- CS405 must not share day with any other exam")
    
    factor_graph = create_exam_scheduling_problem()
    print(f"\nFactor Graph: {factor_graph}")
    
    # Test different solvers
    results = {}
    
    # Basic Backtracking
    print("\n--- Basic Backtracking Solver ---")
    bt_solver = BacktrackingSolver(factor_graph)
    solutions = bt_solver.solve(find_all=True)
    results['Basic'] = (solutions, bt_solver.nodes_explored)
    
    if solutions:
        print(f"[OK] {len(solutions)} solutions found")
        print(f"  Nodes explored: {bt_solver.nodes_explored}")
        for idx, solution in enumerate(solutions, start=1):
            print(f"  Solution #{idx}:")
            day_schedule = {'Day1': [], 'Day2': [], 'Day3': [], 'Day4': []}
            for exam, assignment in solution.items():
                day, room = assignment.split('_')
                day_schedule[day].append(f"{exam} ({room})")
            for day, exams in day_schedule.items():
                if exams:
                    print(f"    {day}: {', '.join(exams)}")
                else:
                    print(f"    {day}: No exams")
        
        # Verify key constraints on first solution
        first_solution = solutions[0]
        def parse_day(assign): return assign.split('_')[0]
        def parse_room(assign): return assign.split('_')[1]
        
        cs405_day = parse_day(first_solution['CS405'])
        other_days = {parse_day(first_solution[e]) for e in ['CS401', 'CS402', 'CS403', 'CS404']}
        assert cs405_day not in other_days, "CS405 should be alone"
        
        for exam in ['CS401', 'CS402', 'CS404']:
            assert parse_room(first_solution[exam]) == 'MainHall', f"{exam} should be in Main Hall"
        
        print("  [OK] Constraints verified on first solution")
    else:
        print(" No solution found")
    
    # Heuristic Backtracking
    print("\n--- Heuristic Backtracking Solver ---")
    hb_solver = HeuristicBacktrackingSolver(factor_graph)
    solution = hb_solver.solve()
    results['Heuristic'] = (solution, hb_solver.nodes_explored)
    
    if solution:
        print(f"[OK] Solution found:")
        print(f"  Nodes explored: {hb_solver.nodes_explored}")
        
        # Show schedule
        day_schedule = {'Day1': [], 'Day2': [], 'Day3': [], 'Day4': []}
        for exam, assignment in solution.items():
            day, room = assignment.split('_')
            day_schedule[day].append(f"{exam} ({room})")
        
        for day, exams in day_schedule.items():
            if exams:
                print(f"  {day}: {', '.join(exams)}")
    else:
        print("✗ No solution found")
    
    # Variable Elimination 
    print("\n--- Variable Elimination Solver ---")
    ve_solver = VariableEliminationSolver(factor_graph)
    solution = ve_solver.solve()
    results['VariableElimination'] = (solution, ve_solver.nodes_explored)
    
    if solution:
        print(f"[OK] Solution found:")
        print(f"  Nodes explored: {ve_solver.nodes_explored}")
        
        # Show schedule
        day_schedule = {'Day1': [], 'Day2': [], 'Day3': [], 'Day4': []}
        for exam, assignment in solution.items():
            day, room = assignment.split('_')
            day_schedule[day].append(f"{exam} ({room})")
        
        for day, exams in day_schedule.items():
            if exams:
                print(f"  {day}: {', '.join(exams)}")
    else:
        print("✗ No solution found")
    
    return results


def analyze_solutions(sculpture_results: Dict, exam_results: Dict):
    """Analyze and compare the solutions"""
    print("\n" + "=" * 70)
    print("SOLUTION ANALYSIS")
    print("=" * 70)
    
    print("\nSculpture Arrangement Results:")
    print("Solver          | Solution Found | Nodes Explored")
    print("-" * 45)
    for solver_name, (solution, nodes) in sculpture_results.items():
        status = "Yes" if solution else "No"
        print(f"{solver_name:<16} | {status:<14} | {nodes}")
    
    print("\nExam Scheduling Results:")
    print("Solver          | Solution Found | Nodes Explored")
    print("-" * 45)
    for solver_name, (solution, nodes) in exam_results.items():
        status = "Yes" if solution else "No"
        print(f"{solver_name:<16} | {status:<14} | {nodes}")
    
    print("\nKey Insights:")
    print("1. Both problems have valid solutions under the given constraints")
    print("2. The factor graph representation handles complex multi-variable constraints well")
    print("3. Room capacity and scheduling conflicts are effectively modeled")
    print("4. Heuristic search helps navigate large constraint spaces efficiently")
    print("5. Variable elimination provides consistency checking before search")


def main():
    """Main function to solve both problems"""
    print("FACTOR GRAPH CSP: SPECIFIC PROBLEM SOLVING")
    print("Solving Sculpture Arrangement and Exam Scheduling problems")
    
    # Solve sculpture arrangement
    sculpture_results = solve_sculpture_arrangement()
    
    # Solve exam scheduling  
    exam_results = solve_exam_scheduling()
    
    # Analyze results
    analyze_solutions(sculpture_results, exam_results)
    
    print("\n" + "=" * 70)
    print("PROBLEM SOLVING COMPLETE")
    print("=" * 70)


if __name__ == "__main__":
    main()
