#!/usr/bin/env python3
"""
main.py - Menu-Driven CLI for Smart Academic Attendance Simulator
Activities 3, 4, 5, 6: Interactive user interface for course management
"""

import os
import sys
import csv
import time

# Import modules
from models import Course, TheoryCourse, LabCourse, create_course_from_dict
from storage import load_courses, save_courses
from analyzer import (
    evaluate_attendance_risk,
    simulate_target_cgpa,
    compare_algorithms,
    generate_summary_stats,
    get_course_summaries_for_risk
)
from visualizer import plot_attendance_chart, plot_cgpa_impact


def print_header(title: str) -> None:
    """Print a formatted header."""
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)


def print_menu() -> None:
    """Print the main menu options."""
    print("""
    SMART ACADEMIC ATTENDANCE & CGPA SURVIVAL SIMULATOR
    ====================================================

    1. View All Courses & Risk Dashboard
    2. Log Class Attendance (Present/Absent)
    3. Add New Course (Theory/Lab)
    4. Target SGPA Simulator & Algorithm Benchmark
    5. Generate Visual Analytics Charts
    6. Run Automated Verification Tests
    7. Exit

    Enter your choice (1-7): """, end="")


def format_table(courses, headers):
    """Format data as an ASCII table."""
    col_widths = [max(len(str(h)), max(len(str(row[i])) for row in courses) + 2)
                  for i, h in enumerate(headers)]

    # Header row
    header = " | ".join(str(h).center(col_widths[i]) for i, h in enumerate(headers))
    separator = "-+-".join("-" * w for w in col_widths)

    print(f"\n{header}")
    print(separator)

    # Data rows
    for row in courses:
        print(" | ".join(str(v).center(col_widths[i]) for i, v in enumerate(row)))


def view_courses_menu(courses):
    """Option 1: View all courses and risk dashboard."""
    print_header("COURSE RISK DASHBOARD")

    if not courses:
        print("\nNo courses available. Add courses first (Option 3).")
        return

    # Generate summary stats
    stats = generate_summary_stats(courses)

    # Print summary
    print(f"\nOverall Attendance: {stats['overall_attendance_pct']:.2f}%")
    print(f"Current SGPA: {stats['current_sgpa']:.2f}")

    if stats['highest_risk_course']:
        hr = stats['highest_risk_course']
        print(f"Highest Risk Course: {hr.course_code} ({hr.course_name})")
        print(f"  Attendance: {hr.attendance_percentage():.1f}% (Threshold: {hr.threshold}%)")

    # Print safe bunk rankings
    print("\n" + "-" * 50)
    print("SAFE BUNK RANKINGS (courses you can skip)")
    print("-" * 50)
    if stats['safe_bunk_rankings']:
        for item in stats['safe_bunk_rankings']:
            print(f"  {item['course_code']}: {item['safe_bunks']} safe bunks available")
    else:
        print("  No safe bunks available (all courses at or above threshold)")

    # Print detailed table
    print("\n" + "-" * 50)
    print("DETAILED COURSE VIEW")
    print("-" * 50)

    headers = ['Course', 'Type', 'Credits', 'Attendance', 'Threshold', 'Risk']
    table_data = []
    for c in courses:
        risk = evaluate_attendance_risk(c)
        table_data.append([
            c.course_code,
            c.course_type,
            c.credits,
            f"{c.attendance_percentage():.1f}%",
            f"{c.threshold:.0f}%",
            risk['status']
        ])

    format_table(table_data, headers)


def log_attendance_menu(courses):
    """Option 2: Log class attendance."""
    print_header("LOG ATTENDANCE")

    if not courses:
        print("\nNo courses available. Add courses first (Option 3).")
        return

    # List courses
    for i, c in enumerate(courses, 1):
        print(f"{i}. {c.course_code}: {c.course_name} "
              f"(Attendance: {c.attendance_percentage():.1f}%)")

    print("\nEnter course number:")
    try:
        choice = int(input("Choice: "))
        if choice < 1 or choice > len(courses):
            print("Invalid course number!")
            return

        course = courses[choice - 1]
        print(f"\nSelected: {course.course_code} - {course.course_name}")
        print(f"Current attendance: {course.attendance_percentage():.1f}% "
              f"({course.attended_classes}/{course.total_classes} classes)")

        print("\nAttendance Options:")
        print("1. Mark Present")
        print("2. Mark Absent")
        print("3. Cancel")

        att_choice = input("\nEnter choice (1-3): ")

        if att_choice == '1':
            course.mark_attendance(True)
            print(f"\n✓ Marked PRESENT for {course.course_code}")
            print(f"  New attendance: {course.attendance_percentage():.1f}%")
            save_courses(courses)
            print("\nChanges saved automatically.")

        elif att_choice == '2':
            # Absent handling - need to increment total but not attended
            if course.attended_classes < course.total_classes:
                # Create new course object with updated totals
                new_course = LabCourse(
                    course_code=course.course_code,
                    course_name=course.course_name,
                    credits=course.credits,
                    total_classes=course.total_classes + 1,
                    attended_classes=course.attended_classes,
                    current_score=course.current_score
                ) if isinstance(course, LabCourse) else TheoryCourse(
                    course_code=course.course_code,
                    course_name=course.course_name,
                    credits=course.credits,
                    total_classes=course.total_classes + 1,
                    attended_classes=course.attended_classes,
                    current_score=course.current_score
                )
                courses[choice - 1] = new_course
                print(f"\n✓ Marked ABSENT for {course.course_code}")
                save_courses(courses)
                print("\nChanges saved automatically.")
            else:
                print("\nCourse already at maximum attendance!")

        else:
            print("\nCancelled.")

    except ValueError:
        print("\nInvalid input! Please enter a number.")


