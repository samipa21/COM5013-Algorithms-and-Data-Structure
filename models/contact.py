import uuid
import re
from datetime import datetime


class Contact:
    """Represents an individual contact in the contact management system."""

    def __init__(
        self,
        name,
        phone,
        email="",
        address="",
        category="Other",
        favourite=False,
        contact_id=None,
        created_at=None
    ):
        # Generate a unique ID for each new contact
        self.contact_id = contact_id or str(uuid.uuid4())

        # Store contact information and remove unnecessary whitespace
        self.name = name.strip()
        self.phone = phone.strip()
        self.email = email.strip()
        self.address = address.strip()

        # Store contact category and favourite status
        self.category = category
        self.favourite = favourite

        # Record the contact creation date and time
        self.created_at = created_at or datetime.now().isoformat()

        # Validate contact details before accepting the record
        self.validate()

    def validate(self):
        """Validate required fields and contact information."""

        # Check whether the contact name is empty
        if not self.name:
            raise ValueError("Contact name cannot be empty.")

        # Restrict excessively long contact names
        if len(self.name) > 100:
            raise ValueError("Contact name is too long.")

        # Validate the phone number format using a regular expression
        if not re.fullmatch(r"\+?[0-9\s\-()]+", self.phone):
            raise ValueError("Invalid phone number.")

        # Remove formatting characters to count actual digits
        digits = re.sub(r"\D", "", self.phone)

        # Ensure the phone number contains a valid number of digits
        if not 7 <= len(digits) <= 15:
            raise ValueError(
                "Phone number must contain 7 to 15 digits."
            )

        # Validate the email address if one has been provided
        if self.email:
            pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"

            if not re.fullmatch(pattern, self.email):
                raise ValueError("Invalid email address.")

    def to_dict(self):
        """Convert the contact object into a dictionary for JSON storage."""

        return {
            "contact_id": self.contact_id,
            "name": self.name,
            "phone": self.phone,
            "email": self.email,
            "address": self.address,
            "category": self.category,
            "favourite": self.favourite,
            "created_at": self.created_at
        }

    @classmethod
    def from_dict(cls, data):
        """Reconstruct a Contact object from stored dictionary data."""

        # Unpack dictionary values into the class constructor
        return cls(**data)

    def __str__(self):
        """Return a readable representation of the contact."""

        return f"{self.name} - {self.phone}"

    def __repr__(self):
        """Return a representation useful for debugging."""

        return (
            f"Contact(name={self.name!r}, "
            f"phone={self.phone!r})"
        )