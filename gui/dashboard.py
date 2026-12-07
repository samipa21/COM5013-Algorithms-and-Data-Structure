import tkinter as tk
from tkinter import ttk, messagebox
from tkinter import filedialog
from services.csv_service import CSVService
from gui.contact_form import ContactForm
from services.contact_manager import ContactManager
from algorithms.sorting import SortingAlgorithms
from gui.performance import PerformanceWindow

class ContactDashboard:
    """Main graphical interface for the ContactHub application."""

    # Application colour palette
    BG = "#f1f5f9"
    SIDEBAR = "#101d33"
    PRIMARY = "#2563eb"
    WHITE = "#ffffff"
    TEXT = "#0f172a"
    MUTED = "#64748b"

    def __init__(self, root):
        """Initialise the application and its interface."""

        self.root = root

        self.root.title("ContactHub | Contact Management System")
        self.root.geometry("1280x780")
        self.root.minsize(1050, 680)
        self.root.configure(bg=self.BG)

        # Initialise the backend contact management service
        self.manager = ContactManager()

        self.current_view = "All Contacts"

        # Variables used by search and sorting controls
        self.search_var = tk.StringVar()
        self.field_var = tk.StringVar(value="name")
        self.search_algorithm = tk.StringVar(value="linear")

        self.sort_field = tk.StringVar(value="name")
        self.sort_algorithm = tk.StringVar(value="merge")
        self.sort_direction = tk.StringVar(value="Ascending")

        self.category_var = tk.StringVar(value="All Categories")

        self.status_var = tk.StringVar(value="Ready")
        self.metrics_var = tk.StringVar(
            value="No algorithm executed yet."
        )

        self.configure_styles()
        self.create_layout()
        self.refresh_dashboard()
    def import_contacts(self):
        """Import contact records from a selected CSV file."""

        file_path = filedialog.askopenfilename(
            title="Import Contacts",
            filetypes=[("CSV Files", "*.csv")]
        )

        # Stop if the user cancels file selection
        if not file_path:
            return

        try:

            result = CSVService.import_contacts(
                self.manager,
                file_path
            )

            self.refresh_dashboard()

            summary = (
                f"Successfully imported: {result['imported']}\n"
                f"Duplicates skipped: {result['duplicates']}\n"
                f"Invalid records: {result['invalid']}"
            )

            # Display details of invalid records
            if result["errors"]:

                summary += "\n\nValidation errors:\n"

                for error in result["errors"][:5]:

                    summary += (
                        f"Row {error['row']}: "
                        f"{error['error']}\n"
                    )

                if len(result["errors"]) > 5:

                    summary += "\nAdditional errors omitted."

            messagebox.showinfo(
                "Import Summary",
                summary
            )

        except (ValueError, OSError, UnicodeError) as error:

            messagebox.showerror(
                "Import Failed",
                str(error)
            )
    def export_contacts(self):
        """Export the complete contact directory to CSV."""

        contacts = self.manager.get_all_contacts()

        if not contacts:

            messagebox.showwarning(
                "No Contacts",
                "There are no contacts to export."
            )

            return

        file_path = filedialog.asksaveasfilename(
            title="Export Contacts",
            defaultextension=".csv",
            initialfile="contacthub_contacts.csv",
            filetypes=[("CSV Files", "*.csv")]
        )

        if not file_path:
            return

        try:

            count = CSVService.export_contacts(
                contacts,
                file_path
            )

            messagebox.showinfo(
                "Export Successful",
                f"{count} contacts exported successfully."
            )

        except (ValueError, OSError) as error:

            messagebox.showerror(
                "Export Failed",
                str(error)
            )
    def configure_styles(self):
        """Configure consistent application widget styles."""

        style = ttk.Style()

        style.theme_use("clam")

        style.configure(
            "TButton",
            font=("Segoe UI", 10),
            padding=(12, 8)
        )

        style.configure(
            "Primary.TButton",
            background=self.PRIMARY,
            foreground=self.WHITE,
            borderwidth=0,
            font=("Segoe UI", 10, "bold")
        )

        style.map(
            "Primary.TButton",
            background=[("active", "#1d4ed8")]
        )

        style.configure(
            "Danger.TButton",
            background="#dc2626",
            foreground=self.WHITE,
            borderwidth=0
        )

        style.map(
            "Danger.TButton",
            background=[("active", "#b91c1c")]
        )

        style.configure(
            "Treeview",
            background=self.WHITE,
            fieldbackground=self.WHITE,
            foreground=self.TEXT,
            rowheight=38,
            font=("Segoe UI", 10),
            borderwidth=0
        )

        style.configure(
            "Treeview.Heading",
            background="#e2e8f0",
            foreground="#334155",
            font=("Segoe UI", 10, "bold"),
            padding=10
        )

        style.map(
            "Treeview",
            background=[("selected", "#dbeafe")],
            foreground=[("selected", "#1e40af")]
        )

        style.configure(
            "TEntry",
            padding=7
        )

        style.configure(
            "TCombobox",
            padding=5
        )

        style.configure(
            "TCheckbutton",
            background=self.WHITE
        )

    def create_layout(self):
        """Construct the sidebar and main application workspace."""

        self.create_sidebar()

        self.content = tk.Frame(
            self.root,
            bg=self.BG,
            padx=25,
            pady=20
        )

        self.content.pack(
            side="left",
            fill="both",
            expand=True
        )

        self.create_header()
        self.create_statistics()
        self.create_search_controls()
        self.create_contact_table()
        self.create_footer()

    def create_sidebar(self):
        """Create application branding and navigation."""

        sidebar = tk.Frame(
            self.root,
            bg=self.SIDEBAR,
            width=220
        )

        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        tk.Label(
            sidebar,
            text="ContactHub",
            bg=self.SIDEBAR,
            fg=self.WHITE,
            font=("Segoe UI", 23, "bold")
        ).pack(anchor="w", padx=20, pady=(30, 2))

        tk.Label(
            sidebar,
            text="CONTACT MANAGEMENT",
            bg=self.SIDEBAR,
            fg="#94a3b8",
            font=("Segoe UI", 9)
        ).pack(anchor="w", padx=20)

        tk.Label(
            sidebar,
            text="WORKSPACE",
            bg=self.SIDEBAR,
            fg="#64748b",
            font=("Segoe UI", 9, "bold")
        ).pack(anchor="w", padx=20, pady=(40, 10))

        self.nav_buttons = {}

        navigation = [
            ("Overview", self.show_overview),
            ("All Contacts", self.show_all_contacts),
            ("Favourites", self.show_favourites),
            ("Performance", self.show_performance)
        ]

        for label, command in navigation:

            button = tk.Button(
                sidebar,
                text=label,
                command=command,
                bg=self.SIDEBAR,
                fg="#e2e8f0",
                activebackground="#254471",
                activeforeground=self.WHITE,
                relief="flat",
                anchor="w",
                padx=18,
                pady=12,
                font=("Segoe UI", 11),
                cursor="hand2"
            )

            button.pack(
                fill="x",
                padx=10,
                pady=3
            )

            self.nav_buttons[label] = button

        # Application version displayed at the bottom
        tk.Label(
            sidebar,
            text="ContactHub v1.0\nCOM5013 Project",
            bg=self.SIDEBAR,
            fg="#94a3b8",
            font=("Segoe UI", 9),
            justify="left"
        ).pack(
            side="bottom",
            anchor="w",
            padx=20,
            pady=25
        )

    def create_header(self):
        """Create the page title and primary action button."""

        header = tk.Frame(self.content, bg=self.BG)
        header.pack(fill="x", pady=(0, 20))

        title_container = tk.Frame(
            header,
            bg=self.BG
        )

        title_container.pack(side="left")

        self.page_title = tk.Label(
            title_container,
            text="Contact Directory",
            bg=self.BG,
            fg=self.TEXT,
            font=("Segoe UI", 25, "bold")
        )

        self.page_title.pack(anchor="w")

        tk.Label(
            title_container,
            text="Manage your personal and professional network.",
            bg=self.BG,
            fg=self.MUTED,
            font=("Segoe UI", 10)
        ).pack(anchor="w")

        ttk.Button(
            header,
            text="+ Add Contact",
            style="Primary.TButton",
            command=self.add_contact
        ).pack(side="right", pady=8)
        ttk.Button(
            header,
            text="Export CSV",
            command=self.export_contacts
        ).pack(side="right", padx=5)

        ttk.Button(
            header,
            text="Import CSV",
            command=self.import_contacts
        ).pack(side="right", padx=5)
    def create_statistics(self):
        """Create dashboard statistics cards."""

        container = tk.Frame(
            self.content,
            bg=self.BG
        )

        container.pack(fill="x", pady=(0, 20))

        self.stat_labels = {}

        cards = [
            ("Total Contacts", "#2563eb"),
            ("Favourites", "#d97706"),
            ("Categories", "#059669"),
            ("Hash Collisions", "#7c3aed")
        ]

        for index, (title, colour) in enumerate(cards):

            container.columnconfigure(index, weight=1)

            card = tk.Frame(
                container,
                bg=self.WHITE,
                padx=18,
                pady=15,
                highlightthickness=1,
                highlightbackground="#e2e8f0"
            )

            card.grid(
                row=0,
                column=index,
                sticky="nsew",
                padx=(0, 10 if index < 3 else 0)
            )

            tk.Label(
                card,
                text=title,
                bg=self.WHITE,
                fg=self.MUTED,
                font=("Segoe UI", 10)
            ).pack(anchor="w")

            value = tk.Label(
                card,
                text="0",
                bg=self.WHITE,
                fg=colour,
                font=("Segoe UI", 27, "bold")
            )

            value.pack(anchor="w")

            self.stat_labels[title] = value

    def create_search_controls(self):
        """Create searching, sorting and filtering controls."""

        panel = tk.Frame(
            self.content,
            bg=self.WHITE,
            padx=15,
            pady=12
        )

        panel.pack(fill="x", pady=(0, 15))

        search_row = tk.Frame(panel, bg=self.WHITE)
        search_row.pack(fill="x", pady=(0, 12))

        tk.Label(
            search_row,
            text="Search",
            bg=self.WHITE,
            fg=self.TEXT,
            font=("Segoe UI", 10, "bold")
        ).pack(side="left", padx=(0, 8))

        search_entry = ttk.Entry(
            search_row,
            textvariable=self.search_var
        )

        search_entry.pack(
            side="left",
            fill="x",
            expand=True,
            padx=(0, 8)
        )

        # Allow users to search by pressing Enter
        search_entry.bind(
            "<Return>",
            lambda event: self.search_contacts()
        )

        ttk.Combobox(
            search_row,
            textvariable=self.field_var,
            values=[
                "name",
                "phone",
                "email",
                "address",
                "category"
            ],
            state="readonly",
            width=10
        ).pack(side="left", padx=4)

        ttk.Combobox(
            search_row,
            textvariable=self.search_algorithm,
            values=["linear", "binary", "hash"],
            state="readonly",
            width=9
        ).pack(side="left", padx=4)

        ttk.Button(
            search_row,
            text="Search",
            style="Primary.TButton",
            command=self.search_contacts
        ).pack(side="left", padx=4)

        ttk.Button(
            search_row,
            text="Reset",
            command=self.reset_filters
        ).pack(side="left")

        # Sorting and category filtering controls
        sort_row = tk.Frame(panel, bg=self.WHITE)
        sort_row.pack(fill="x")

        tk.Label(
            sort_row,
            text="Sort by",
            bg=self.WHITE,
            fg=self.TEXT,
            font=("Segoe UI", 10, "bold")
        ).pack(side="left", padx=(0, 8))

        ttk.Combobox(
            sort_row,
            textvariable=self.sort_field,
            values=["name", "phone", "email", "category"],
            state="readonly",
            width=9
        ).pack(side="left", padx=4)

        ttk.Combobox(
            sort_row,
            textvariable=self.sort_algorithm,
            values=["merge", "bubble", "insertion"],
            state="readonly",
            width=10
        ).pack(side="left", padx=4)

        ttk.Combobox(
            sort_row,
            textvariable=self.sort_direction,
            values=["Ascending", "Descending"],
            state="readonly",
            width=11
        ).pack(side="left", padx=4)

        ttk.Button(
            sort_row,
            text="Apply Sort",
            command=self.sort_contacts
        ).pack(side="left", padx=4)

        self.category_filter = ttk.Combobox(
            sort_row,
            textvariable=self.category_var,
            state="readonly",
            width=15
        )

        self.category_filter.pack(
            side="right",
            padx=4
        )

        self.category_filter.bind(
            "<<ComboboxSelected>>",
            lambda event: self.refresh_table()
        )

    def create_contact_table(self):
        """Create the interactive contact directory table."""

        panel = tk.Frame(
            self.content,
            bg=self.WHITE,
            padx=12,
            pady=12
        )

        panel.pack(fill="both", expand=True)

        toolbar = tk.Frame(panel, bg=self.WHITE)
        toolbar.pack(fill="x", pady=(0, 10))

        tk.Label(
            toolbar,
            text="Contacts",
            bg=self.WHITE,
            fg=self.TEXT,
            font=("Segoe UI", 15, "bold")
        ).pack(side="left")

        ttk.Button(
            toolbar,
            text="Delete",
            style="Danger.TButton",
            command=self.delete_contact
        ).pack(side="right", padx=3)

        ttk.Button(
            toolbar,
            text="Edit",
            command=self.edit_contact
        ).pack(side="right", padx=3)

        ttk.Button(
            toolbar,
            text="Toggle Favourite",
            command=self.toggle_favourite
        ).pack(side="right", padx=3)

        ttk.Button(
            toolbar,
            text="View Details",
            command=self.view_contact
        ).pack(side="right", padx=3)

        table_frame = tk.Frame(
            panel,
            bg=self.WHITE
        )

        table_frame.pack(fill="both", expand=True)

        columns = (
            "name",
            "phone",
            "email",
            "address",
            "category",
            "favourite"
        )

        self.table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            selectmode="browse"
        )

        headings = {
            "name": ("Full Name", 150),
            "phone": ("Phone Number", 125),
            "email": ("Email Address", 170),
            "address": ("Postal Address", 150),
            "category": ("Category", 85),
            "favourite": ("Favourite", 75)
        }

        for column, (title, width) in headings.items():

            self.table.heading(column, text=title)

            self.table.column(
                column,
                width=width,
                minwidth=65,
                anchor="w"
            )

        self.table.tag_configure(
            "even",
            background="#ffffff"
        )

        self.table.tag_configure(
            "odd",
            background="#f8fafc"
        )

        vertical_scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.table.yview
        )

        horizontal_scrollbar = ttk.Scrollbar(
            table_frame,
            orient="horizontal",
            command=self.table.xview
        )

        self.table.configure(
            yscrollcommand=vertical_scrollbar.set,
            xscrollcommand=horizontal_scrollbar.set
        )

        vertical_scrollbar.pack(
            side="right",
            fill="y"
        )

        horizontal_scrollbar.pack(
            side="bottom",
            fill="x"
        )

        self.table.pack(
            side="left",
            fill="both",
            expand=True
        )

        # Double-click a contact to open its editing form
        self.table.bind(
            "<Double-1>",
            lambda event: self.edit_contact()
        )

    def create_footer(self):
        """Display application status and algorithm metrics."""

        footer = tk.Frame(
            self.content,
            bg=self.BG
        )

        footer.pack(fill="x", pady=(12, 0))

        tk.Label(
            footer,
            textvariable=self.status_var,
            bg=self.BG,
            fg=self.MUTED,
            font=("Segoe UI", 10)
        ).pack(side="left")

        tk.Label(
            footer,
            textvariable=self.metrics_var,
            bg=self.BG,
            fg=self.PRIMARY,
            font=("Segoe UI", 9)
        ).pack(side="right")

    def get_visible_contacts(self):
        """Return contacts matching the active view and category."""

        if self.current_view == "Favourites":
            contacts = self.manager.get_favourites()

        else:
            contacts = self.manager.get_all_contacts()

        category = self.category_var.get()

        if category != "All Categories":

            contacts = [
                contact
                for contact in contacts
                if contact.category == category
            ]

        return contacts

    def display_contacts(self, contacts):
        """Populate the table with the supplied contact records."""

        # Remove previously displayed records
        for item in self.table.get_children():
            self.table.delete(item)

        # Insert updated contact records
        for index, contact in enumerate(contacts):

            self.table.insert(
                "",
                "end",
                iid=contact.contact_id,
                values=(
                    contact.name,
                    contact.phone,
                    contact.email,
                    contact.address,
                    contact.category,
                    "Yes" if contact.favourite else "No"
                ),
                tags=("even" if index % 2 == 0 else "odd",)
            )

        self.status_var.set(
            f"Showing {len(contacts)} contact(s)"
        )

    def refresh_table(self):
        """Refresh the contact table using active filters."""

        contacts = self.get_visible_contacts()

        self.display_contacts(contacts)

    def refresh_dashboard(self):
        """Refresh statistics, categories and contact records."""

        statistics = self.manager.get_statistics()

        self.stat_labels["Total Contacts"].configure(
            text=statistics["total_contacts"]
        )

        self.stat_labels["Favourites"].configure(
            text=statistics["total_favourites"]
        )

        self.stat_labels["Categories"].configure(
            text=statistics["total_categories"]
        )

        self.stat_labels["Hash Collisions"].configure(
            text=statistics["hash_map"]["collisions"]
        )

        categories = [
            "All Categories"
        ] + sorted(statistics["categories"])

        self.category_filter.configure(
            values=categories
        )

        if self.category_var.get() not in categories:
            self.category_var.set("All Categories")

        self.highlight_navigation()
        self.refresh_table()

    def highlight_navigation(self):
        """Highlight the currently selected navigation item."""

        for name, button in self.nav_buttons.items():

            button.configure(
                bg="#254471"
                if name == self.current_view
                else self.SIDEBAR
            )

    def get_selected_contact(self):
        """Retrieve the contact selected in the table."""

        selection = self.table.selection()

        if not selection:

            messagebox.showwarning(
                "No Contact Selected",
                "Please select a contact first."
            )

            return None

        return self.manager.get_contact(selection[0])

    def add_contact(self):
        """Open the contact creation form."""

        ContactForm(
            self.root,
            self.manager,
            self.refresh_dashboard
        )

    def edit_contact(self):
        """Open the selected contact for editing."""

        contact = self.get_selected_contact()

        if contact:

            ContactForm(
                self.root,
                self.manager,
                self.refresh_dashboard,
                contact
            )

    def delete_contact(self):
        """Delete a contact after user confirmation."""

        contact = self.get_selected_contact()

        if not contact:
            return

        confirmed = messagebox.askyesno(
            "Delete Contact",
            f"Are you sure you want to delete {contact.name}?"
        )

        if confirmed:

            try:
                self.manager.delete_contact(
                    contact.contact_id
                )

                self.refresh_dashboard()

            except (ValueError, OSError) as error:

                messagebox.showerror(
                    "Deletion Failed",
                    str(error)
                )

    def toggle_favourite(self):
        """Change the selected contact's favourite status."""

        contact = self.get_selected_contact()

        if contact:

            try:
                self.manager.toggle_favourite(
                    contact.contact_id
                )

                self.refresh_dashboard()

            except (ValueError, OSError) as error:

                messagebox.showerror(
                    "Update Failed",
                    str(error)
                )

    def view_contact(self):
        """Display the complete information of a contact."""

        contact = self.get_selected_contact()

        if not contact:
            return

        details = (
            f"Name: {contact.name}\n\n"
            f"Phone: {contact.phone}\n\n"
            f"Email: {contact.email or 'Not provided'}\n\n"
            f"Address: {contact.address or 'Not provided'}\n\n"
            f"Category: {contact.category}\n\n"
            f"Favourite: {'Yes' if contact.favourite else 'No'}"
        )

        messagebox.showinfo(
            "Contact Details",
            details
        )

    def search_contacts(self):
        """Execute the selected contact searching algorithm."""

        query = self.search_var.get().strip()

        if not query:
            self.refresh_table()
            return

        try:
            result = self.manager.search_contacts(
                query=query,
                field=self.field_var.get(),
                algorithm=self.search_algorithm.get()
            )

            # Restrict search results to the current view
            visible_ids = {
                contact.contact_id
                for contact in self.get_visible_contacts()
            }

            contacts = [
                contact
                for contact in result["results"]
                if contact.contact_id in visible_ids
            ]

            self.display_contacts(contacts)
            self.display_metrics(result)

        except ValueError as error:

            messagebox.showwarning(
                "Invalid Search",
                str(error)
            )

    def sort_contacts(self):
        """Sort the currently displayed contact records."""

        # Retrieve records currently visible in the table
        contacts = [
            self.manager.get_contact(contact_id)
            for contact_id in self.table.get_children()
        ]

        contacts = [
            contact
            for contact in contacts
            if contact is not None
        ]

        algorithms = {
            "merge": SortingAlgorithms.merge_sort,
            "bubble": SortingAlgorithms.bubble_sort,
            "insertion": SortingAlgorithms.insertion_sort
        }

        algorithm = algorithms[
            self.sort_algorithm.get()
        ]

        result = algorithm(
            contacts,
            field=self.sort_field.get(),
            reverse=(
                self.sort_direction.get() == "Descending"
            )
        )

        self.display_contacts(result["results"])
        self.display_metrics(result)

    def display_metrics(self, result):
        """Display algorithm execution time and comparisons."""

        milliseconds = result["execution_time"] * 1000

        message = (
            f"{result['algorithm']} | "
            f"{result['comparisons']} comparisons | "
            f"{milliseconds:.4f} ms"
        )

        # Include binary search preparation cost when applicable
        if "preparation_time" in result:

            total = result["total_execution_time"] * 1000

            message += f" | Total: {total:.4f} ms"

        self.metrics_var.set(message)

    def reset_filters(self):
        """Reset searching, sorting and category selections."""

        self.search_var.set("")
        self.field_var.set("name")
        self.search_algorithm.set("linear")
        self.sort_field.set("name")
        self.sort_algorithm.set("merge")
        self.sort_direction.set("Ascending")
        self.category_var.set("All Categories")
        self.metrics_var.set("Ready")

        self.refresh_table()

    def show_overview(self):
        """Display the main application overview."""

        self.current_view = "Overview"

        self.page_title.configure(
            text="Dashboard Overview"
        )

        self.reset_filters()
        self.refresh_dashboard()

    def show_all_contacts(self):
        """Display all available contacts."""

        self.current_view = "All Contacts"

        self.page_title.configure(
            text="Contact Directory"
        )

        self.reset_filters()
        self.refresh_dashboard()

    def show_favourites(self):
        """Display only favourite contacts."""

        self.current_view = "Favourites"

        self.page_title.configure(
            text="Favourite Contacts"
        )

        self.reset_filters()
        self.refresh_dashboard()

    def show_performance(self):
        PerformanceWindow(self.root)