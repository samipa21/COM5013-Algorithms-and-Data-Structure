import unittest
import random

from models.contact import Contact
from algorithms.sorting import SortingAlgorithms


class TestSortingAlgorithms(unittest.TestCase):
    """Automated tests for contact sorting algorithms."""

    def setUp(self):
        """Prepare unsorted contacts before each test."""

        self.contacts = [
            Contact("Sarah", "07700900101"),
            Contact("James", "07700900102"),
            Contact("Emily", "07700900103"),
            Contact("David", "07700900104")
        ]

        self.expected_names = [
            "David", "Emily", "James", "Sarah"
        ]

        self.algorithms = [
            SortingAlgorithms.bubble_sort,
            SortingAlgorithms.insertion_sort,
            SortingAlgorithms.merge_sort
        ]

    def get_names(self, contacts):
        """Extract contact names for result comparison."""

        return [contact.name for contact in contacts]

    def test_bubble_sort(self):
        """Verify ascending Bubble Sort."""

        result = SortingAlgorithms.bubble_sort(
            self.contacts
        )

        self.assertEqual(
            self.get_names(result["results"]),
            self.expected_names
        )

    def test_insertion_sort(self):
        """Verify ascending Insertion Sort."""

        result = SortingAlgorithms.insertion_sort(
            self.contacts
        )

        self.assertEqual(
            self.get_names(result["results"]),
            self.expected_names
        )

    def test_merge_sort(self):
        """Verify ascending Merge Sort."""

        result = SortingAlgorithms.merge_sort(
            self.contacts
        )

        self.assertEqual(
            self.get_names(result["results"]),
            self.expected_names
        )

    def test_descending_sort(self):
        """Verify descending sorting for all algorithms."""

        for algorithm in self.algorithms:

            with self.subTest(algorithm=algorithm.__name__):

                result = algorithm(
                    self.contacts,
                    reverse=True
                )

                self.assertEqual(
                    self.get_names(result["results"]),
                    self.expected_names[::-1]
                )

    def test_empty_list(self):
        """Verify sorting an empty contact list."""

        for algorithm in self.algorithms:

            with self.subTest(algorithm=algorithm.__name__):

                result = algorithm([])

                self.assertEqual(result["results"], [])
                self.assertEqual(result["comparisons"], 0)

    def test_single_contact(self):
        """Verify sorting a single contact."""

        for algorithm in self.algorithms:

            result = algorithm([self.contacts[0]])

            self.assertEqual(
                len(result["results"]), 1
            )

            self.assertEqual(
                result["comparisons"], 0
            )

    def test_duplicate_names(self):
        """Verify that duplicate names are preserved."""

        contacts = [
            Contact("James", "07700900101"),
            Contact("David", "07700900102"),
            Contact("James", "07700900103")
        ]

        for algorithm in self.algorithms:

            result = algorithm(contacts)

            self.assertEqual(
                self.get_names(result["results"]),
                ["David", "James", "James"]
            )

    def test_stable_sorting(self):
        """Verify that equal keys preserve their original order."""

        contacts = [
            Contact("James", "07700900101"),
            Contact("David", "07700900102"),
            Contact("James", "07700900103")
        ]

        for algorithm in self.algorithms:

            result = algorithm(contacts)

            james_contacts = [
                contact.phone
                for contact in result["results"]
                if contact.name == "James"
            ]

            self.assertEqual(
                james_contacts,
                ["07700900101", "07700900103"]
            )

    def test_case_insensitive_sorting(self):
        """Verify case-insensitive alphabetical sorting."""

        contacts = [
            Contact("sarah", "07700900101"),
            Contact("David", "07700900102"),
            Contact("emily", "07700900103")
        ]

        for algorithm in self.algorithms:

            result = algorithm(contacts)

            self.assertEqual(
                self.get_names(result["results"]),
                ["David", "emily", "sarah"]
            )

    def test_original_list_preserved(self):
        """Verify that sorting does not modify the input list."""

        original_names = self.get_names(self.contacts)

        for algorithm in self.algorithms:

            algorithm(self.contacts)

            self.assertEqual(
                self.get_names(self.contacts),
                original_names
            )

    def test_already_sorted_list(self):
        """Verify sorting an already sorted dataset."""

        contacts = SortingAlgorithms.merge_sort(
            self.contacts
        )["results"]

        for algorithm in self.algorithms:

            result = algorithm(contacts)

            self.assertEqual(
                self.get_names(result["results"]),
                self.expected_names
            )

    def test_bubble_sort_early_termination(self):
        """Verify optimisation for an already sorted list."""

        contacts = SortingAlgorithms.merge_sort(
            self.contacts
        )["results"]

        result = SortingAlgorithms.bubble_sort(
            contacts
        )

        self.assertEqual(
            result["comparisons"],
            len(contacts) - 1
        )

        self.assertEqual(result["swaps"], 0)

    def test_sort_by_phone(self):
        """Verify sorting using phone numbers."""

        for algorithm in self.algorithms:

            result = algorithm(
                self.contacts,
                field="phone"
            )

            phones = [
                contact.phone
                for contact in result["results"]
            ]

            self.assertEqual(phones, sorted(phones))

    def test_sort_by_category(self):
        """Verify sorting using contact categories."""

        contacts = [
            Contact("James", "07700900101", category="Work"),
            Contact("Sarah", "07700900102", category="Family"),
            Contact("Emily", "07700900103", category="Friends")
        ]

        for algorithm in self.algorithms:

            result = algorithm(
                contacts,
                field="category"
            )

            categories = [
                contact.category
                for contact in result["results"]
            ]

            self.assertEqual(
                categories,
                ["Family", "Friends", "Work"]
            )

    def test_invalid_sorting_field(self):
        """Verify that unsupported fields are rejected."""

        for algorithm in self.algorithms:

            with self.assertRaises(ValueError):

                algorithm(
                    self.contacts,
                    field="invalid_field"
                )

    def test_execution_time(self):
        """Verify that execution time is recorded."""

        for algorithm in self.algorithms:

            result = algorithm(self.contacts)

            self.assertGreaterEqual(
                result["execution_time"], 0
            )

    def test_large_dataset(self):
        """Verify Merge Sort using 10,000 contact records."""

        contacts = [
            Contact(
                f"Contact {index:05d}",
                f"077{index:08d}"
            )
            for index in range(10000)
        ]

        # Use a fixed seed for reproducible testing
        random.Random(42).shuffle(contacts)

        result = SortingAlgorithms.merge_sort(
            contacts
        )

        expected = sorted(
            contacts,
            key=lambda contact: contact.name.casefold()
        )

        self.assertEqual(
            self.get_names(result["results"]),
            self.get_names(expected)
        )

        self.assertEqual(
            len(result["results"]), 10000
        )


if __name__ == "__main__":
    unittest.main()