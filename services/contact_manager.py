from models.contact import Contact
from data_structures.hash_map import HashMap
from algorithms.searching import SearchAlgorithms
from algorithms.sorting import SortingAlgorithms
from services.storage import ContactStorage


class ContactManager:
    """
    Central service responsible for managing contact records.

    Integrates custom data structures, searching algorithms,
    sorting algorithms and persistent JSON storage.
    """

    def __init__(self, file_path=None):
        """Initialise the contact management system."""

        # Dynamic list containing all contact records
        self.contacts = []

        # Custom hash maps for efficient contact lookup
        self.phone_index = HashMap()
        self.id_index = HashMap()

        # Set containing IDs of favourite contacts
        self.favourites = set()

        # Initialise persistent storage
        self.storage = ContactStorage(file_path)

        # Load existing contacts and rebuild indexes
        self.load_contacts()

    def _normalise_phone(self, phone):
        """Convert phone numbers into consistent lookup keys."""

        return SearchAlgorithms.normalise_phone(phone)

    def _rebuild_indexes(self):
        """
        Rebuild hash maps and favourite records.

        Expected time complexity: O(n).
        """

        phone_index = HashMap()
        id_index = HashMap()
        favourites = set()

        for contact in self.contacts:

            phone_key = self._normalise_phone(
                contact.phone
            )

            # Prevent duplicate records in stored data
            if phone_index.contains(phone_key):
                raise ValueError(
                    "Duplicate phone number in stored contacts."
                )

            if id_index.contains(contact.contact_id):
                raise ValueError(
                    "Duplicate contact ID in stored contacts."
                )

            phone_index.put(phone_key, contact)

            id_index.put(
                contact.contact_id,
                contact
            )

            if contact.favourite:
                favourites.add(contact.contact_id)

        self.phone_index = phone_index
        self.id_index = id_index
        self.favourites = favourites

    def load_contacts(self):
        """Load existing contacts and rebuild data structures."""

        previous_contacts = self.contacts

        self.contacts = self.storage.load_contacts()

        try:
            self._rebuild_indexes()

        except ValueError:
            self.contacts = previous_contacts
            raise

    def save_contacts(self):
        """Persist all current contact records."""

        self.storage.save_contacts(self.contacts)

    def _commit_contacts(self, updated_contacts):
        """
        Save updated records and refresh internal indexes.

        Restore the previous in-memory state if saving fails.
        """

        previous_contacts = self.contacts

        self.contacts = updated_contacts

        try:
            self._rebuild_indexes()
            self.save_contacts()

        except Exception:

            # Restore the previous valid application state
            self.contacts = previous_contacts
            self._rebuild_indexes()

            raise

    def add_contact(
        self,
        name,
        phone,
        email="",
        address="",
        category="Other",
        favourite=False
    ):
        """Create and store a new contact."""

        # Validate contact information through the Contact model
        contact = Contact(
            name=name,
            phone=phone,
            email=email,
            address=address,
            category=category,
            favourite=favourite
        )

        phone_key = self._normalise_phone(
            contact.phone
        )

        # Use the custom hash map to detect duplicate numbers
        if self.phone_index.contains(phone_key):

            raise ValueError(
                "A contact with this phone number already exists."
            )

        # Add the contact and persist the updated directory
        updated_contacts = self.contacts + [contact]

        self._commit_contacts(updated_contacts)

        return contact

    def get_contact(self, contact_id):
        """
        Retrieve a contact using its unique identifier.

        Expected time complexity: O(1).
        """

        return self.id_index.get(contact_id)

    def get_contact_by_phone(self, phone):
        """
        Retrieve a contact using its phone number.

        Expected time complexity: O(1).
        """

        phone_key = self._normalise_phone(phone)

        return self.phone_index.get(phone_key)

    def get_all_contacts(self):
        """Return a shallow copy of the contact list."""

        return list(self.contacts)

    def update_contact(self, contact_id, **changes):
        """Update an existing contact while preserving its ID."""

        existing_contact = self.get_contact(contact_id)

        if existing_contact is None:
            raise ValueError("Contact not found.")

        # Restrict changes to editable contact fields
        allowed_fields = {
            "name",
            "phone",
            "email",
            "address",
            "category",
            "favourite"
        }

        if not set(changes).issubset(allowed_fields):
            raise ValueError("Invalid contact update field.")

        # Preserve existing attributes and apply requested changes
        updated_data = existing_contact.to_dict()

        updated_data.update(changes)

        # Revalidate all updated information
        updated_contact = Contact.from_dict(updated_data)

        phone_key = self._normalise_phone(
            updated_contact.phone
        )

        duplicate = self.phone_index.get(phone_key)

        # Ensure the updated phone does not belong to another contact
        if (
            duplicate is not None
            and duplicate.contact_id != contact_id
        ):

            raise ValueError(
                "Phone number belongs to another contact."
            )

        # Replace the matching record in the contact list
        updated_contacts = [
            updated_contact
            if contact.contact_id == contact_id
            else contact
            for contact in self.contacts
        ]

        self._commit_contacts(updated_contacts)

        return updated_contact

    def delete_contact(self, contact_id):
        """Remove an existing contact from the directory."""

        if self.get_contact(contact_id) is None:
            return False

        # Remove the matching contact from the dynamic list
        updated_contacts = [
            contact
            for contact in self.contacts
            if contact.contact_id != contact_id
        ]

        # Refresh indexes and persistent storage
        self._commit_contacts(updated_contacts)

        return True

    def toggle_favourite(self, contact_id):
        """Add or remove a contact from favourites."""

        contact = self.get_contact(contact_id)

        if contact is None:
            raise ValueError("Contact not found.")

        updated_contact = self.update_contact(
            contact_id,
            favourite=not contact.favourite
        )

        return updated_contact.favourite

    def get_favourites(self):
        """Retrieve contacts marked as favourites."""

        return [
            contact
            for contact in self.contacts
            if contact.contact_id in self.favourites
        ]

    def get_categories(self):
        """Return contact categories and their record counts."""

        categories = {}

        for contact in self.contacts:

            category = contact.category

            categories[category] = (
                categories.get(category, 0) + 1
            )

        return categories

    def get_contacts_by_category(self, category):
        """Retrieve contacts belonging to a selected category."""

        return [
            contact
            for contact in self.contacts
            if contact.category.casefold()
            == category.casefold()
        ]

    def search_contacts(
        self,
        query,
        field="name",
        algorithm="linear"
    ):
        """Search contact records using the selected algorithm."""

        if algorithm == "linear":

            return SearchAlgorithms.linear_search(
                self.contacts,
                query,
                field
            )

        elif algorithm == "binary":

            if field != "name":
                raise ValueError(
                    "Binary search currently supports names only."
                )

            # Binary search requires ascending sorted records
            sorting_result = SortingAlgorithms.merge_sort(
                self.contacts,
                field="name"
            )

            sorted_contacts = sorting_result["results"]

            result = SearchAlgorithms.binary_search(
                sorted_contacts,
                query
            )

            # Record sorting preparation separately
            result["preparation_time"] = (
                sorting_result["execution_time"]
            )

            result["total_execution_time"] = (
                result["execution_time"]
                + result["preparation_time"]
            )

            return result

        elif algorithm == "hash":

            if field != "phone":
                raise ValueError(
                    "Hash search requires a phone number."
                )

            return SearchAlgorithms.hash_search(
                self.phone_index,
                query
            )

        else:
            raise ValueError("Invalid searching algorithm.")

    def sort_contacts(
        self,
        field="name",
        algorithm="merge",
        reverse=False
    ):
        """Sort contacts using the selected sorting algorithm."""

        # Map algorithm names to their corresponding methods
        algorithms = {
            "merge": SortingAlgorithms.merge_sort,
            "bubble": SortingAlgorithms.bubble_sort,
            "insertion": SortingAlgorithms.insertion_sort
        }

        if algorithm not in algorithms:
            raise ValueError("Invalid sorting algorithm.")

        return algorithms[algorithm](
            self.contacts,
            field,
            reverse
        )

    def get_statistics(self):
        """Return statistics for the application dashboard."""

        return {
            "total_contacts": len(self.contacts),
            "total_favourites": len(self.favourites),
            "total_categories": len(self.get_categories()),
            "categories": self.get_categories(),
            "hash_map": self.phone_index.statistics()
        }
    def add_contacts_bulk(self, contacts):
        """
        Add multiple validated contacts in one operation.

        Expected time complexity: O(n + m),
        where n is the existing directory size
        and m is the number of imported contacts.
        """

        new_contacts = list(contacts)

        if not new_contacts:
            return 0

        # Ensure every imported record is a valid Contact object
        for contact in new_contacts:

            if not isinstance(contact, Contact):
                raise ValueError("Invalid contact object.")

            contact.validate()

        # Combine existing and imported records
        updated_contacts = self.contacts + new_contacts

        # Rebuild indexes and persist records only once.
        # Existing duplicate checks and rollback remain active.
        self._commit_contacts(updated_contacts)

        return len(new_contacts)