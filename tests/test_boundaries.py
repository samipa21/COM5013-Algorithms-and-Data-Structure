import unittest

from models.contact import Contact
from data_structures.hash_map import HashMap
from algorithms.searching import SearchAlgorithms
from algorithms.sorting import SortingAlgorithms


class TestBoundaryConditions(unittest.TestCase):
    """Evaluate exceptional inputs and scalability."""

    def test_empty_search(self):
        """Verify searching an empty contact directory."""

        result = SearchAlgorithms.linear_search(
            [],
            "James"
        )

        self.assertEqual(result["results"], [])
        self.assertEqual(result["comparisons"], 0)

    def test_empty_sort(self):
        """Verify sorting an empty contact directory."""

        result = SortingAlgorithms.merge_sort([])

        self.assertEqual(result["results"], [])

    def test_null_contact_name(self):
        """Verify that null names cannot create valid contacts."""

        with self.assertRaises((ValueError, TypeError, AttributeError)):

            Contact(None, "07700900101")

    def test_zero_phone_number(self):
        """Verify rejection of an insufficient phone number."""

        with self.assertRaises(ValueError):

            Contact("James", "0")

    def test_maximum_phone_length(self):
        """Verify acceptance of a 15-digit phone number."""

        contact = Contact(
            "James",
            "+123456789012345"
        )

        self.assertEqual(
            contact.phone,
            "+123456789012345"
        )

    def test_excessive_phone_length(self):
        """Verify rejection of a phone number over 15 digits."""

        with self.assertRaises(ValueError):

            Contact(
                "James",
                "1234567890123456"
            )

    def test_large_integer_hash_key(self):
        """Verify hash map support beyond 64-bit integers."""

        hash_map = HashMap()

        large_key = 2 ** 128

        hash_map.put(large_key, "Large Integer")

        self.assertEqual(
            hash_map.get(large_key),
            "Large Integer"
        )

    def test_large_integer_hash_value(self):
        """Verify storage of values beyond 64-bit limits."""

        hash_map = HashMap()

        large_value = 2 ** 128

        hash_map.put("large", large_value)

        self.assertEqual(
            hash_map.get("large"),
            large_value
        )

    def test_large_dataset_sort(self):
        """Verify Merge Sort using 50,000 contacts."""

        contacts = [
            Contact(
                f"Contact {index:08d}",
                f"078{index:08d}"
            )
            for index in range(50000, 0, -1)
        ]

        result = SortingAlgorithms.merge_sort(
            contacts
        )

        names = [
            contact.name
            for contact in result["results"]
        ]

        self.assertEqual(names, sorted(names))

    def test_one_million_hash_records(self):
        """Verify hash map scalability with one million entries."""

        hash_map = HashMap()

        for index in range(1000000):

            hash_map.put(
                f"key{index}",
                index
            )

        self.assertEqual(
            len(hash_map),
            1000000
        )

        # Verify retrieval from different dataset positions
        for index in [0, 500000, 999999]:

            self.assertEqual(
                hash_map.get(f"key{index}"),
                index
            )


if __name__ == "__main__":
    unittest.main()