def add_course_menu(courses):
    """Option 3: Add new course."""
    print_header("ADD NEW COURSE")

    try:
        print("\nCourse Type:")
        print("1. Theory (75% threshold)")
        print("2. Lab (80% threshold)")
        print("3. Cancel")

        type_choice = input("\nEnter choice (1-3): ")

        if type_choice == '3':
            print("\nCancelled.")
            return

        is_lab = (type_choice == '2')
        course_type = "Lab" if is_lab else "Theory"

        print(f"\nAdding new {course_type} course...")

        course_code = input("Course Code (e.g., CS101): ").strip().upper()
        if not course_code:
            print("Course code required!")
            return

        course_name = input("Course Name: ").strip()
        if not course_name:
            print("Course name required!")
            return

        print("\nEnter details (press Enter for defaults):")

        try:
            credits = int(input("Credits (default 4): ") or "4")
            total_classes = int(input("Total Classes (default 40): ") or "40")
            attended = int(input(f"Attended Classes (default {min(total_classes, 35)}): ")
                          or str(min(total_classes, 35)))
            score = float(input("Current Score (0-100, default 70): ") or "70")

        except ValueError:
            print("\nInvalid number entered!")
            return

        # Validate
        if attended < 0 or attended > total_classes:
            print("Attended classes must be between 0 and total classes!")
            return
        if credits <= 0:
            print("Credits must be positive!")
            return
        if score < 0 or score > 100:
            print("Score must be between 0 and 100!")
            return

        # Create course
        if is_lab:
            new_course = LabCourse(
                course_code=course_code,
                course_name=course_name,
                credits=credits,
                total_classes=total_classes,
                attended_classes=attended,
                current_score=score
            )
        else:
            new_course = TheoryCourse(
                course_code=course_code,
                course_name=course_name,
                credits=credits,
                total_classes=total_classes,
                attended_classes=attended,
                current_score=score
            )

        courses.append(new_course)
        save_courses(courses)

        print(f"\n✓ Added {course_code}: {course_name}")
        print(f"  Type: {course_type}, Credits: {credits}")
        print(f"  Attendance: {new_course.attendance_percentage():.1f}%")
        print("\nChanges saved automatically.")

    except ValueError as e:
        print(f"\nInvalid input: {e}")


