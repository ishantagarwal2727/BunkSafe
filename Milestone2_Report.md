# Milestone 2 Report: Smart Academic Attendance & CGPA Survival Simulator

**Course Code:** 2026CSAE100  
**Course Name:** Computational Thinking and Programming  
**University:** Bennett University  
**Faculty:** Dr. Shakti Sharma  
**Group:** G26  

## 1. Team Details
| Name | Roll No | GitHub Handle |
|------|---------|---------------|
| [Lead Name] | [Roll 1] | [Handle 1] |
| [Member 2] | [Roll 2] | [Handle 2] |
| [Member 3] | [Roll 3] | [Handle 3] |

## 2. Problem Statement & Users
**Problem:** First-year B.Tech students often struggle to balance attendance (maintaining 75%/80% thresholds) and target SGPA. Missing classes leads to detention, and poor credit management leads to missing SGPA targets.  
**Users:** Students of Bennett University.  
**Changes from Milestone 1:** None.

## 3. Features Table
| ID | Feature | Description |
|----|---------|-------------|
| F1 | Attendance Dashboard | Displays current attendance % against 75% (Theory) or 80% (Lab) thresholds. |
| F2 | Risk Classifier | Categorizes courses as SAFE, BORDERLINE, or DETENTION RISK using decision trees. |
| F3 | Recovery Calculator | Calculates exact number of classes to attend to reach safety or bunks available. |
| F4 | SGPA Simulator | Simulates future scores to reach a target SGPA using Greedy vs Brute-Force algorithms. |
| F5 | Visual Analytics | Generates Matplotlib charts for attendance distribution and credit impact. |
| F6 | Data Persistence | Loads and saves course data to `sample_data.csv`. |

## 4. UI Design
**CLI User Flow:**
1. Main Menu (1-7 options)
2. View Stats -> ASCII Table with status colors.
3. Target SGPA -> Algorithm Comparison Output.
4. Visualize -> Generates PNG files.

**Activity 5: Decision Tree Flowchart (Mermaid)**
```mermaid
graph TD
    A[Start] --> B{Course Type?}
    B -- Theory --> C[Threshold = 75%]
    B -- Lab --> D[Threshold = 80%]
    C --> E{Attendance % >= Threshold?}
    D --> E
    E -- Yes --> F{Attendance % > Threshold + 10?}
    E -- No --> G[Status: DETENTION RISK]
    F -- Yes --> H[Status: SAFE]
    F -- No --> I[Status: BORDERLINE]
```

## 5. Python Concepts Mapping
| Concept | File:Function/Line | Description |
|---------|---------------------|-------------|
| Inheritance | `models.py`: TheoryCourse(Course) | Activity 6: Base and derived classes. |
| Encapsulation | `models.py`: _credits, _attended | Private attributes with getters/setters. |
| Iterators | `analyzer.py`: itertools.product | Brute-force combination generation. |
| Benchmarking | `analyzer.py`: time.perf_counter | Algorithm runtime comparison. |
| Headless Plotting | `visualizer.py`: plt.switch_backend('Agg') | Server-safe chart generation. |

## 6. Code Summary & Output
The project implements a modular architecture. `models.py` handles data integrity, `storage.py` handles I/O, `analyzer.py` contains the logic engine, and `main.py` provides the interface.

*(Output screenshots would be placed here)*

## 7. Testing Table
| Case ID | Input Type | Input Value | Expected Result | Actual Result |
|---------|------------|-------------|-----------------|---------------|
| T1 | Normal | Attendance 85% | Status: SAFE | Pass |
| T2 | Boundary | Attendance 75% | Status: BORDERLINE | Pass |
| T3 | Invalid | String in Credits | Error Message | Pass |
| T4 | Boundary | Attendance 74.9%| Status: DETENTION RISK | Pass |

**Bugs Fixed Log:**
- Fixed division by zero error in `attendance_percentage` when total classes = 0.
- Resolved Matplotlib thread safety issue by using 'Agg' backend.

## 8. Compulsory Activities 3–7 Mapping
| Activity | Section | Contribution to Project |
|----------|---------|-------------------------|
| 3: Decomp | Section 6 | Modular file structure (models, storage, analyzer). |
| 4: Alg | Section 5 | Comparison of Greedy ($O(n \log n)$) vs Brute-Force ($O(k^n)$). |
| 5: Tree | Section 4 | Nested risk classification logic. |
| 6: OOP | Section 5 | Inheritance and Encapsulation in Course hierarchy. |
| 7: Data | Section 5/6 | Visualization of credit-weighted attendance impacts. |

**Activity 4 Complexity Table:**
| Algorithm | Logic | Complexity | Recommendation |
|-----------|-------|------------|----------------|
| Greedy | Priority to high credits | $O(n \log n)$ | Fast, near-optimal. |
| Brute-Force | Try all combinations | $O(k^n)$ | Perfect, but slow for n > 10. |

## 9. Compulsory Contribution Matrix
| Member | Act 3 | Act 4 | Act 5 | Act 6 | Act 7 | F1-F3 | F4-F6 |
|--------|-------|-------|-------|-------|-------|-------|-------|
| Lead | Led | Led | Helped| Led | Helped| Led | Led |
| Mem 2 | Helped| Helped| Led | Helped| Led | Helped| Helped|
| Mem 3 | Helped| Helped| Helped| Helped| Helped| Helped| Helped|

---
### Viva Voce Q&A Cheat Sheet
1. **Q:** Why use Inheritance for Theory/Lab?  
   **A:** To DRY (Don't Repeat Yourself) code while enforcing different attendance thresholds (75% vs 80%).
2. **Q:** What is the time complexity of the Brute-Force SGPA search?  
   **A:** It is exponential $O(k^n)$ where $k$ is score increments and $n$ is courses.
3. **Q:** How does the Greedy algorithm work?  
   **A:** It prioritizes courses with higher credit weights to maximize SGPA gain with minimum effort.
4. **Q:** Why use private attributes (`_`) in models?  
   **A:** To ensure data integrity via setters (e.g., preventing negative attendance).
5. **Q:** How does Matplotlib work without a GUI?  
   **A:** We use the 'Agg' backend which renders directly to a file buffer.
