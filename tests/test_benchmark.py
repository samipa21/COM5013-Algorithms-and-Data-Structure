import unittest
import csv

from pathlib import Path
from tempfile import TemporaryDirectory

from services.benchmark import BenchmarkService


class TestBenchmarkService(unittest.TestCase):
    """Test experimental benchmarking functionality."""

    def setUp(self):
        """Initialise a reproducible benchmark service."""

        self.benchmark = BenchmarkService(seed=42)

    def test_dataset_size(self):
        """Verify generation of the requested dataset size."""

        contacts = self.benchmark.generate_contacts(100)

        self.assertEqual(len(contacts), 100)

    def test_unique_phone_numbers(self):
        """Verify uniqueness of generated phone numbers."""

        contacts = self.benchmark.generate_contacts(100)

        phones = {contact.phone for contact in contacts}

        self.assertEqual(len(phones), 100)

    def test_sorted_dataset(self):
        """Verify ascending dataset generation."""

        contacts = self.benchmark.generate_contacts(
            100,
            "sorted"
        )

        names = [contact.name for contact in contacts]

        self.assertEqual(names, sorted(names))

    def test_reverse_dataset(self):
        """Verify descending dataset generation."""

        contacts = self.benchmark.generate_contacts(
            100,
            "reverse"
        )

        names = [contact.name for contact in contacts]

        self.assertEqual(
            names,
            sorted(names, reverse=True)
        )

    def test_reproducibility(self):
        """Verify that the fixed seed reproduces dataset ordering."""

        first = self.benchmark.generate_contacts(100)
        second = self.benchmark.generate_contacts(100)

        self.assertEqual(
            [contact.name for contact in first],
            [contact.name for contact in second]
        )

    def test_empty_dataset(self):
        """Verify generation of an empty dataset."""

        self.assertEqual(
            self.benchmark.generate_contacts(0),
            []
        )

    def test_invalid_dataset_size(self):
        """Verify rejection of negative dataset sizes."""

        with self.assertRaises(ValueError):

            self.benchmark.generate_contacts(-1)

    def test_invalid_scenario(self):
        """Verify rejection of unsupported dataset scenarios."""

        with self.assertRaises(ValueError):

            self.benchmark.generate_contacts(
                100,
                "invalid"
            )

    def test_sorting_benchmark(self):
        """Verify experimental results for all sorting algorithms."""

        results = self.benchmark.benchmark_sorting(
            sizes=(10, 20),
            repetitions=1
        )

        self.assertEqual(len(results), 6)

        self.assertEqual(
            {result["algorithm"] for result in results},
            {"Bubble Sort", "Insertion Sort", "Merge Sort"}
        )

    def test_searching_benchmark(self):
        """Verify experimental results for all searching algorithms."""

        results = self.benchmark.benchmark_searching(
            sizes=(10, 20),
            repetitions=1
        )

        self.assertEqual(len(results), 6)

        self.assertEqual(
            {result["algorithm"] for result in results},
            {"Linear Search", "Binary Search", "Hash Search"}
        )

    def test_nonnegative_measurements(self):
        """Verify that recorded measurements are valid."""

        results = self.benchmark.benchmark_sorting(
            sizes=(20,),
            repetitions=1
        )

        for result in results:

            self.assertGreaterEqual(
                result["execution_time_ms"], 0
            )

            self.assertGreaterEqual(
                result["comparisons"], 0
            )

    def test_sorted_bubble_comparisons(self):
        """Verify Bubble Sort's optimised best-case behaviour."""

        results = self.benchmark.benchmark_sorting(
            sizes=(100,),
            scenario="sorted",
            repetitions=1
        )

        bubble_result = next(
            result for result in results
            if result["algorithm"] == "Bubble Sort"
        )

        self.assertEqual(
            bubble_result["comparisons"],
            99
        )

    def test_reverse_bubble_comparisons(self):
        """Verify Bubble Sort's worst-case comparison count."""

        results = self.benchmark.benchmark_sorting(
            sizes=(100,),
            scenario="reverse",
            repetitions=1
        )

        bubble_result = next(
            result for result in results
            if result["algorithm"] == "Bubble Sort"
        )

        self.assertEqual(
            bubble_result["comparisons"],
            4950
        )

    def test_csv_export(self):
        """Verify successful export of experimental results."""

        results = self.benchmark.benchmark_sorting(
            sizes=(10,),
            repetitions=1
        )

        with TemporaryDirectory() as directory:

            file_path = (
                Path(directory) / "results.csv"
            )

            self.benchmark.export_results(
                results,
                file_path
            )

            self.assertTrue(file_path.exists())

            with file_path.open(
                encoding="utf-8"
            ) as file:

                records = list(csv.DictReader(file))

            self.assertEqual(len(records), 3)

    def test_empty_export(self):
        """Verify that exporting empty results is rejected."""

        with self.assertRaises(ValueError):

            self.benchmark.export_results(
                [],
                "unused.csv"
            )

    def test_invalid_repetitions(self):
        """Verify that zero repetitions are rejected."""

        with self.assertRaises(ValueError):

            self.benchmark.benchmark_sorting(
                sizes=(10,),
                repetitions=0
            )


if __name__ == "__main__":
    unittest.main()