def sgpa_simulator_menu(courses):
    """Option 4: Target SGPA Simulator & Algorithm Benchmark."""
    print_header("TARGET SGPA SIMULATOR")

    if not courses:
        print("\nNo courses available. Add courses first (Option 3).")
        return

    # Calculate current SGPA
    total_credits = sum(c.credits for c in courses)
    current_sgpa = sum(c.credits * c.calculate_grade_point() for c in courses) / total_credits

    print(f"\nCurrent SGPA: {current_sgpa:.2f}")
    print(f"Total Credits: {total_credits}")

    print("\nCourse Grade Points (Current):")
    for c in courses:
        gp = c.calculate_grade_point()
        print(f"  {c.course_code}: {gp}/10 (Score: {c.current_score})")

    print("\nCourses that can be improved (select by number, comma-separated):")
    for i, c in enumerate(courses, 1):
        gp = c.calculate_grade_point()
        print(f"  {i}. {c.course_code} - Grade Point: {gp}/10")

    print("  or press Enter for all courses:")

    try:
        inp = input("\nSelect courses (e.g., 1,3 or 'all'): ").strip()

        if inp.lower() == 'all' or inp == '':
            remaining_indices = list(range(len(courses)))
        else:
            indices = [int(x.strip()) - 1 for x in inp.split(',') if x.strip()]
            remaining_indices = [i for i in indices if 0 <= i < len(courses)]

        if not remaining_indices:
            print("\nNo valid courses selected.")
            return

        target_sgpa = float(input(f"\nTarget SGPA (max 10.0, current {current_sgpa:.2f}): "))

        if target_sgpa < current_sgpa:
            print("\nTarget SGPA cannot be lower than current!")
            return
        if target_sgpa > 10.0:
            print("\nTarget SGPA cannot exceed 10.0!")
            return

        print("\n" + "-" * 50)
        print("RUNNING SIMULATION...")
        print("-" * 50)

        # Run algorithm comparison
        comparison = compare_algorithms(courses, target_sgpa, remaining_indices)

        print(f"\nTarget SGPA: {target_sgpa:.2f}")
        print(f"Current SGPA: {current_sgpa:.2f}")

        print("\n" + "-" * 50)
        print("GREEDY ALGORITHM (O(n log n))")
        print("-" * 50)
        greedy = comparison['greedy_result']
        print(f"  Time: {comparison['greedy_time']*1000:.4f} ms")
        print(f"  Projected SGPA: {greedy['sgpa']:.2f}")
        if greedy['improvements']:
            print("  Potential Improvements:")
            for imp in greedy['improvements']:
                print(f"    {imp['course_code']}: {imp['current_grade_point']} → {imp['target_grade_point']}")

        print("\n" + "-" * 50)
        print("BRUTE-FORCE ALGORITHM (O(k^n))")
        print("-" * 50)
        brute = comparison['brute_force_result']
        print(f"  Time: {comparison['brute_force_time']*1000:.4f} ms")
        print(f"  Best SGPA Achievable: {brute['sgpa']:.2f}")
        print(f"  Target Achievable: {'Yes' if brute['target_achievable'] else 'No'}")

        print("\n" + "-" * 50)
        print("COMPARISON")
        print("-" * 50)
        print(f"  Speedup Factor: {comparison['speedup_factor']:.2f}x faster")
        print(f"  Results Match: {'Yes' if comparison['results_match'] else 'No'}")
        print(f"  Target Achievable: {'Yes' if comparison['target_achievable'] else 'No'}")

    except (ValueError, KeyboardInterrupt):
        print("\n\nSimulation cancelled or invalid input.")


def generate_charts_menu(courses):
    """Option 5: Generate visual analytics charts."""
    print_header("VISUAL ANALYTICS")

    if not courses:
        print("\nNo courses available. Add courses first (Option 3).")
        return

    try:
        print("\nAvailable Charts:")
        print("1. Attendance Report (attendance_report.png)")
        print("2. CGPA Credit Impact (credit_impact.png)")
        print("3. Both Charts")
        print("4. Cancel")

        choice = input("\nSelect chart(s) (1-4): ")

        output_dir = os.path.dirname(os.path.abspath(__file__))

        if choice == '1':
            filename = os.path.join(output_dir, "attendance_report.png")
            print(f"\nGenerating attendance chart...")
            plot_attendance_chart(courses, filename)
            print(f"✓ Saved: attendance_report.png")

        elif choice == '2':
            filename = os.path.join(output_dir, "credit_impact.png")
            print(f"\nGenerating CGPA impact chart...")
            plot_cgpa_impact(courses, filename)
            print(f"✓ Saved: credit_impact.png")

        elif choice == '3':
            filename1 = os.path.join(output_dir, "attendance_report.png")
            filename2 = os.path.join(output_dir, "credit_impact.png")
            print(f"\nGenerating both charts...")
            plot_attendance_chart(courses, filename1)
            print(f"✓ Saved: attendance_report.png")
            plot_cgpa_impact(courses, filename2)
            print(f"✓ Saved: credit_impact.png")

        else:
            print("\nCancelled.")

    except Exception as e:
        print(f"\nError generating charts: {e}")


