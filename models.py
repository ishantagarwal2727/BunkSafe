"""
models.py - Core Data Models for Smart Academic Attendance Simulator
Course, TheoryCourse, LabCourse with encapsulation, validation, and grade calculations
Activity 6: Object Modeling with Inheritance
"""

import csv
from typing import Optional


class Course:
    """
    Base Course class with encapsulated attributes and grade point calculation.
    All attributes are private (prefixed with __) with properties for access.
    """

    def __init__(
        self,
        course_code: str,
        course_name: str,
        credits: int,
        total_classes: int,
        attended_classes: int,
        current_score: float,
        threshold: float = 75.0
    ):
        """Initialize a Course with validation on all inputs."""
        # Private attributes with validation
        self.__course_code = self._validate_course_code(course_code)
        self.__course_name = self._validate_course_name(course_name)
        self.__credits = self._validate_credits(credits)
        self.__total_classes = self._validate_total_classes(total_classes)
        self.__attended_classes = self._validate_attended_classes(attended_classes, total_classes)
        self.__current_score = self._validate_score(current_score)
        self.__threshold = threshold

    # Validation methods
    def _validate_course_code(self, value: str) -> str:
        """Validate course code is non-empty string."""
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Course code must be a non-empty string")
        return value.strip().upper()

    def _validate_course_name(self, value: str) -> str:
        """Validate course name is non-empty string."""
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Course name must be a non-empty string")
        return value.strip()

    def _validate_credits(self, value: int) -> int:
        """Validate credits is positive integer."""
        if not isinstance(value, int) or value <= 0:
            raise ValueError("Credits must be a positive integer")
        return value

    def _validate_total_classes(self, value: int) -> int:
        """Validate total_classes is positive integer."""
        if not isinstance(value, int) or value <= 0:
            raise ValueError("Total classes must be a positive integer")
        return value

    def _validate_attended_classes(self, value: int, total: int) -> int:
        """Validate attended_classes is non-negative and doesn't exceed total."""
        if not isinstance(value, int) or value < 0:
            raise ValueError("Attended classes must be a non-negative integer")
        if value > total:
            raise ValueError("Attended classes cannot exceed total classes")
        return value

    def _validate_score(self, value: float) -> float:
        """Validate current_score is between 0 and 100."""
        if not isinstance(value, (int, float)) or value < 0 or value > 100:
            raise ValueError("Current score must be between 0 and 100")
        return float(value)

    # Properties ( getters) - read-only access to private attributes
    @property
    def course_code(self) -> str:
        """Return course code."""
        return self.__course_code

    @property
    def course_name(self) -> str:
        """Return course name."""
        return self.__course_name

    @property
    def credits(self) -> int:
        """Return credits."""
        return self.__credits

    @property
    def total_classes(self) -> int:
        """Return total classes."""
        return self.__total_classes

    @property
    def attended_classes(self) -> int:
        """Return attended classes count."""
        return self.__attended_classes

    @property
    def current_score(self) -> float:
        """Return current score."""
        return self.__current_score

    @property
    def threshold(self) -> float:
        """Return attendance threshold."""
        return self.__threshold

    def set_attended_classes(self, value: int) -> None:
        """Setter for attended_classes with validation."""
        self.__attended_classes = self._validate_attended_classes(value, self.__total_classes)

    def set_current_score(self, value: float) -> None:
        """Setter for current_score with validation."""
        self.__current_score = self._validate_score(value)

    # Core methods
    def attendance_percentage(self) -> float:
        """Calculate and return attendance percentage."""
        return (self.__attended_classes / self.__total_classes) * 100

    def calculate_grade_point(self) -> int:
        """
        Convert current score to grade point on 10-point scale.
        90-100: 10, 80-89: 9, 70-79: 8, 60-69: 7, 50-59: 6, 40-49: 5, 30-39: 4, <30: 0
        """
        if self.__current_score >= 90:
            return 10
        elif self.__current_score >= 80:
            return 9
        elif self.__current_score >= 70:
            return 8
        elif self.__current_score >= 60:
            return 7
        elif self.__current_score >= 50:
            return 6
        elif self.__current_score >= 40:
            return 5
        elif self.__current_score >= 30:
            return 4
        else:
            return 0

    def mark_attendance(self, present: bool) -> None:
        """Mark attendance: True = present, False = absent."""
        if present and self.__attended_classes < self.__total_classes:
            self.__attended_classes += 1

    def to_dict(self) -> dict:
        """Convert course to dictionary for CSV serialization."""
        return {
            'course_code': self.__course_code,
            'course_name': self.__course_name,
            'course_type': self.__class__.__name__,
            'credits': self.__credits,
            'total_classes': self.__total_classes,
            'attended_classes': self.__attended_classes,
            'current_score': self.__current_score
        }


class TheoryCourse(Course):
    """
    TheoryCourse subclass with 75% attendance threshold.
    Activity 6: Inheritance implementation
    """

    def __init__(
        self,
        course_code: str,
        course_name: str,
        credits: int,
        total_classes: int,
        attended_classes: int,
        current_score: float
    ):
        """Initialize TheoryCourse with 75% threshold."""
        super().__init__(
            course_code, course_name, credits,
            total_classes, attended_classes, current_score,
            threshold=75.0
        )

    @property
    def course_type(self) -> str:
        """Return course type identifier."""
        return "Theory"


class LabCourse(Course):
    """
    LabCourse subclass with 80% attendance threshold.
    Activity 6: Inheritance implementation
    """

    def __init__(
        self,
        course_code: str,
        course_name: str,
        credits: int,
        total_classes: int,
        attended_classes: int,
        current_score: float
    ):
        """Initialize LabCourse with 80% threshold."""
        super().__init__(
            course_code, course_name, credits,
            total_classes, attended_classes, current_score,
            threshold=80.0
        )

    @property
    def course_type(self) -> str:
        """Return course type identifier."""
        return "Lab"


def create_course_from_dict(data: dict) -> Course:
    """
    Factory function to create appropriate Course instance from dictionary.
    Enables polymorphic instantiation based on course_type.
    """
    course_type = data.get('course_type', 'Theory')

    if course_type == 'Lab':
        return LabCourse(
            course_code=data['course_code'],
            course_name=data['course_name'],
            credits=int(data['credits']),
            total_classes=int(data['total_classes']),
            attended_classes=int(data['attended_classes']),
            current_score=float(data['current_score'])
        )
    else:
        return TheoryCourse(
            course_code=data['course_code'],
            course_name=data['course_name'],
            credits=int(data['credits']),
            total_classes=int(data['total_classes']),
            attended_classes=int(data['attended_classes']),
            current_score=float(data['current_score'])
        )