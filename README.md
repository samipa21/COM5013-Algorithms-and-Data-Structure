# ContactHub – Contact Management System

An object-oriented desktop contact management application developed in Python for the COM5013 Algorithms and Data Structures coursework.

## Project Overview

ContactHub provides a graphical environment for managing personal and professional contact information. The application demonstrates the practical implementation of data structures, searching algorithms, sorting algorithms and experimental performance evaluation.

The system integrates a custom hash map, dynamic lists, sets and dictionaries with a Tkinter graphical user interface and persistent JSON storage.

## Key Features

- Create, view, update and delete contacts.
- Manage names, phone numbers, email addresses and postal addresses.
- Organise contacts using categories and favourites.
- Detect duplicate phone numbers.
- Search contacts using Linear Search, Binary Search and Hash Search.
- Sort contacts using Bubble Sort, Insertion Sort and Merge Sort.
- Measure algorithm execution times and comparison counts.
- Visualise experimental algorithm performance.
- Import and export contacts using CSV files.
- Automatically save contact records using JSON.
- Generate synthetic datasets for testing.
- Perform automated unit, integration and boundary testing.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python 3 | Application development |
| Tkinter and ttk | Graphical user interface |
| JSON | Persistent data storage |
| CSV | Data import and export |
| unittest | Automated software testing |
| threading and queue | Background benchmark execution |
| Git and GitHub | Version control and project management |

The application uses Python standard libraries and does not require external Python packages.

## Installation and Execution

### Prerequisites

- Python 3 with Tkinter installed.
- Git.
- A desktop operating system supporting Tkinter.

### Clone the Repository

```bash
git clone https://github.com/samipa21/COM5013-Algorithms-and-Data-Structure.git
cd COM5013-Algorithms-and-Data-Structure
```

### Verify Tkinter

```bash
python -m tkinter
```

### Run the Application

```bash
python main.py
```

## Project Structure

```text
ContactHub/
├── algorithms/
│   ├── searching.py
│   └── sorting.py
├── data_structures/
│   └── hash_map.py
├── models/
│   └── contact.py
├── services/
│   ├── contact_manager.py
│   ├── storage.py
│   ├── benchmark.py
│   └── csv_service.py
├── gui/
│   ├── dashboard.py
│   ├── contact_form.py
│   └── performance.py
├── tests/
├── data/
├── datasets/
├── results/
├── docs/
├── generate_dataset.py
├── main.py
└── README.md
```

## Data Structures

| Data Structure | Application |
|---|---|
| Dynamic List | Storage and traversal of contact records |
| Custom Hash Map | Phone number and contact ID indexing |
| Separate Chaining | Hash collision resolution |
| Set | Favourite membership and bulk duplicate detection |
| Dictionary | Category statistics and algorithm selection |

The custom hash map uses a polynomial string-based hash function, separate chaining and dynamic resizing when its load factor exceeds 0.75.

## Algorithm Complexity

| Algorithm | Best Case | Average Case | Worst Case |
|---|---|---|---|
| Linear Search | O(n) | O(n) | O(n) |
| Binary Search | O(1) | O(log n) | O(log n) |
| Hash Search | O(1) | O(1) expected | O(n) |
| Bubble Sort | O(n) | O(n²) | O(n²) |
| Insertion Sort | O(n) | O(n²) | O(n²) |
| Merge Sort | O(n log n) | O(n log n) | O(n log n) |

Complexities assume bounded contact field lengths. Linear Search scans the complete directory to collect all matching contacts. Binary Search complexity excludes sorting preparation. Expected hash lookup performance depends on key distribution and load factor.

## Algorithm Selection

Merge Sort is selected as the default sorting strategy because it provides predictable time complexity and stable ordering.

Linear Search supports flexible partial matching across contact attributes. Hash Search supports efficient exact phone number retrieval. Binary Search provides an alternative exact-name retrieval strategy for sorted datasets.

## Experimental Evaluation

The performance dashboard compares searching and sorting algorithms using reproducible synthetic datasets.

Sorting experiments use datasets of 100, 500, 1,000 and 2,000 records under sorted, random and reverse-sorted conditions.

Searching experiments use datasets of 100, 1,000, 10,000 and 50,000 records with different target positions and unsuccessful searches.

Median execution times and comparison counts are recorded. Preparation costs for Binary Search and Hash Search are measured separately.

Experimental results can be exported to CSV for further analysis.

## Automated Testing

Execute the complete automated test suite using:

```bash
python -m unittest discover -s tests -v
```

The planned test suite contains 120 tests covering contact validation, hash maps, searching, sorting, persistent storage, benchmarking, CSV operations and boundary conditions.

The scalability tests include 50,000 contact records for Merge Sort and one million entries for the custom hash map.

Actual execution results should be recorded in the testing documentation.

## Synthetic Dataset Generation

Generate sample datasets using:

```bash
python generate_dataset.py
```

This creates synthetic CSV datasets containing 100, 1,000 and 10,000 contact records.

## Data Privacy

Contact information is stored locally in JSON format. The application does not require external servers or cloud services. Personal contact files should not be committed to the public repository.

Only synthetic contact information should be used for academic demonstrations.

## Limitations

- Binary Search currently returns a single exact-name match.
- JSON persistence requires rewriting the contact collection after modifications.
- Hash map indexes are rebuilt following contact modifications.
- Bubble Sort and Insertion Sort are inefficient for large datasets.
- Local JSON and CSV files are not encrypted.
- The application is designed for single-user desktop usage.

## Future Improvements

- Incremental hash index maintenance.
- Database-backed persistent storage.
- Improved duplicate-name retrieval.
- Open addressing as an alternative collision-resolution strategy.
- Pagination for large contact directories.
- Encrypted local storage.

## Development Documentation

Project planning, implementation decisions, testing evidence and development progress are documented through GitHub Issues, commit history and the repository Wiki.

## Academic Information

**Module:** COM5013 – Algorithms and Data Structures

**Assessment:** CW1 Project

**Project:** ContactHub – Contact Management System

**Programming Language:** Python

## Acknowledgements

The project uses Python standard-library documentation and established algorithm and data structure principles. AI-assisted development should be acknowledged in accordance with the applicable assessment guidance.