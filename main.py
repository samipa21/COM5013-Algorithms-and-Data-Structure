from models.contact import Contact
from algorithms.sorting import SortingAlgorithms


def display_results(result):
    """Display sorted contacts and algorithm performance."""

    print("\nAlgorithm:", result["algorithm"])
    print("-" * 45)

    # Display the sorted contact records
    for contact in result["results"]:
        print(contact)

    # Display the number of key comparisons
    print("\nComparisons:", result["comparisons"])

    if "swaps" in result:
        print("Swaps:", result["swaps"])

    if "shifts" in result:
        print("Shifts:", result["shifts"])

    # Convert execution time into milliseconds
    print(
        f"Execution time: "
        f"{result['execution_time'] * 1000:.6f} ms"
    )


def main():
    """Demonstrate contact sorting algorithms."""

    # Create an intentionally unsorted contact list
    contacts = [
        Contact("Sarah Johnson", "07700900101"),
        Contact("James Smith", "07700900102"),
        Contact("Emily Wilson", "07700900103"),
        Contact("David Brown", "07700900104"),
        Contact("Michael Taylor", "07700900105")
    ]

    print("=" * 50)
    print("CONTACTHUB - SORTING ALGORITHM DEMONSTRATION")
    print("=" * 50)

    print("\nOriginal contact list:")

    for contact in contacts:
        print(contact)

    # Compare all three algorithms using identical input
    bubble_result = SortingAlgorithms.bubble_sort(
        contacts
    )

    insertion_result = SortingAlgorithms.insertion_sort(
        contacts
    )

    merge_result = SortingAlgorithms.merge_sort(
        contacts
    )

    display_results(bubble_result)
    display_results(insertion_result)
    display_results(merge_result)

    # Demonstrate descending alphabetical sorting
    print("\nDescending sorting demonstration:")

    descending_result = SortingAlgorithms.merge_sort(
        contacts,
        reverse=True
    )

    display_results(descending_result)


if __name__ == "__main__":
    main()