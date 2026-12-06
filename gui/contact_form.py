import tkinter as tk
from tkinter import ttk, messagebox


class ContactForm(tk.Toplevel):
    """Modal form for creating and editing contact records."""

    def __init__(self, parent, manager, on_save, contact=None):
        super().__init__(parent)

        self.manager = manager
        self.on_save = on_save
        self.contact = contact

        self.title(
            "Edit Contact" if contact else "Add Contact"
        )

        self.geometry("480x570")
        self.resizable(False, False)
        self.configure(bg="#ffffff")

        # Prevent interaction with the main window while editing
        self.transient(parent)
        self.grab_set()

        # Initialise form variables
        self.name_var = tk.StringVar()
        self.phone_var = tk.StringVar()
        self.email_var = tk.StringVar()
        self.category_var = tk.StringVar(value="Other")
        self.favourite_var = tk.BooleanVar(value=False)

        self.create_widgets()

        # Populate the form when editing an existing contact
        if self.contact:
            self.populate_form()

        self.name_entry.focus_set()

    def create_widgets(self):
        """Create contact input fields and action buttons."""

        container = tk.Frame(
            self,
            bg="#ffffff",
            padx=30,
            pady=25
        )

        container.pack(fill="both", expand=True)

        tk.Label(
            container,
            text="Edit Contact" if self.contact else "New Contact",
            font=("Segoe UI", 22, "bold"),
            bg="#ffffff",
            fg="#0f172a"
        ).pack(anchor="w")

        tk.Label(
            container,
            text="Enter the contact information below.",
            font=("Segoe UI", 10),
            bg="#ffffff",
            fg="#64748b"
        ).pack(anchor="w", pady=(4, 18))

        self.name_entry = self.create_field(
            container,
            "Full Name *",
            self.name_var
        )

        self.create_field(
            container,
            "Phone Number *",
            self.phone_var
        )

        self.create_field(
            container,
            "Email Address",
            self.email_var
        )

        # Create a multiline postal address field
        tk.Label(
            container,
            text="Postal Address",
            bg="#ffffff",
            fg="#334155",
            font=("Segoe UI", 10, "bold")
        ).pack(anchor="w")

        self.address_input = tk.Text(
            container,
            height=3,
            font=("Segoe UI", 10),
            relief="solid",
            borderwidth=1
        )

        self.address_input.pack(
            fill="x",
            pady=(5, 12)
        )

        tk.Label(
            container,
            text="Category",
            bg="#ffffff",
            fg="#334155",
            font=("Segoe UI", 10, "bold")
        ).pack(anchor="w")

        categories = sorted(
            set(self.manager.get_categories())
            | {"Family", "Friends", "Work", "Business", "Other"}
        )

        ttk.Combobox(
            container,
            textvariable=self.category_var,
            values=categories,
            state="readonly"
        ).pack(fill="x", pady=(5, 12))

        ttk.Checkbutton(
            container,
            text="Mark as favourite",
            variable=self.favourite_var
        ).pack(anchor="w", pady=(0, 15))

        # Form action buttons
        buttons = tk.Frame(container, bg="#ffffff")
        buttons.pack(fill="x")

        ttk.Button(
            buttons,
            text="Cancel",
            command=self.destroy
        ).pack(side="right", padx=(8, 0))

        ttk.Button(
            buttons,
            text="Save Contact",
            style="Primary.TButton",
            command=self.save_contact
        ).pack(side="right")

    def create_field(self, parent, label, variable):
        """Create a labelled text input field."""

        tk.Label(
            parent,
            text=label,
            font=("Segoe UI", 10, "bold"),
            bg="#ffffff",
            fg="#334155"
        ).pack(anchor="w")

        entry = ttk.Entry(
            parent,
            textvariable=variable,
            font=("Segoe UI", 11)
        )

        entry.pack(fill="x", pady=(5, 12))

        return entry

    def populate_form(self):
        """Populate fields with existing contact information."""

        self.name_var.set(self.contact.name)
        self.phone_var.set(self.contact.phone)
        self.email_var.set(self.contact.email)
        self.category_var.set(self.contact.category)
        self.favourite_var.set(self.contact.favourite)

        self.address_input.insert(
            "1.0",
            self.contact.address
        )

    def save_contact(self):
        """Validate and save contact information."""

        data = {
            "name": self.name_var.get(),
            "phone": self.phone_var.get(),
            "email": self.email_var.get(),
            "address": self.address_input.get(
                "1.0", "end-1c"
            ),
            "category": self.category_var.get(),
            "favourite": self.favourite_var.get()
        }

        try:
            if self.contact:

                self.manager.update_contact(
                    self.contact.contact_id,
                    **data
                )

            else:
                self.manager.add_contact(**data)

        except (ValueError, OSError) as error:

            messagebox.showerror(
                "Unable to Save Contact",
                str(error),
                parent=self
            )

            return

        self.on_save()
        self.destroy()