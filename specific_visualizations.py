"""
Visualization for specific CSP problems: Sculpture Arrangement and Exam Scheduling
"""

import matplotlib.pyplot as plt
import matplotlib.patches as patches
from typing import Dict, Any
import numpy as np


def visualize_sculpture_arrangement(solution: Dict[str, str], 
                                   title: str = "Sculpture Arrangement Solution",
                                   save_path: str = None):
    """Visualize the sculpture arrangement in gallery rooms"""
    
    fig, ax = plt.subplots(figsize=(12, 8))
    
    # Define room positions and colors
    room_positions = {
        'RoomA': (2, 4),
        'RoomB': (6, 4), 
        'RoomC': (4, 1)
    }
    
    room_colors = {
        'RoomA': '#E3F2FD',
        'RoomB': '#F3E5F5',
        'RoomC': '#E8F5E8'
    }
    
    sculpture_colors = {
        'S1': '#FF6B6B',
        'S2': '#4ECDC4', 
        'S3': '#45B7D1',
        'S4': '#96CEB4'
    }
    
    # Draw rooms
    for room_name, (x, y) in room_positions.items():
        color = room_colors[room_name]
        rect = patches.Rectangle((x-1.5, y-1), 3, 2, 
                                linewidth=2, edgecolor='black', 
                                facecolor=color, alpha=0.7)
        ax.add_patch(rect)
        ax.text(x, y+1.3, room_name, ha='center', va='center', 
                fontsize=14, fontweight='bold')
    
    # Place sculptures in rooms
    room_sculptures = {'RoomA': [], 'RoomB': [], 'RoomC': []}
    for sculpture, room in solution.items():
        room_sculptures[room].append(sculpture)
    
    # Draw sculptures
    for room_name, sculptures in room_sculptures.items():
        x, y = room_positions[room_name]
        
        if len(sculptures) == 1:
            # Center single sculpture
            sculp = sculptures[0]
            circle = patches.Circle((x, y-0.2), 0.4, 
                                   color=sculpture_colors[sculp], 
                                   alpha=0.8, edgecolor='black', linewidth=2)
            ax.add_patch(circle)
            ax.text(x, y-0.2, sculp, ha='center', va='center', 
                    fontsize=12, fontweight='bold', color='white')
        elif len(sculptures) == 2:
            # Place two sculptures side by side
            for i, sculp in enumerate(sculptures):
                sculp_x = x + (i-0.5) * 0.8
                circle = patches.Circle((sculp_x, y-0.2), 0.35, 
                                       color=sculpture_colors[sculp], 
                                       alpha=0.8, edgecolor='black', linewidth=2)
                ax.add_patch(circle)
                ax.text(sculp_x, y-0.2, sculp, ha='center', va='center', 
                        fontsize=11, fontweight='bold', color='white')
    
    # Add legend for sculptures
    legend_elements = []
    for sculp, color in sculpture_colors.items():
        legend_elements.append(patches.Patch(color=color, label=sculp))
    
    ax.legend(handles=legend_elements, loc='upper left', bbox_to_anchor=(0.02, 0.98))
    
    # Add constraints text
    constraints_text = (
        "Constraints:\n"
        "• Each room: max 2 sculptures\n"
        "• S1 & S2: different rooms (same artist)\n"
        "• S3: Room C only (delicate glass)\n"
        "• S4: Room A or B (centerpiece)"
    )
    ax.text(0.02, 0.02, constraints_text, transform=ax.transAxes, 
            fontsize=10, verticalalignment='bottom',
            bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))
    
    ax.set_xlim(0, 8)
    ax.set_ylim(0, 6)
    ax.set_aspect('equal')
    ax.set_title(title, fontsize=16, fontweight='bold')
    ax.axis('off')
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
    
    plt.show()


