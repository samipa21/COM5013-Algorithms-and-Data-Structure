from models.contact import Contact
from data_structures.hash_map import HashMap
from algorithms.searching import SearchAlgorithms


def display_results(result):
    """Display search results and performance measurements."""

    print("\nAlgorithm:", result["algorithm"])

    if result["results"]:

        for contact in result["results"]:
            print("Contact found:", contact)

    else:
        print("No matching contacts found.")

    print("Comparisons:", result["comparisons"])

    # Convert execution time from seconds to milliseconds
    print(
        f"Execution time: "
        f"{result['execution_time'] * 1000:.6f} ms"
    )


def main():
    """Demonstrate different contact searching algorithms."""

    # Create sample contact records
    contacts = [
        Contact("David Smith", "07700900101"),
        Contact("Emily Wilson", "07700900102"),
        Contact("James Smith", "07700900103"),
        Contact("Michael Brown", "07700900104"),
        Contact("Sarah Johnson", "07700900105")
    ]

    # Initialise the custom hash map
    contact_map = HashMap()

    # Store contacts using normalised phone numbers
    for contact in contacts:

        phone = SearchAlgorithms.normalise_phone(
            contact.phone
        )

        contact_map.put(phone, contact)

    print("=" * 50)
    print("CONTACTHUB - SEARCH ALGORITHM DEMONSTRATION")
    print("=" * 50)

    # Demonstrate partial name searching
    linear_result = SearchAlgorithms.linear_search(
        contacts,
        "Smith",
        field="name"
    )

    display_results(linear_result)

    # Contacts are already sorted alphabetically in this example
    binary_result = SearchAlgorithms.binary_search(
        contacts,
        "Sarah Johnson"
    )

    display_results(binary_result)

    # Demonstrate exact phone number searching
    hash_result = SearchAlgorithms.hash_search(
        contact_map,
        "07700900103"
    )

    display_results(hash_result)


if __name__ == "__main__":
    main()