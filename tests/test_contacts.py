import unittest

from models.contact import Contact


class TestContact(unittest.TestCase):
    """Unit tests for the Contact model and input validation."""

    def test_valid_contact(self):
        """Verify that a valid contact can be created."""

        contact = Contact("James Smith", "07700900123")

        self.assertEqual(contact.name, "James Smith")

    def test_empty_name(self):
        """Verify that empty contact names are rejected."""

        with self.assertRaises(ValueError):
            Contact("", "07700900123")

    def test_invalid_phone(self):
        """Verify that alphabetic phone numbers are rejected."""

        with self.assertRaises(ValueError):
            Contact("James", "abc123")

    def test_short_phone(self):
        """Verify that excessively short phone numbers are rejected."""

        with self.assertRaises(ValueError):
            Contact("James", "123")

    def test_invalid_email(self):
        """Verify that incorrectly formatted emails are rejected."""

        with self.assertRaises(ValueError):
            Contact(
                "James",
                "07700900123",
                email="invalid-email"
            )

    def test_unique_contact_id(self):
        """Verify that different contacts receive unique identifiers."""

        first = Contact("James", "07700900123")
        second = Contact("Sarah", "07700900124")

        self.assertNotEqual(
            first.contact_id,
            second.contact_id
        )

    def test_serialisation(self):
        """Verify that contact objects can be converted into dictionaries."""

        contact = Contact("James", "07700900123")

        # Convert the contact object into a dictionary
        data = contact.to_dict()

        self.assertEqual(data["name"], "James")
        self.assertEqual(data["phone"], "07700900123")

    def test_deserialisation(self):
        """Verify that contact objects can be restored from dictionaries."""

        contact = Contact("James", "07700900123")

        # Reconstruct the contact using its dictionary representation
        restored = Contact.from_dict(contact.to_dict())

        self.assertEqual(
            contact.contact_id,
            restored.contact_id
        )

    def test_unicode_name(self):
        """Verify support for names containing Unicode characters."""

        contact = Contact("José García", "07700900123")

        self.assertEqual(contact.name, "José García")


# Execute all unit tests when the file is run directly
if __name__ == "__main__":
    unittest.main()