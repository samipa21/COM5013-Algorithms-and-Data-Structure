import csv

from models.contact import Contact
from algorithms.searching import SearchAlgorithms


class CSVService:
    """Handles bulk contact import and export operations."""

    FIELDS = [
        "name",
        "phone",
        "email",
        "address",
        "category",
        "favourite"
    ]

    @staticmethod
    def export_contacts(contacts, file_path):
        """Export contact records into a CSV file."""

        with open(
            file_path,
            "w",
            newline="",
            encoding="utf-8-sig"
        ) as file:

            writer = csv.DictWriter(
                file,
                fieldnames=CSVService.FIELDS
            )

            writer.writeheader()

            # Export only user-facing contact attributes
            for contact in contacts:

                writer.writerow({
                    "name": contact.name,
                    "phone": contact.phone,
                    "email": contact.email,
                    "address": contact.address,
                    "category": contact.category,
                    "favourite": contact.favourite
                })

        return len(contacts)

    @staticmethod
    def import_contacts(manager, file_path):
        """Validate and import contacts using a single bulk save."""

        imported_contacts = []
        errors = []
        duplicates = 0

        # Store existing phone keys for duplicate detection
        existing_phones = set(
            manager.phone_index.keys()
        )

        with open(
            file_path,
            "r",
            newline="",
            encoding="utf-8-sig"
        ) as file:

            reader = csv.DictReader(file)

            # Verify mandatory CSV columns
            if not reader.fieldnames or not {
                "name", "phone"
            }.issubset(reader.fieldnames):

                raise ValueError(
                    "CSV must contain name and phone columns."
                )

            for row_number, row in enumerate(reader, start=2):

                try:

                    # Validate each record using the Contact model
                    contact = Contact(
                        name=row.get("name") or "",
                        phone=row.get("phone") or "",
                        email=row.get("email") or "",
                        address=row.get("address") or "",
                        category=row.get("category") or "Other",
                        favourite=(
                            (row.get("favourite") or "")
                            .strip().casefold()
                            in {"true", "yes", "1"}
                        )
                    )

                    phone_key = (
                        SearchAlgorithms.normalise_phone(
                            contact.phone
                        )
                    )

                    # Detect duplicates in existing and imported records
                    if phone_key in existing_phones:

                        duplicates += 1
                        continue

                    existing_phones.add(phone_key)

                    imported_contacts.append(contact)

                except (ValueError, TypeError) as error:

                    errors.append({
                        "row": row_number,
                        "error": str(error)
                    })

        # Persist all valid records in a single operation
        if imported_contacts:

            manager.add_contacts_bulk(imported_contacts)

        return {
            "imported": len(imported_contacts),
            "duplicates": duplicates,
            "invalid": len(errors),
            "errors": errors
        }