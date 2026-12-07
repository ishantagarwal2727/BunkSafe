"""
visualizer.py - Visualization Module for Smart Academic Attendance Simulator
Activity 7: Data visualization with matplotlib
Creates PNG charts for attendance report and credit impact analysis
"""

import matplotlib
matplotlib.use('Agg')  # Headless backend - critical for terminal environments
import matplotlib.pyplot as plt
import numpy as np
from typing import List

from models import Course, TheoryCourse, LabCourse


def plot_attendance_chart(courses: List[Course], filename: str = "attendance_report.png") -> str:
    """
    Plot attendance bar chart with threshold markers.
    Shows attendance percentage for each course with color-coded risk levels.

    Args:
        courses: List of Course objects
        filename: Output PNG filename

    Returns:
        Path to saved chart file
    """
    if not courses:
        print("No courses to plot")
        return ""

    # Extract data
    course_codes = [c.course_code for c in courses]
    attendances = [c.attendance_percentage() for c in courses]

    # Determine colors based on risk status
    colors = []
    for course in courses:
        attendance = course.attendance_percentage()
        threshold = course.threshold

        # Different thresholds for theory vs lab
        if isinstance(course, LabCourse):
            if attendance >= 80:
                colors.append('#2ecc71')  # Green - SAFE
            elif attendance >= 72:
                colors.append('#f1c40f')   # Yellow - BORDERLINE
            else:
                colors.append('#e74c3c')   # Red - DETENTION RISK
        else:  # TheoryCourse
            if attendance >= 75:
                colors.append('#2ecc71')  # Green - SAFE
            elif attendance >= 67.5:
                colors.append('#f1c40f')   # Yellow - BORDERLINE
            else:
                colors.append('#e74c3c')   # Red - DETENTION RISK

    # Create figure
    fig, ax = plt.subplots(figsize=(12, 6))

    # Create bar chart
    x_pos = np.arange(len(course_codes))
    bars = ax.bar(x_pos, attendances, color=colors, edgecolor='black', linewidth=1.2)

    # Add threshold lines
    # Theory threshold: 75%
    ax.axhline(y=75, color='red', linestyle='--', linewidth=2, label='Theory Threshold (75%)')
    # Lab threshold: 80%
    ax.axhline(y=80, color='orange', linestyle='--', linewidth=2, label='Lab Threshold (80%)')

    # Customize chart
    ax.set_xlabel('Course Code', fontsize=12, fontweight='bold')
    ax.set_ylabel('Attendance Percentage (%)', fontsize=12, fontweight='bold')
    ax.set_title('Attendance Report - Risk Visualization', fontsize=14, fontweight='bold')
    ax.set_xticks(x_pos)
    ax.set_xticklabels(course_codes, rotation=0, ha='center')
    ax.set_ylim(0, 105)
    ax.legend(loc='upper right', fontsize=10)

    # Add value labels on bars
    for bar, attendance in zip(bars, attendances):
        height = bar.get_height()
        ax.annotate(f'{attendance:.1f}%',
                    xy=(bar.get_x() + bar.get_width() / 2, height),
                    xytext=(0, 3),
                    textcoords="offset points",
                    ha='center', va='bottom',
                    fontsize=10, fontweight='bold')

    # Add grid for readability
    ax.yaxis.grid(True, linestyle='--', alpha=0.7)
    ax.set_axisbelow(True)

    # Adjust layout
    plt.tight_layout()

    # Save figure
    plt.savefig(filename, dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()

    return filename


def plot_cgpa_impact(courses: List[Course], filename: str = "credit_impact.png") -> str:
    """
    Plot CGPA credit impact scatter chart.
    Shows relationship between credits, grade points, and attendance.

    Args:
        courses: List of Course objects
        filename: Output PNG filename

    Returns:
        Path to saved chart file
    """
    if not courses:
        print("No courses to plot")
        return ""

    # Extract data
    credits = [c.credits for c in courses]
    grade_points = [c.calculate_grade_point() for c in courses]
    attendances = [c.attendance_percentage() for c in courses]
    course_codes = [c.course_code for c in courses]

    # Determine point sizes based on attendance (larger = higher attendance)
    sizes = [a * 2 for a in attendances]  # Scale for visibility

    # Create figure
    fig, ax = plt.subplots(figsize=(12, 8))

    # Color coding based on risk
    colors = []
    for course in courses:
        attendance = course.attendance_percentage()
        if attendance >= course.threshold:
            colors.append('#2ecc71')  # Green - Safe
        else:
            colors.append('#e74c3c')   # Red - At Risk

    # Create scatter plot
    scatter = ax.scatter(credits, grade_points, s=sizes, c=colors,
                         edgecolors='black', linewidths=1.5, alpha=0.8)

    # Annotate each point with course code
    for i, (c, gp, att) in enumerate(zip(course_codes, grade_points, attendances)):
        ax.annotate(c, (credits[i], grade_points[i]),
                    xytext=(5, 5), textcoords='offset points',
                    fontsize=10, fontweight='bold')

    # Customize chart
    ax.set_xlabel('Credits (Weight)', fontsize=12, fontweight='bold')
    ax.set_ylabel('Grade Point (0-10 scale)', fontsize=12, fontweight='bold')
    ax.set_title('CGPA Credit Impact Analysis\n(Bubble size = Attendance %)', fontsize=14, fontweight='bold')

    # Set axis limits
    ax.set_xlim(0, max(credits) + 1)
    ax.set_ylim(0, 11)

    # Add grid
    ax.grid(True, linestyle='--', alpha=0.7)

    # Add legend
    from matplotlib.patches import Patch
    legend_elements = [
        Patch(facecolor='#2ecc71', edgecolor='black', label='Safe (At/Above Threshold)'),
        Patch(facecolor='#e74c3c', edgecolor='black', label='At Risk (Below Threshold)')
    ]
    ax.legend(handles=legend_elements, loc='upper right', fontsize=10)

    # Add annotation box with stats
    total_credits = sum(credits)
    total_grade_points = sum(c * g for c, g in zip(credits, grade_points))
    current_sgpa = total_grade_points / total_credits if total_credits > 0 else 0

    textstr = f'Current SGPA: {current_sgpa:.2f}\nTotal Credits: {total_credits}'
    props = dict(boxstyle='round', facecolor='wheat', alpha=0.5)
    ax.text(0.02, 0.98, textstr, transform=ax.transAxes, fontsize=10,
            verticalalignment='top', bbox=props)

    # Adjust layout
    plt.tight_layout()

    # Save figure
    plt.savefig(filename, dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()

    return filename


def plot_risk_pie_chart(courses: List[Course], filename: str = "risk_distribution.png") -> str:
    """
    Plot pie chart showing risk distribution across courses.

    Args:
        courses: List of Course objects
        filename: Output PNG filename

    Returns:
        Path to saved chart file
    """
    if not courses:
        print("No courses to plot")
        return ""

    from collections import Counter

    # Count risk statuses
    from analyzer import evaluate_attendance_risk
    statuses = [evaluate_attendance_risk(c)['status'] for c in courses]
    status_counts = Counter(statuses)

    # Colors
    colors = {'SAFE': '#2ecc71', 'BORDERLINE': '#f1c40f', 'DETENTION RISK': '#e74c3c'}
    labels = list(status_counts.keys())
    sizes = list(status_counts.values())
    bar_colors = [colors.get(label, '#95a5a6') for label in labels]

    # Create pie chart
    fig, ax = plt.subplots(figsize=(8, 6))
    wedges, texts, autotexts = ax.pie(sizes, labels=labels, colors=bar_colors,
                                       autopct='%1.1f%%', startangle=90,
                                       explode=[0.05] * len(sizes))

    ax.set_title('Attendance Risk Distribution', fontsize=14, fontweight='bold')

    # Equal aspect ratio
    ax.axis('equal')

    # Save figure
    plt.savefig(filename, dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()

    return filename


if __name__ == "__main__":
    # Test the visualizer module
    from models import create_course_from_dict
    import csv

    print("Testing visualizer module...")

    # Load sample data manually for testing
    courses = []
    with open('sample_data.csv', 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            course = create_course_from_dict(row)
            courses.append(course)

    # Generate charts
    print("\nGenerating attendance chart...")
    chart1 = plot_attendance_chart(courses)
    print(f"Saved: {chart1}")

    print("\nGenerating CGPA impact chart...")
    chart2 = plot_cgpa_impact(courses)
    print(f"Saved: {chart2}")

    print("\nGenerating risk distribution pie chart...")
    chart3 = plot_risk_pie_chart(courses)
    print(f"Saved: {chart3}")

    print("\nVisualizer module test complete!")
    print("All charts generated successfully!")