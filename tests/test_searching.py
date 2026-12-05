import unittest

from models.contact import Contact
from algorithms.searching import SearchAlgorithms
from data_structures.hash_map import HashMap


class TestSearchAlgorithms(unittest.TestCase):
    """Test searching algorithms under different conditions."""

    def setUp(self):
        """Prepare sample contacts before each test."""

        self.contacts = [
            Contact(
                "David Smith",
                "07700900101",
                "david@example.com",
                "London"
            ),
            Contact(
                "Emily Wilson",
                "07700900102",
                "emily@example.com",
                "Manchester"
            ),
            Contact(
                "James Smith",
                "07700900103",
                "james@example.com",
                "Birmingham"
            ),
            Contact(
                "Sarah Johnson",
                "07700900104",
                "sarah@example.com",
                "London"
            )
        ]

        # Create a hash map containing all sample contacts
        self.contact_map = HashMap()

        for contact in self.contacts:

            key = SearchAlgorithms.normalise_phone(
                contact.phone
            )

            self.contact_map.put(key, contact)

    def test_linear_exact_name(self):
        """Verify exact name searching."""

        result = SearchAlgorithms.linear_search(
            self.contacts, "James Smith"
        )

        self.assertEqual(len(result["results"]), 1)

        self.assertEqual(
            result["results"][0].name,
            "James Smith"
        )

    def test_linear_partial_name(self):
        """Verify searching for partial names."""

        result = SearchAlgorithms.linear_search(
            self.contacts, "Smith"
        )

        self.assertEqual(len(result["results"]), 2)

    def test_case_insensitive_search(self):
        """Verify that searching ignores letter case."""

        result = SearchAlgorithms.linear_search(
            self.contacts, "JAMES SMITH"
        )

        self.assertEqual(len(result["results"]), 1)

    def test_linear_email_search(self):
        """Verify searching by email address."""

        result = SearchAlgorithms.linear_search(
            self.contacts,
            "emily@example.com",
            field="email"
        )

        self.assertEqual(len(result["results"]), 1)

    def test_linear_phone_search(self):
        """Verify searching by partial phone number."""

        result = SearchAlgorithms.linear_search(
            self.contacts,
            "0103",
            field="phone"
        )

        self.assertEqual(len(result["results"]), 1)

    def test_linear_address_search(self):
        """Verify searching by postal address."""

        result = SearchAlgorithms.linear_search(
            self.contacts,
            "London",
            field="address"
        )

        self.assertEqual(len(result["results"]), 2)

    def test_linear_missing_contact(self):
        """Verify searching for a nonexistent contact."""

        result = SearchAlgorithms.linear_search(
            self.contacts, "Unknown Person"
        )

        self.assertEqual(result["results"], [])

    def test_linear_empty_dataset(self):
        """Verify searching an empty contact list."""

        result = SearchAlgorithms.linear_search(
            [], "James"
        )

        self.assertEqual(result["results"], [])
        self.assertEqual(result["comparisons"], 0)

    def test_empty_query(self):
        """Verify handling of empty search queries."""

        result = SearchAlgorithms.linear_search(
            self.contacts, ""
        )

        self.assertEqual(result["results"], [])

    def test_invalid_search_field(self):
        """Verify that unsupported search fields are rejected."""

        with self.assertRaises(ValueError):

            SearchAlgorithms.linear_search(
                self.contacts,
                "James",
                field="invalid_field"
            )

    def test_binary_search(self):
        """Verify exact name searching in sorted contacts."""

        result = SearchAlgorithms.binary_search(
            self.contacts, "Sarah Johnson"
        )

        self.assertEqual(len(result["results"]), 1)

        self.assertEqual(
            result["results"][0].name,
            "Sarah Johnson"
        )

    def test_binary_missing_contact(self):
        """Verify binary search for a nonexistent contact."""

        result = SearchAlgorithms.binary_search(
            self.contacts, "Unknown"
        )

        self.assertEqual(result["results"], [])

    def test_binary_empty_dataset(self):
        """Verify binary search on an empty list."""

        result = SearchAlgorithms.binary_search(
            [], "James"
        )

        self.assertEqual(result["comparisons"], 0)
        self.assertEqual(result["results"], [])

    def test_binary_single_contact(self):
        """Verify binary search with only one contact."""

        result = SearchAlgorithms.binary_search(
            [self.contacts[0]], "David Smith"
        )

        self.assertEqual(result["comparisons"], 1)
        self.assertEqual(len(result["results"]), 1)

    def test_hash_search(self):
        """Verify exact phone number retrieval."""

        result = SearchAlgorithms.hash_search(
            self.contact_map, "07700900103"
        )

        self.assertEqual(
            result["results"][0].name,
            "James Smith"
        )

    def test_hash_missing_contact(self):
        """Verify hash searching for a nonexistent phone."""

        result = SearchAlgorithms.hash_search(
            self.contact_map, "99999999999"
        )

        self.assertEqual(result["results"], [])

    def test_phone_normalisation(self):
        """Verify that phone formatting does not affect matching."""

        result = SearchAlgorithms.hash_search(
            self.contact_map, "07700 900103"
        )

        self.assertEqual(len(result["results"]), 1)

    def test_execution_time(self):
        """Verify that execution time is recorded correctly."""

        result = SearchAlgorithms.linear_search(
            self.contacts, "James"
        )

        self.assertGreaterEqual(
            result["execution_time"], 0
        )

    def test_linear_comparisons(self):
        """Verify the number of sequential comparisons."""

        result = SearchAlgorithms.linear_search(
            self.contacts, "Smith"
        )

        self.assertEqual(
            result["comparisons"],
            len(self.contacts)
        )


if __name__ == "__main__":
    unittest.main()