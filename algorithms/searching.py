from time import perf_counter
import re


class SearchAlgorithms:
    """Provides searching algorithms for contact records."""

    @staticmethod
    def normalise_phone(phone):
        """Remove formatting characters from a phone number."""

        return re.sub(r"\D", "", phone)

    @staticmethod
    def linear_search(contacts, query, field="name"):
        """
        Search contacts sequentially using partial matching.

        Time complexity: O(n)
        Auxiliary space complexity: O(1), excluding results.
        """

        start_time = perf_counter()

        results = []
        comparisons = 0

        # Normalise the search query for case-insensitive matching
        query = query.strip().casefold()

        # Validate the selected search field
        allowed_fields = [
            "name", "phone", "email", "address", "category"
        ]

        if field not in allowed_fields:
            raise ValueError("Invalid search field.")

        # Normalise phone numbers before comparison
        if field == "phone":
            query = SearchAlgorithms.normalise_phone(query)

        # Return no matches for an empty search query
        if query:
            for contact in contacts:

                # Retrieve the selected contact attribute
                value = str(getattr(contact, field)).casefold()

                if field == "phone":
                    value = SearchAlgorithms.normalise_phone(value)

                comparisons += 1

                # Support partial matching
                if query in value:
                    results.append(contact)

        execution_time = perf_counter() - start_time

        return {
            "algorithm": "Linear Search",
            "results": results,
            "comparisons": comparisons,
            "execution_time": execution_time
        }

    @staticmethod
    def binary_search(contacts, query):
        """
        Find an exact contact name in an ascending sorted list.

        The input list must already be sorted by casefolded name.

        Best-case time complexity: O(1)
        Average-case time complexity: O(log n)
        Worst-case time complexity: O(log n)
        Auxiliary space complexity: O(1)
        """

        start_time = perf_counter()

        query = query.strip().casefold()
        comparisons = 0
        results = []

        # Define the initial search boundaries
        left = 0
        right = len(contacts) - 1

        while query and left <= right:

            # Calculate the middle position
            middle = (left + right) // 2

            middle_name = contacts[middle].name.casefold()

            comparisons += 1

            # Return the contact if an exact match is found
            if middle_name == query:
                results.append(contacts[middle])
                break

            # Discard the left half of the search space
            elif middle_name < query:
                left = middle + 1

            # Discard the right half of the search space
            else:
                right = middle - 1

        execution_time = perf_counter() - start_time

        return {
            "algorithm": "Binary Search",
            "results": results,
            "comparisons": comparisons,
            "execution_time": execution_time
        }

    @staticmethod
    def hash_search(contact_map, phone):
        """
        Retrieve a contact using its normalised phone number.

        Average time complexity: O(1)
        Worst-case time complexity: O(n)
        Auxiliary space complexity: O(1)

        Assumes bounded phone number lengths.
        """

        start_time = perf_counter()

        # Convert the phone number into a consistent key format
        phone = SearchAlgorithms.normalise_phone(phone)

        results = []
        comparisons = 0

        if phone:
            # Calculate the bucket containing the search key
            index = contact_map._hash(phone)

            bucket = contact_map.buckets[index]

            # Search the selected bucket for the matching key
            for key, contact in bucket:
                comparisons += 1

                if key == phone:
                    results.append(contact)
                    break

        execution_time = perf_counter() - start_time

        return {
            "algorithm": "Hash Search",
            "results": results,
            "comparisons": comparisons,
            "execution_time": execution_time
        }