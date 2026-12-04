class HashMap:
    """
    Custom hash map using separate chaining for collision handling.

    Supports insertion, retrieval, deletion, dynamic resizing
    and membership checking.
    """

    def __init__(self, capacity=16):
        """Initialise the hash map with empty buckets."""

        if capacity <= 0:
            raise ValueError("Capacity must be greater than zero.")

        self.capacity = capacity
        self.size = 0
        self.load_factor_threshold = 0.75

        # Each bucket contains a list of key-value pairs
        self.buckets = [[] for _ in range(self.capacity)]

    def _hash(self, key):
        """
        Calculate the bucket index using a polynomial hash function.

        Time complexity: O(k), where k is the key length.
        """

        hash_value = 0

        # Convert the key into characters and calculate its hash
        for character in str(key):
            hash_value = (
                hash_value * 31 + ord(character)
            ) % self.capacity

        return hash_value

    def put(self, key, value):
        """
        Insert a new key-value pair or update an existing value.

        Average time complexity: O(1) amortised.
        Worst-case time complexity: O(n).
        """

        index = self._hash(key)
        bucket = self.buckets[index]

        # Update the value if the key already exists
        for position, (existing_key, _) in enumerate(bucket):
            if existing_key == key:
                bucket[position] = (key, value)
                return

        # Store the new pair in the appropriate bucket
        bucket.append((key, value))
        self.size += 1

        # Resize when the load factor exceeds the threshold
        if self.load_factor() > self.load_factor_threshold:
            self._resize()

    def get(self, key, default=None):
        """
        Retrieve the value associated with a key.

        Average time complexity: O(1).
        Worst-case time complexity: O(n).
        """

        index = self._hash(key)

        # Search only within the calculated bucket
        for existing_key, value in self.buckets[index]:
            if existing_key == key:
                return value

        # Return the default value if the key does not exist
        return default

    def remove(self, key):
        """
        Remove a key-value pair from the hash map.

        Average time complexity: O(1).
        Worst-case time complexity: O(n).
        """

        index = self._hash(key)
        bucket = self.buckets[index]

        # Locate the matching key within the bucket
        for position, (existing_key, _) in enumerate(bucket):
            if existing_key == key:
                bucket.pop(position)
                self.size -= 1
                return True

        return False

    def contains(self, key):
        """Check whether a key exists in the hash map."""

        index = self._hash(key)

        # Check keys directly to support values containing None
        for existing_key, _ in self.buckets[index]:
            if existing_key == key:
                return True

        return False

    def load_factor(self):
        """Calculate the ratio of stored entries to total buckets."""

        return self.size / self.capacity

    def _resize(self):
        """
        Double the hash map capacity and rehash existing entries.

        Time complexity: O(n), assuming bounded key lengths
        and well-distributed hashes.
        """

        old_buckets = self.buckets

        # Increase capacity to reduce bucket congestion
        self.capacity *= 2

        # Initialise the new bucket structure
        self.buckets = [[] for _ in range(self.capacity)]
        self.size = 0

        # Recalculate the bucket index for every stored entry
        for bucket in old_buckets:
            for key, value in bucket:
                self.put(key, value)

    def keys(self):
        """Return a list containing all stored keys."""

        return [
            key
            for bucket in self.buckets
            for key, _ in bucket
        ]

    def values(self):
        """Return a list containing all stored values."""

        return [
            value
            for bucket in self.buckets
            for _, value in bucket
        ]

    def items(self):
        """Return all stored key-value pairs."""

        return [
            (key, value)
            for bucket in self.buckets
            for key, value in bucket
        ]

    def clear(self):
        """Remove all entries while retaining the current capacity."""

        self.buckets = [[] for _ in range(self.capacity)]
        self.size = 0

    def collision_count(self):
        """
        Count entries sharing buckets with other entries.

        This measures current bucket congestion rather than
        the total number of historical collision events.
        """

        return sum(
            max(0, len(bucket) - 1)
            for bucket in self.buckets
        )

    def statistics(self):
        """Return hash map statistics for performance analysis."""

        return {
            "size": self.size,
            "capacity": self.capacity,
            "load_factor": self.load_factor(),
            "collisions": self.collision_count(),
            "empty_buckets": sum(
                1 for bucket in self.buckets if not bucket
            ),
            "maximum_chain_length": max(
                len(bucket) for bucket in self.buckets
            )
        }

    def __len__(self):
        """Return the number of stored entries."""

        return self.size

    def __contains__(self, key):
        """Support Python's membership operator."""

        return self.contains(key)