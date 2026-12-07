import unittest
import csv

from pathlib import Path
from tempfile import TemporaryDirectory

from services.contact_manager import ContactManager
from services.csv_service import CSVService


class TestCSVService(unittest.TestCase):
    """Test CSV import and export functionality."""

    def setUp(self):
        """Prepare isolated storage and CSV files."""

        self.directory = TemporaryDirectory()

        self.path = Path(self.directory.name)

        self.manager = ContactManager(
            self.path / "contacts.json"
        )

        self.csv_path = self.path / "contacts.csv"

    def tearDown(self):
        """Remove temporary test files."""

        self.directory.cleanup()

    def create_csv(self, rows):
        """Create a CSV file containing test records."""

        with self.csv_path.open(
            "w",
            newline="",
            encoding="utf-8"
        ) as file:

            writer = csv.writer(file)

            writer.writerow(["name", "phone"])
            writer.writerows(rows)

    def test_valid_import(self):
        """Verify successful import of valid contacts."""

        self.create_csv([
            ["James", "07700900101"],
            ["Sarah", "07700900102"]
        ])

        result = CSVService.import_contacts(
            self.manager,
            self.csv_path
        )

        self.assertEqual(result["imported"], 2)

        self.assertEqual(
            len(self.manager.get_all_contacts()),
            2
        )

    def test_duplicate_import(self):
        """Verify duplicate detection within imported records."""

        self.create_csv([
            ["James", "07700900101"],
            ["Duplicate", "07700 900101"]
        ])

        result = CSVService.import_contacts(
            self.manager,
            self.csv_path
        )

        self.assertEqual(result["imported"], 1)
        self.assertEqual(result["duplicates"], 1)

    def test_existing_duplicate(self):
        """Verify duplicate detection against existing contacts."""

        self.manager.add_contact(
            "James",
            "07700900101"
        )

        self.create_csv([
            ["Duplicate", "07700900101"]
        ])

        result = CSVService.import_contacts(
            self.manager,
            self.csv_path
        )

        self.assertEqual(result["imported"], 0)
        self.assertEqual(result["duplicates"], 1)

    def test_invalid_records(self):
        """Verify invalid records are rejected."""

        self.create_csv([
            ["", "07700900101"],
            ["Sarah", "invalid-phone"],
            ["David", "07700900103"]
        ])

        result = CSVService.import_contacts(
            self.manager,
            self.csv_path
        )

        self.assertEqual(result["imported"], 1)
        self.assertEqual(result["invalid"], 2)

    def test_empty_csv(self):
        """Verify handling of a header-only CSV file."""

        self.create_csv([])

        result = CSVService.import_contacts(
            self.manager,
            self.csv_path
        )

        self.assertEqual(result["imported"], 0)

    def test_invalid_headers(self):
        """Verify rejection of missing mandatory columns."""

        self.csv_path.write_text(
            "invalid,columns\nhello,world",
            encoding="utf-8"
        )

        with self.assertRaises(ValueError):

            CSVService.import_contacts(
                self.manager,
                self.csv_path
            )

    def test_csv_export(self):
        """Verify successful contact export."""

        self.manager.add_contact(
            "James",
            "07700900101"
        )

        count = CSVService.export_contacts(
            self.manager.get_all_contacts(),
            self.csv_path
        )

        self.assertEqual(count, 1)

        with self.csv_path.open(
            encoding="utf-8-sig"
        ) as file:

            records = list(csv.DictReader(file))

        self.assertEqual(records[0]["name"], "James")

        self.assertEqual(
            records[0]["phone"],
            "07700900101"
        )

    def test_import_persistence(self):
        """Verify imported contacts survive a restart."""

        self.create_csv([
            ["James", "07700900101"]
        ])

        CSVService.import_contacts(
            self.manager,
            self.csv_path
        )

        restored = ContactManager(
            self.path / "contacts.json"
        )

        self.assertEqual(
            len(restored.get_all_contacts()),
            1
        )

    def test_large_import(self):
        """Verify bulk import of 10,000 contact records."""

        rows = [
            [
                f"Contact {index}",
                f"078{index:08d}"
            ]
            for index in range(10000)
        ]

        self.create_csv(rows)

        result = CSVService.import_contacts(
            self.manager,
            self.csv_path
        )

        self.assertEqual(
            result["imported"],
            10000
        )

        self.assertEqual(
            len(self.manager.phone_index),
            10000
        )

    def test_export_import_roundtrip(self):
        """Verify preservation of contact information."""

        self.manager.add_contact(
            "James",
            "07700900101",
            email="james@example.com",
            category="Work",
            favourite=True
        )

        CSVService.export_contacts(
            self.manager.get_all_contacts(),
            self.csv_path
        )

        restored = ContactManager(
            self.path / "restored.json"
        )

        CSVService.import_contacts(
            restored,
            self.csv_path
        )

        contact = restored.get_all_contacts()[0]

        self.assertEqual(
            contact.email,
            "james@example.com"
        )

        self.assertEqual(contact.category, "Work")
        self.assertTrue(contact.favourite)


if __name__ == "__main__":
    unittest.main()