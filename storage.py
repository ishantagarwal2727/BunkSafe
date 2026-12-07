"""
storage.py - CSV Persistence Module for Smart Academic Attendance Simulator
Activities 3, 4: Data loading, saving, and file handling
"""

import csv
from typing import List

# Import Course classes from models
from models import Course, TheoryCourse, LabCourse, create_course_from_dict


def load_courses(filepath: str = "sample_data.csv") -> List[Course]:
    """
    Load courses from CSV file.
    Implements comprehensive error handling for missing/corrupt files.

    Args:
        filepath: Path to CSV file (default: "sample_data.csv")

    Returns:
        List of Course objects (TheoryCourse or LabCourse based on data)

    Raises:
        FileNotFoundError: If file doesn't exist
        ValueError: If CSV format is invalid
        KeyError: If required columns missing
    """
    courses = []

    try:
        with open(filepath, 'r', newline='', encoding='utf-8') as csvfile:
            # Define expected fieldnames
            fieldnames = [
                'course_code', 'course_name', 'course_type',
                'credits', 'total_classes', 'attended_classes', 'current_score'
            ]

            reader = csv.DictReader(csvfile, fieldnames=fieldnames)

            # Skip header row if present
            first_row = next(reader, None)
            if first_row and first_row.get('course_code', '').lower() == 'course_code':
                pass  # It was a header, skip it
            else:
                # Process the first non-header row
                if first_row:
                    course = create_course_from_dict(first_row)
                    courses.append(course)

            # Process remaining rows
            for row in reader:
                try:
                    course = create_course_from_dict(row)
                    courses.append(course)
                except (ValueError, KeyError) as e:
                    # Log error but continue with other courses
                    print(f"Warning: Skipping invalid row {row}: {e}")
                    continue

    except FileNotFoundError:
        print(f"Warning: File '{filepath}' not found. Returning empty course list.")
        return []
    except PermissionError:
        print(f"Error: Permission denied reading '{filepath}'")
        raise
    except csv.Error as e:
        print(f"Error: CSV parsing error in '{filepath}': {e}")
        raise ValueError(f"Invalid CSV format: {e}")

    return courses


def save_courses(courses: List[Course], filepath: str = "sample_data.csv") -> None:
    """
    Save courses to CSV file.
    Auto-creates file if it doesn't exist.

    Args:
        courses: List of Course objects to save
        filepath: Destination file path (default: "sample_data.csv")
    """
    fieldnames = [
        'course_code', 'course_name', 'course_type',
        'credits', 'total_classes', 'attended_classes', 'current_score'
    ]

    try:
        with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

            # Write header
            writer.writeheader()

            # Write each course
            for course in courses:
                writer.writerow(course.to_dict())

    except PermissionError:
        print(f"Error: Permission denied writing to '{filepath}'")
        raise
    except IOError as e:
        print(f"Error: Could not write to '{filepath}': {e}")
        raise


def create_sample_data() -> List[Course]:
    """
    Create sample course data for demonstration.
    Includes 6 courses: 4 Theory, 2 Lab with different risk levels.

    Returns:
        List of Course objects
    """
    courses = [
        # Safe Theory (>= 85%)
        TheoryCourse(
            course_code="CS101",
            course_name="Data Structures",
            credits=4,
            total_classes=40,
            attended_classes=38,
            current_score=85.0
        ),
        # Borderline Theory (75-84%)
        TheoryCourse(
            course_code="CS102",
            course_name="Algorithms",
            credits=4,
            total_classes=38,
            attended_classes=28,
            current_score=78.0
        ),
        # Detention Risk Theory (< 75%)
        TheoryCourse(
            course_code="CS103",
            course_name="Database Systems",
            credits=3,
            total_classes=35,
            attended_classes=22,
            current_score=65.0
        ),
        # Safe Theory
        TheoryCourse(
            course_code="CS104",
            course_name="Operating Systems",
            credits=4,
            total_classes=42,
            attended_classes=39,
            current_score=90.0
        ),
        # Safe Lab (>= 80%)
        LabCourse(
            course_code="CS151",
            course_name="Data Structures Lab",
            credits=1,
            total_classes=14,
            attended_classes=10,
            current_score=88.0
        ),
        # Borderline Lab (80-89%)
        LabCourse(
            course_code="CS152",
            course_name="Database Lab",
            credits=1,
            total_classes=12,
            attended_classes=7,
            current_score=72.0
        ),
    ]
    return courses


if __name__ == "__main__":
    # Test the storage module
    print("Testing storage module...")

    # Create and save sample data
    courses = create_sample_data()
    print(f"\nCreated {len(courses)} courses:")
    for c in courses:
        print(f"  {c.course_code}: {c.course_name}, Attendance: {c.attendance_percentage():.1f}%")

    save_courses(courses)
    print("\nSaved to sample_data.csv")

    # Load and verify
    loaded = load_courses()
    print(f"\nLoaded {len(loaded)} courses from CSV:")
    for c in loaded:
        print(f"  {c.course_code}: {c.attendance_percentage():.1f}%")

    print("\nStorage module test complete!")