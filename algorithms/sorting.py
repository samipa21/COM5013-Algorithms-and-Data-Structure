from time import perf_counter


class SortingAlgorithms:
    """Provides sorting algorithms for contact records."""

    @staticmethod
    def _validate_field(field):
        """Validate the selected sorting attribute."""

        allowed_fields = [
            "name",
            "phone",
            "email",
            "address",
            "category",
            "created_at"
        ]

        if field not in allowed_fields:
            raise ValueError("Invalid sorting field.")

    @staticmethod
    def _get_key(contact, field):
        """Retrieve a case-insensitive sorting key."""

        return str(getattr(contact, field)).casefold()

    @staticmethod
    def bubble_sort(contacts, field="name", reverse=False):
        """
        Sort contacts using optimised Bubble Sort.

        Best-case time complexity: O(n)
        Average-case time complexity: O(n²)
        Worst-case time complexity: O(n²)
        Auxiliary space: O(n) due to copying the input list.
        """

        SortingAlgorithms._validate_field(field)

        start_time = perf_counter()

        # Copy the list to preserve the original contact records
        records = list(contacts)

        comparisons = 0
        swaps = 0
        n = len(records)

        # Repeatedly compare adjacent contact records
        for i in range(n - 1):

            swapped = False

            for j in range(n - i - 1):

                first = SortingAlgorithms._get_key(
                    records[j], field
                )

                second = SortingAlgorithms._get_key(
                    records[j + 1], field
                )

                comparisons += 1

                # Determine the required sorting direction
                should_swap = (
                    first < second if reverse
                    else first > second
                )

                if should_swap:

                    records[j], records[j + 1] = (
                        records[j + 1],
                        records[j]
                    )

                    swaps += 1
                    swapped = True

            # Stop early if the list is already sorted
            if not swapped:
                break

        execution_time = perf_counter() - start_time

        return {
            "algorithm": "Bubble Sort",
            "results": records,
            "comparisons": comparisons,
            "swaps": swaps,
            "execution_time": execution_time
        }

    @staticmethod
    def insertion_sort(contacts, field="name", reverse=False):
        """
        Sort contacts using Insertion Sort.

        Best-case time complexity: O(n)
        Average-case time complexity: O(n²)
        Worst-case time complexity: O(n²)
        Auxiliary space: O(n) due to copying the input list.
        """

        SortingAlgorithms._validate_field(field)

        start_time = perf_counter()

        records = list(contacts)

        comparisons = 0
        shifts = 0

        # Insert each record into its correct sorted position
        for i in range(1, len(records)):

            current = records[i]

            current_key = SortingAlgorithms._get_key(
                current, field
            )

            j = i - 1

            while j >= 0:

                previous_key = SortingAlgorithms._get_key(
                    records[j], field
                )

                comparisons += 1

                should_shift = (
                    previous_key < current_key if reverse
                    else previous_key > current_key
                )

                # Stop when the correct position is found
                if not should_shift:
                    break

                # Shift the existing record to the right
                records[j + 1] = records[j]

                shifts += 1
                j -= 1

            # Insert the current record into its correct position
            records[j + 1] = current

        execution_time = perf_counter() - start_time

        return {
            "algorithm": "Insertion Sort",
            "results": records,
            "comparisons": comparisons,
            "shifts": shifts,
            "execution_time": execution_time
        }

    @staticmethod
    def merge_sort(contacts, field="name", reverse=False):
        """
        Sort contacts using recursive Merge Sort.

        Best-case time complexity: O(n log n)
        Average-case time complexity: O(n log n)
        Worst-case time complexity: O(n log n)
        Auxiliary space complexity: O(n)
        """

        SortingAlgorithms._validate_field(field)

        start_time = perf_counter()

        comparisons = 0

        def merge(left, right):
            """Merge two sorted lists into one sorted list."""

            nonlocal comparisons

            merged = []
            i = 0
            j = 0

            # Compare records from both sorted halves
            while i < len(left) and j < len(right):

                left_key = SortingAlgorithms._get_key(
                    left[i], field
                )

                right_key = SortingAlgorithms._get_key(
                    right[j], field
                )

                comparisons += 1

                # Preserve the original order of equal keys
                choose_left = (
                    left_key >= right_key if reverse
                    else left_key <= right_key
                )

                if choose_left:

                    merged.append(left[i])
                    i += 1

                else:

                    merged.append(right[j])
                    j += 1

            # Append any remaining records
            merged.extend(left[i:])
            merged.extend(right[j:])

            return merged

        def divide(records):
            """Recursively divide the list into smaller lists."""

            # Base case: zero or one record is already sorted
            if len(records) <= 1:
                return records

            middle = len(records) // 2

            # Recursively sort both halves
            left = divide(records[:middle])
            right = divide(records[middle:])

            # Combine the sorted halves
            return merge(left, right)

        # Copy the original list before sorting
        sorted_records = divide(list(contacts))

        execution_time = perf_counter() - start_time

        return {
            "algorithm": "Merge Sort",
            "results": sorted_records,
            "comparisons": comparisons,
            "execution_time": execution_time
        }