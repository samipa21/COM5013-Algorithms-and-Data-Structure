from models.contact import Contact


def main():
    """Entry point for testing the Contact model."""

    # Create a sample contact with valid information
    contact = Contact(
        name="James Smith",
        phone="+44 7700 900123",
        email="james@example.com",
        address="London, United Kingdom",
        category="Work"
    )

    # Display confirmation and basic contact information
    print("Contact created successfully!")
    print(contact)

    # Display all contact attributes
    print("\nContact details:")

    for key, value in contact.to_dict().items():
        print(f"{key}: {value}")


# Execute the main function when the file is run directly
if __name__ == "__main__":
    main()