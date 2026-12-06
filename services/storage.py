import json
from pathlib import Path

from models.contact import Contact


class ContactStorage:
    """Manages persistent storage of contact records."""

    def __init__(self, file_path=None):
        """Initialise the JSON storage location."""

        if file_path is None:
            # Locate the data directory relative to the project root
            project_root = Path(__file__).resolve().parent.parent

            file_path = project_root / "data" / "contacts.json"

        self.file_path = Path(file_path)

        # Create the storage directory if it does not exist
        self.file_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

    def load_contacts(self):
        """Load stored contact records from the JSON file."""

        # A missing file represents a new contact directory
        if not self.file_path.exists():
            return []

        try:
            with self.file_path.open(
                "r", encoding="utf-8"
            ) as file:

                data = json.load(file)

            # Ensure the stored data has the expected structure
            if not isinstance(data, list):
                raise ValueError(
                    "Invalid contact storage format."
                )

            # Reconstruct Contact objects from dictionaries
            return [
                Contact.from_dict(record)
                for record in data
            ]

        except (
            json.JSONDecodeError,
            TypeError,
            AttributeError,
            ValueError
        ) as error:

            raise ValueError(
                f"Unable to load contact data: {error}"
            ) from error

    def save_contacts(self, contacts):
        """
        Save all contact records to JSON.

        Time complexity: O(n), assuming bounded record sizes.
        """

        # Convert Contact objects into serialisable dictionaries
        data = [
            contact.to_dict()
            for contact in contacts
        ]

        # Write to a temporary file before replacing the original
        temporary_file = self.file_path.with_suffix(".tmp")

        try:
            with temporary_file.open(
                "w", encoding="utf-8"
            ) as file:

                json.dump(
                    data,
                    file,
                    indent=4,
                    ensure_ascii=False
                )

            # Replace the original only after successful writing
            temporary_file.replace(self.file_path)

        finally:
            # Remove any temporary file left after a failed save
            if temporary_file.exists():
                temporary_file.unlink()