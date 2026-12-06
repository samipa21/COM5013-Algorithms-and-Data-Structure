import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from services.contact_manager import ContactManager


class TestContactManager(unittest.TestCase):
    """Integration tests for contact management functionality."""

    def setUp(self):
        """Create isolated temporary storage for every test."""

        self.temp_directory = TemporaryDirectory()

        self.file_path = (
            Path(self.temp_directory.name)
            / "contacts.json"
        )

        self.manager = ContactManager(self.file_path)

        self.contact = self.manager.add_contact(
            "James Smith",
            "07700900101",
            "james@example.com",
            "London",
            "Work"
        )

    def tearDown(self):
        """Remove temporary testing files."""

        self.temp_directory.cleanup()

    def test_add_contact(self):
        """Verify successful contact creation."""

        self.assertEqual(
            len(self.manager.get_all_contacts()),
            1
        )

    def test_duplicate_phone(self):
        """Verify rejection of duplicate phone numbers."""

        with self.assertRaises(ValueError):

            self.manager.add_contact(
                "Duplicate",
                "07700900101"
            )

    def test_formatted_duplicate_phone(self):
        """Verify duplicate detection after normalisation."""

        with self.assertRaises(ValueError):

            self.manager.add_contact(
                "Duplicate",
                "07700 900101"
            )

    def test_get_contact(self):
        """Verify retrieval using a unique contact ID."""

        result = self.manager.get_contact(
            self.contact.contact_id
        )

        self.assertEqual(result.name, "James Smith")

    def test_get_contact_by_phone(self):
        """Verify retrieval using the phone index."""

        result = self.manager.get_contact_by_phone(
            "07700900101"
        )

        self.assertEqual(result.name, "James Smith")

    def test_update_contact(self):
        """Verify successful modification of contact details."""

        result = self.manager.update_contact(
            self.contact.contact_id,
            name="James Anderson"
        )

        self.assertEqual(
            result.name,
            "James Anderson"
        )

        self.assertEqual(
            result.contact_id,
            self.contact.contact_id
        )

    def test_update_phone_index(self):
        """Verify that phone indexes remain consistent."""

        self.manager.update_contact(
            self.contact.contact_id,
            phone="07700900199"
        )

        self.assertIsNone(
            self.manager.get_contact_by_phone(
                "07700900101"
            )
        )

        self.assertIsNotNone(
            self.manager.get_contact_by_phone(
                "07700900199"
            )
        )

    def test_update_duplicate_phone(self):
        """Verify that updates cannot introduce duplicates."""

        second = self.manager.add_contact(
            "Sarah",
            "07700900102"
        )

        with self.assertRaises(ValueError):

            self.manager.update_contact(
                second.contact_id,
                phone="07700900101"
            )

    def test_update_invalid_contact(self):
        """Verify rejection of invalid contact updates."""

        with self.assertRaises(ValueError):

            self.manager.update_contact(
                self.contact.contact_id,
                name=""
            )

        # Original contact must remain unchanged
        self.assertEqual(
            self.manager.get_contact(
                self.contact.contact_id
            ).name,
            "James Smith"
        )

    def test_delete_contact(self):
        """Verify deletion from all relevant data structures."""

        self.assertTrue(
            self.manager.delete_contact(
                self.contact.contact_id
            )
        )

        self.assertEqual(
            len(self.manager.get_all_contacts()),
            0
        )

        self.assertIsNone(
            self.manager.get_contact_by_phone(
                "07700900101"
            )
        )

    def test_delete_missing_contact(self):
        """Verify deletion of a nonexistent contact."""

        self.assertFalse(
            self.manager.delete_contact("invalid-id")
        )

    def test_toggle_favourite(self):
        """Verify adding and removing favourite contacts."""

        self.assertTrue(
            self.manager.toggle_favourite(
                self.contact.contact_id
            )
        )

        self.assertEqual(
            len(self.manager.get_favourites()),
            1
        )

        self.assertFalse(
            self.manager.toggle_favourite(
                self.contact.contact_id
            )
        )

    def test_category_filter(self):
        """Verify category-based contact filtering."""

        result = self.manager.get_contacts_by_category(
            "Work"
        )

        self.assertEqual(len(result), 1)

    def test_linear_search(self):
        """Verify integration of linear searching."""

        result = self.manager.search_contacts(
            "James",
            algorithm="linear"
        )

        self.assertEqual(len(result["results"]), 1)

    def test_binary_search(self):
        """Verify integration of binary searching."""

        result = self.manager.search_contacts(
            "James Smith",
            algorithm="binary"
        )

        self.assertEqual(len(result["results"]), 1)

        self.assertIn("preparation_time", result)

    def test_hash_search(self):
        """Verify integration of hash-based searching."""

        result = self.manager.search_contacts(
            "07700900101",
            field="phone",
            algorithm="hash"
        )

        self.assertEqual(len(result["results"]), 1)

    def test_merge_sort(self):
        """Verify integration of Merge Sort."""

        self.manager.add_contact(
            "Alex Brown",
            "07700900102"
        )

        result = self.manager.sort_contacts()

        self.assertEqual(
            result["results"][0].name,
            "Alex Brown"
        )

    def test_persistent_storage(self):
        """Verify that contacts survive application restarts."""

        restored = ContactManager(self.file_path)

        self.assertEqual(
            len(restored.get_all_contacts()),
            1
        )

        self.assertEqual(
            restored.get_all_contacts()[0].name,
            "James Smith"
        )

    def test_favourite_persistence(self):
        """Verify that favourite status is saved correctly."""

        self.manager.toggle_favourite(
            self.contact.contact_id
        )

        restored = ContactManager(self.file_path)

        self.assertEqual(
            len(restored.get_favourites()),
            1
        )

    def test_statistics(self):
        """Verify dashboard statistics."""

        statistics = self.manager.get_statistics()

        self.assertEqual(
            statistics["total_contacts"],
            1
        )

        self.assertEqual(
            statistics["total_categories"],
            1
        )

    def test_corrupted_storage(self):
        """Verify that corrupted JSON is detected."""

        self.file_path.write_text(
            "invalid json",
            encoding="utf-8"
        )

        with self.assertRaises(ValueError):
            ContactManager(self.file_path)

    def test_empty_storage(self):
        """Verify initialisation with a missing storage file."""

        manager = ContactManager(
            Path(self.temp_directory.name)
            / "empty.json"
        )

        self.assertEqual(
            manager.get_all_contacts(),
            []
        )

    def test_invalid_algorithm(self):
        """Verify rejection of unsupported algorithms."""

        with self.assertRaises(ValueError):

            self.manager.sort_contacts(
                algorithm="invalid"
            )

    def test_failed_save_rollback(self):
        """Verify restoration of state after a failed save."""

        with patch.object(
            self.manager.storage,
            "save_contacts",
            side_effect=OSError("Simulated storage failure")
        ):

            with self.assertRaises(OSError):

                self.manager.add_contact(
                    "Sarah",
                    "07700900102"
                )

        self.assertEqual(
            len(self.manager.get_all_contacts()),
            1
        )

        self.assertIsNone(
            self.manager.get_contact_by_phone(
                "07700900102"
            )
        )


if __name__ == "__main__":
    unittest.main()