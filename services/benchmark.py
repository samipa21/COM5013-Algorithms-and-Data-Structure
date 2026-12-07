import random
import csv

from statistics import median
from time import perf_counter

from models.contact import Contact
from algorithms.searching import SearchAlgorithms
from algorithms.sorting import SortingAlgorithms
from data_structures.hash_map import HashMap


class BenchmarkService:
    """Evaluate the performance of contact management algorithms."""

    def __init__(self, seed=42):
        """Initialise the benchmark with a reproducible random seed."""

        self.seed = seed

    def generate_contacts(self, size, scenario="random"):
        """Generate synthetic contact records for experimentation."""

        if size < 0:
            raise ValueError("Dataset size cannot be negative.")

        if scenario not in {"random", "sorted", "reverse"}:
            raise ValueError("Invalid dataset scenario.")

        # Generate unique names and phone numbers
        contacts = [
            Contact(
                name=f"Contact {index:08d}",
                phone=f"077{index:08d}",
                email=f"contact{index}@example.com",
                address=f"Address {index}",
                category="Other"
            )
            for index in range(size)
        ]

        # Arrange the dataset according to the selected scenario
        if scenario == "random":

            generator = random.Random(self.seed)
            generator.shuffle(contacts)

        elif scenario == "reverse":

            contacts.reverse()

        return contacts

    def _measure(self, operation, repetitions):
        """Calculate median execution time and comparison counts."""

        if repetitions < 1:
            raise ValueError("At least one repetition is required.")

        execution_times = []
        comparison_counts = []

        # Repeat the same operation to reduce timing variability
        for _ in range(repetitions):

            result = operation()

            execution_times.append(
                result["execution_time"] * 1000
            )

            comparison_counts.append(
                result["comparisons"]
            )

        return {
            "execution_time_ms": median(execution_times),
            "comparisons": int(median(comparison_counts))
        }

    def benchmark_sorting(
        self,
        sizes=(100, 500, 1000, 2000),
        scenario="random",
        repetitions=3
    ):
        """Compare sorting algorithms using identical datasets."""

        algorithms = {
            "Bubble Sort": SortingAlgorithms.bubble_sort,
            "Insertion Sort": SortingAlgorithms.insertion_sort,
            "Merge Sort": SortingAlgorithms.merge_sort
        }

        results = []

        for size in sizes:

            # All algorithms receive the same original dataset
            contacts = self.generate_contacts(
                size,
                scenario
            )

            for name, algorithm in algorithms.items():

                measurements = self._measure(
                    lambda: algorithm(
                        contacts,
                        field="name"
                    ),
                    repetitions
                )

                results.append({
                    "type": "Sorting",
                    "algorithm": name,
                    "dataset_size": size,
                    "scenario": scenario,
                    "execution_time_ms": measurements[
                        "execution_time_ms"
                    ],
                    "comparisons": measurements[
                        "comparisons"
                    ],
                    "preparation_time_ms": 0.0,
                    "repetitions": repetitions
                })

        return results

    def benchmark_searching(
        self,
        sizes=(100, 1000, 10000, 50000),
        scenario="last",
        repetitions=5
    ):
        """Compare searching algorithms across different dataset sizes."""

        if scenario not in {
            "first", "middle", "last", "missing"
        }:
            raise ValueError("Invalid searching scenario.")

        results = []

        for size in sizes:

            # Use sorted data so binary search is valid
            contacts = self.generate_contacts(
                size,
                scenario="sorted"
            )

            # Measure the cost of preparing the sorted index
            sort_result = SortingAlgorithms.merge_sort(
                contacts,
                field="name"
            )

            sorted_contacts = sort_result["results"]

            sorting_time = (
                sort_result["execution_time"] * 1000
            )

            # Measure the cost of building the hash index
            start_time = perf_counter()

            contact_map = HashMap()

            for contact in contacts:

                phone = SearchAlgorithms.normalise_phone(
                    contact.phone
                )

                contact_map.put(phone, contact)

            hash_preparation_time = (
                perf_counter() - start_time
            ) * 1000

            # Select the same logical contact for each algorithm
            if size == 0 or scenario == "missing":

                name_query = "Nonexistent Contact"
                phone_query = "99999999999"

            else:

                positions = {
                    "first": 0,
                    "middle": size // 2,
                    "last": size - 1
                }

                target = contacts[positions[scenario]]

                name_query = target.name
                phone_query = target.phone

            # Define the operations and their preparation costs
            operations = [
                (
                    "Linear Search",
                    lambda: SearchAlgorithms.linear_search(
                        contacts,
                        name_query,
                        field="name"
                    ),
                    0.0
                ),
                (
                    "Binary Search",
                    lambda: SearchAlgorithms.binary_search(
                        sorted_contacts,
                        name_query
                    ),
                    sorting_time
                ),
                (
                    "Hash Search",
                    lambda: SearchAlgorithms.hash_search(
                        contact_map,
                        phone_query
                    ),
                    hash_preparation_time
                )
            ]

            for name, operation, preparation_time in operations:

                measurements = self._measure(
                    operation,
                    repetitions
                )

                results.append({
                    "type": "Searching",
                    "algorithm": name,
                    "dataset_size": size,
                    "scenario": scenario,
                    "execution_time_ms": measurements[
                        "execution_time_ms"
                    ],
                    "comparisons": measurements[
                        "comparisons"
                    ],
                    "preparation_time_ms": preparation_time,
                    "repetitions": repetitions
                })

        return results

    def export_results(self, results, file_path):
        """Export experimental benchmark results to a CSV file."""

        if not results:
            raise ValueError("No benchmark results to export.")

        fieldnames = [
            "type",
            "algorithm",
            "dataset_size",
            "scenario",
            "execution_time_ms",
            "comparisons",
            "preparation_time_ms",
            "repetitions"
        ]

        with open(
            file_path,
            "w",
            newline="",
            encoding="utf-8"
        ) as file:

            writer = csv.DictWriter(
                file,
                fieldnames=fieldnames
            )

            writer.writeheader()
            writer.writerows(results)