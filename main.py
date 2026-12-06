from tempfile import TemporaryDirectory
from pathlib import Path

from services.contact_manager import ContactManager


def main():
    """Demonstrate the contact management service."""

    # Use temporary storage to avoid modifying real contacts
    with TemporaryDirectory() as directory:

        file_path = Path(directory) / "contacts.json"

        manager = ContactManager(file_path)

        print("=" * 55)
        print("CONTACTHUB - CONTACT MANAGEMENT SYSTEM")
        print("=" * 55)

        # Add sample contact records
        first_contact = manager.add_contact(
            name="James Smith",
            phone="07700900101",
            email="james@example.com",
            address="London",
            category="Work"
        )

        second_contact = manager.add_contact(
            name="Sarah Johnson",
            phone="07700900102",
            email="sarah@example.com",
            address="Manchester",
            category="Friends"
        )

        manager.add_contact(
            name="Emily Wilson",
            phone="07700900103",
            email="emily@example.com",
            address="Birmingham",
            category="Family"
        )

        print("\nAll contacts:")

        for contact in manager.get_all_contacts():
            print(contact)

        # Demonstrate duplicate phone detection
        print("\nDuplicate detection:")

        try:
            manager.add_contact(
                "Duplicate Contact",
                "07700 900101"
            )

        except ValueError as error:
            print(error)

        # Update an existing contact
        print("\nUpdating contact:")

        updated_contact = manager.update_contact(
            first_contact.contact_id,
            name="James Anderson",
            category="Family"
        )

        print(updated_contact)

        # Add a contact to favourites
        manager.toggle_favourite(
            first_contact.contact_id
        )

        print("\nFavourite contacts:")

        for contact in manager.get_favourites():
            print(contact)

        # Search contacts using linear search
        print("\nLinear search:")

        result = manager.search_contacts(
            "James",
            field="name",
            algorithm="linear"
        )

        for contact in result["results"]:
            print(contact)

        # Search contacts using the custom hash map
        print("\nHash search:")

        result = manager.search_contacts(
            "07700900102",
            field="phone",
            algorithm="hash"
        )

        for contact in result["results"]:
            print(contact)

        # Sort contacts alphabetically using Merge Sort
        print("\nSorted contacts:")

        result = manager.sort_contacts(
            field="name",
            algorithm="merge"
        )

        for contact in result["results"]:
            print(contact)

        # Delete an existing contact
        manager.delete_contact(
            second_contact.contact_id
        )

        print("\nContact deleted successfully.")

        # Reload contacts to demonstrate persistent storage
        restored_manager = ContactManager(file_path)

        print("\nRestored contacts:")

        for contact in restored_manager.get_all_contacts():
            print(contact)

        print("\nApplication statistics:")

        for key, value in restored_manager.get_statistics().items():
            print(f"{key}: {value}")


if __name__ == "__main__":
    main()