def visualize_exam_scheduling(solution: Dict[str, str], 
                             title: str = "Exam Scheduling Solution",
                             save_path: str = None):
    """Visualize the exam schedule as a timeline"""
    
    # Parse solution
    def parse_assignment(assignment: str):
        day, room = assignment.split('_')
        return day, room
    
    # Organize by day
    day_schedule = {'Day1': [], 'Day2': [], 'Day3': [], 'Day4': []}
    for exam, assignment in solution.items():
        day, room = parse_assignment(assignment)
        day_schedule[day].append((exam, room))
    
    # Sort by room within each day
    for day in day_schedule:
        day_schedule[day].sort(key=lambda x: x[1])  # MainHall first, then Small
    
    # Create visualization
    fig, ax = plt.subplots(figsize=(14, 8))
    
    # Define colors
    room_colors = {
        'MainHall': '#3498db',
        'Small': '#e74c3c'
    }
    
    exam_colors = {
        'CS401': '#2ecc71',
        'CS402': '#f39c12', 
        'CS403': '#9b59b6',
        'CS404': '#1abc9c',
        'CS405': '#e67e22'
    }
    
    # Draw timeline
    y_positions = {'MainHall': 2, 'Small': 1}
    
    for day_idx, (day, exams) in enumerate(day_schedule.items()):
        x_base = day_idx * 3.5
        
        # Draw day label
        ax.text(x_base + 1.75, 3.5, day, ha='center', va='center', 
                fontsize=14, fontweight='bold')
        
        # Draw room lanes
        for room, y_pos in y_positions.items():
            # Draw room background
            rect = patches.Rectangle((x_base, y_pos - 0.3), 3.5, 0.6,
                                    facecolor=room_colors[room], alpha=0.3,
                                    edgecolor='black', linewidth=1)
            ax.add_patch(rect)
            
            # Draw room label
            ax.text(x_base - 0.2, y_pos, room, ha='right', va='center',
                    fontsize=10, fontweight='bold')
        
        # Draw exams
        for exam_idx, (exam, room) in enumerate(exams):
            y_pos = y_positions[room]
            
            # Exam rectangle
            exam_rect = patches.Rectangle((x_base + 0.2 + exam_idx * 1.6, y_pos - 0.25), 
                                         1.4, 0.5,
                                         facecolor=exam_colors[exam], alpha=0.8,
                                         edgecolor='black', linewidth=2)
            ax.add_patch(exam_rect)
            
            # Exam text
            ax.text(x_base + 0.9 + exam_idx * 1.6, y_pos, exam, 
                   ha='center', va='center', fontsize=10, fontweight='bold')
    
    # Add legend
    legend_elements = []
    for exam, color in exam_colors.items():
        legend_elements.append(patches.Patch(color=color, label=exam))
    
    ax.legend(handles=legend_elements, loc='upper right', bbox_to_anchor=(0.98, 0.98))
    
    # Add constraints text
    constraints_text = (
        "Constraints:\n"
        "• CS401, CS402, CS404: Main Hall only\n"
        "• CS403: Day1 or Day3 only\n"
        "• CS405: Day4 only\n"
        "• CS401 & CS402: ≥1 day apart\n"
        "• CS405: alone on Day4"
    )
    ax.text(0.02, 0.02, constraints_text, transform=ax.transAxes,
            fontsize=10, verticalalignment='bottom',
            bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))
    
    ax.set_xlim(-0.5, 14)
    ax.set_ylim(0.5, 4)
    ax.set_title(title, fontsize=16, fontweight='bold')
    ax.set_xlabel('Timeline', fontsize=12)
    ax.set_ylabel('Rooms', fontsize=12)
    ax.grid(True, alpha=0.3)
    
    # Remove y-axis ticks
    ax.set_yticks([])
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
    
    plt.show()


def create_comparison_chart(sculpture_results: Dict, exam_results: Dict):
    """Create performance comparison chart for both problems"""
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))
    
    # Sculpture arrangement results
    sculpture_solvers = list(sculpture_results.keys())
    sculpture_nodes = [sculpture_results[solver][1] for solver in sculpture_solvers]
    
    bars1 = ax1.bar(sculpture_solvers, sculpture_nodes, 
                    color=['skyblue', 'lightcoral'], alpha=0.8)
    ax1.set_title('Sculpture Arrangement - Nodes Explored')
    ax1.set_ylabel('Number of Nodes')
    ax1.set_ylim(0, max(sculpture_nodes) * 1.2)
    
    # Add value labels on bars
    for bar, nodes in zip(bars1, sculpture_nodes):
        height = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width()/2., height,
                f'{nodes}', ha='center', va='bottom', fontweight='bold')
    
    # Exam scheduling results
    exam_solvers = list(exam_results.keys())
    exam_nodes = [exam_results[solver][1] for solver in exam_solvers]
    
    bars2 = ax2.bar(exam_solvers, exam_nodes,
                    color=['skyblue', 'lightcoral'], alpha=0.8)
    ax2.set_title('Exam Scheduling - Nodes Explored')
    ax2.set_ylabel('Number of Nodes')
    ax2.set_ylim(0, max(exam_nodes) * 1.2)
    
    # Add value labels on bars
    for bar, nodes in zip(bars2, exam_nodes):
        height = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width()/2., height,
                f'{nodes}', ha='center', va='bottom', fontweight='bold')
    
    plt.suptitle('CSP Solver Performance Comparison', fontsize=16, fontweight='bold')
    plt.tight_layout()
    plt.show()


def main():
    """Main visualization function"""
    from specific_problems import create_sculpture_arrangement_problem, create_exam_scheduling_problem
    from factor_graph import HeuristicBacktrackingSolver
    
    print("Creating visualizations for specific CSP problems...")
    
    # Solve sculpture arrangement
    print("1. Solving sculpture arrangement problem...")
    sculpture_fg = create_sculpture_arrangement_problem()
    sculpture_solver = HeuristicBacktrackingSolver(sculpture_fg)
    sculpture_solution = sculpture_solver.solve()
    
    if sculpture_solution:
        print(f"   Solution: {sculpture_solution}")
        visualize_sculpture_arrangement(sculpture_solution, 
                                       "Art Gallery Sculpture Arrangement")
    
    # Solve exam scheduling
    print("2. Solving exam scheduling problem...")
    exam_fg = create_exam_scheduling_problem()
    exam_solver = HeuristicBacktrackingSolver(exam_fg)
    exam_solution = exam_solver.solve()
    
    if exam_solution:
        print(f"   Solution found with {exam_solver.nodes_explored} nodes explored")
        visualize_exam_scheduling(exam_solution, 
                                "CS Department Exam Scheduling")
    
    print("Visualizations complete!")


if __name__ == "__main__":
    main()
