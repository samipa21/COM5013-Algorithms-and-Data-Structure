import unittest

from data_structures.hash_map import HashMap
from models.contact import Contact


class TestHashMap(unittest.TestCase):
    """Unit tests for the custom hash map implementation."""

    def setUp(self):
        """Create a fresh hash map before each test."""

        self.hash_map = HashMap()

    def test_insert(self):
        """Verify insertion of a new key-value pair."""

        self.hash_map.put("101", "James")

        self.assertEqual(
            self.hash_map.get("101"),
            "James"
        )

    def test_update(self):
        """Verify that an existing value can be updated."""

        self.hash_map.put("101", "James")
        self.hash_map.put("101", "Sarah")

        self.assertEqual(
            self.hash_map.get("101"),
            "Sarah"
        )

        # Updating an existing key must not increase the size
        self.assertEqual(len(self.hash_map), 1)

    def test_remove(self):
        """Verify that an existing entry can be removed."""

        self.hash_map.put("101", "James")

        self.assertTrue(self.hash_map.remove("101"))
        self.assertIsNone(self.hash_map.get("101"))

    def test_missing_key(self):
        """Verify retrieval of a nonexistent key."""

        self.assertIsNone(self.hash_map.get("999"))

    def test_remove_missing_key(self):
        """Verify deletion of a nonexistent key."""

        self.assertFalse(self.hash_map.remove("999"))

    def test_empty_hash_map(self):
        """Verify that a new hash map contains no entries."""

        self.assertEqual(len(self.hash_map), 0)
        self.assertEqual(self.hash_map.values(), [])

    def test_contains(self):
        """Verify membership checking."""

        self.hash_map.put("101", "James")

        self.assertTrue(self.hash_map.contains("101"))
        self.assertFalse(self.hash_map.contains("999"))

    def test_collision_handling(self):
        """Verify that colliding keys remain accessible."""

        # Use a small capacity to deliberately create a collision
        hash_map = HashMap(capacity=4)

        hash_map.put("a", "James")
        hash_map.put("e", "Sarah")

        # Both keys should produce the same bucket index
        self.assertEqual(
            hash_map._hash("a"),
            hash_map._hash("e")
        )

        self.assertEqual(hash_map.get("a"), "James")
        self.assertEqual(hash_map.get("e"), "Sarah")
        self.assertEqual(hash_map.collision_count(), 1)

    def test_collision_removal(self):
        """Verify deletion does not remove other colliding keys."""

        hash_map = HashMap(capacity=4)

        hash_map.put("a", "James")
        hash_map.put("e", "Sarah")

        hash_map.remove("a")

        self.assertIsNone(hash_map.get("a"))
        self.assertEqual(hash_map.get("e"), "Sarah")

    def test_dynamic_resizing(self):
        """Verify automatic resizing when the load factor increases."""

        hash_map = HashMap(capacity=4)

        for index in range(20):
            hash_map.put(str(index), index)

        self.assertGreater(hash_map.capacity, 4)
        self.assertEqual(len(hash_map), 20)

        # Verify all entries remain accessible after resizing
        for index in range(20):
            self.assertEqual(
                hash_map.get(str(index)),
                index
            )

    def test_contact_object_storage(self):
        """Verify that Contact objects can be stored and retrieved."""

        contact = Contact("James Smith", "07700900123")

        self.hash_map.put(contact.phone, contact)

        result = self.hash_map.get(contact.phone)

        self.assertEqual(result.name, "James Smith")

    def test_clear(self):
        """Verify that all entries can be removed."""

        self.hash_map.put("101", "James")
        self.hash_map.put("102", "Sarah")

        self.hash_map.clear()

        self.assertEqual(len(self.hash_map), 0)

    def test_large_dataset(self):
        """Verify storage and retrieval of 10,000 entries."""

        for index in range(10000):
            self.hash_map.put(str(index), index)

        self.assertEqual(len(self.hash_map), 10000)
        self.assertEqual(self.hash_map.get("9999"), 9999)

    def test_none_value(self):
        """Verify membership checking for a stored None value."""

        self.hash_map.put("101", None)

        self.assertTrue(self.hash_map.contains("101"))

    def test_invalid_capacity(self):
        """Verify that invalid initial capacity is rejected."""

        with self.assertRaises(ValueError):
            HashMap(capacity=0)


if __name__ == "__main__":
    unittest.main()