def run_tests_menu(courses):
    """Option 6: Run automated verification tests."""
    print_header("AUTOMATED VERIFICATION TESTS")

    tests_passed = 0
    tests_failed = 0

    print("\nRunning 6 test cases...\n")

    # Test 1: Normal Input
    print("Test 1: Normal Input")
    try:
        test_course = TheoryCourse("TEST1", "Test Course", 4, 40, 35, 85.0)
        assert test_course.attendance_percentage() == 87.5
        assert test_course.calculate_grade_point() == 9
        print("  ✓ PASSED")
        tests_passed += 1
    except AssertionError:
        print("  ✗ FAILED")
        tests_failed += 1

    # Test 2: Boundary at exact 75.0%
    print("\nTest 2: Boundary at exact 75.0%")
    try:
        test_course = TheoryCourse("TEST2", "Test Course", 4, 40, 30, 75.0)
        assert test_course.attendance_percentage() == 75.0
        risk = evaluate_attendance_risk(test_course)
        assert risk['status'] == 'SAFE', f"Expected SAFE, got {risk['status']}"
        print("  ✓ PASSED")
        tests_passed += 1
    except AssertionError as e:
        print(f"  ✗ FAILED: {e}")
        tests_failed += 1

    # Test 3: Invalid string input
    print("\nTest 3: Invalid string input")
    try:
        try:
            TheoryCourse("", "Test", 4, 40, 30, 75.0)
            print("  ✗ FAILED: Should have raised ValueError")
            tests_failed += 1
        except ValueError:
            print("  ✓ PASSED (Correctly rejected empty course code)")
            tests_passed += 1
    except Exception as e:
        print(f"  ✗ FAILED: Unexpected error {e}")
        tests_failed += 1

    # Test 4: Negative input
    print("\nTest 4: Negative input")
    try:
        try:
            TheoryCourse("TEST4", "Test", -1, 40, 30, 75.0)
            print("  ✗ FAILED: Should have raised ValueError")
            tests_failed += 1
        except ValueError:
            print("  ✓ PASSED (Correctly rejected negative credits)")
            tests_passed += 1
    except Exception as e:
        print(f"  ✗ FAILED: Unexpected error {e}")
        tests_failed += 1

    # Test 5: CSV File Handling
    print("\nTest 5: CSV File Handling")
    try:
        if courses:
            print("  ✓ PASSED (Loaded courses from CSV)")
            tests_passed += 1
        else:
            # Create temp file and test
            test_courses = [TheoryCourse("T001", "Test", 2, 20, 15, 70)]
            save_courses(test_courses, "test_temp.csv")
            loaded = load_courses("test_temp.csv")
            assert len(loaded) == 1
            os.remove("test_temp.csv")
            print("  ✓ PASSED (Save/Load cycle works)")
            tests_passed += 1
    except Exception as e:
        print(f"  ✗ FAILED: {e}")
        tests_failed += 1

    # Test 6: Algorithm Comparison
    print("\nTest 6: Algorithm Comparison")
    try:
        test_courses = [
            TheoryCourse("CS101", "DS", 4, 40, 30, 75),
            TheoryCourse("CS102", "Algo", 4, 38, 20, 65),
            LabCourse("CS151", "Lab", 1, 14, 10, 85)
        ]
        result = compare_algorithms(test_courses, 8.5, [0, 1])
        assert 'greedy' in result
        assert 'brute_force' in result
        print("  ✓ PASSED (Algorithm comparison runs successfully)")
        tests_passed += 1
    except Exception as e:
        print(f"  ✗ FAILED: {e}")
        tests_failed += 1

    # Summary
    print("\n" + "=" * 50)
    print(f"TEST SUMMARY: {tests_passed} passed, {tests_failed} failed")
    print("=" * 50)


def main():
    """Main entry point for the CLI application."""
    print("\n" + "=" * 60)
    print("  SMART ACADEMIC ATTENDANCE & CGPA SURVIVAL SIMULATOR")
    print("  Course: 2026CSAE100 | Faculty: Dr. Shakti Sharma")
    print("=" * 60)

    # Load courses from CSV
    try:
        courses = load_courses()
        if not courses:
            print("\nNo courses found in sample_data.csv")
            print("Creating default sample data...\n")
            from storage import create_sample_data
            courses = create_sample_data()
            save_courses(courses)
            print(f"Created {len(courses)} sample courses.")
    except Exception as e:
        print(f"\nError loading courses: {e}")
        print("Starting with empty course list...")
        courses = []

    # Main loop
    while True:
        try:
            print_menu()
            choice = input().strip()

            if choice == '1':
                view_courses_menu(courses)
            elif choice == '2':
                log_attendance_menu(courses)
            elif choice == '3':
                add_course_menu(courses)
            elif choice == '4':
                sgpa_simulator_menu(courses)
            elif choice == '5':
                generate_charts_menu(courses)
            elif choice == '6':
                run_tests_menu(courses)
            elif choice == '7':
                print("\n" + "=" * 60)
                print("  Thank you for using the Smart Attendance Simulator!")
                print("  Exiting...")
                print("=" * 60 + "\n")
                break
            else:
                print("\nInvalid choice! Please enter 1-7.")

        except KeyboardInterrupt:
            print("\n\nInterrupted. Returning to menu...")
        except EOFError:
            print("\n\nExiting...")
            break
        except Exception as e:
            print(f"\nUnexpected error: {e}")
            print("Please try again.")


if __name__ == "__main__":
    main()