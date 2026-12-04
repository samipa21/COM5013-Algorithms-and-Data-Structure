from models.contact import Contact
from data_structures.hash_map import HashMap


def main():
    """Demonstrate contact storage using a custom hash map."""

    # Initialise the custom hash map
    contact_map = HashMap()

    # Create sample contact objects
    contacts = [
        Contact(
            "James Smith",
            "07700900123",
            "james@example.com",
            "London",
            "Work"
        ),
        Contact(
            "Sarah Johnson",
            "07700900124",
            "sarah@example.com",
            "Manchester",
            "Friends"
        ),
        Contact(
            "Emily Wilson",
            "07700900125",
            "emily@example.com",
            "Birmingham",
            "Family"
        )
    ]

    # Store each contact using its phone number as the key
    for contact in contacts:
        contact_map.put(contact.phone, contact)

    print("=" * 50)
    print("CONTACTHUB - HASH MAP DEMONSTRATION")
    print("=" * 50)

    # Display all stored contacts
    print("\nStored contacts:")

    for contact in contact_map.values():
        print(contact)

    # Retrieve a contact using its phone number
    print("\nSearching for contact: 07700900124")

    result = contact_map.get("07700900124")

    if result:
        print("Contact found:", result)
    else:
        print("Contact not found.")

    # Display internal hash map statistics
    print("\nHash Map Statistics:")

    for key, value in contact_map.statistics().items():
        print(f"{key}: {value}")

    # Remove a contact from the hash map
    print("\nDeleting contact: 07700900123")

    if contact_map.remove("07700900123"):
        print("Contact deleted successfully.")

    print("\nRemaining contacts:", len(contact_map))


if __name__ == "__main__":
    main()