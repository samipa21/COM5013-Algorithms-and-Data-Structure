import tkinter as tk
from tkinter import messagebox

from gui.dashboard import ContactDashboard


def main():
    """Launch the ContactHub desktop application."""

    # Create the main Tkinter application window
    root = tk.Tk()

    try:
        # Initialise the dashboard and backend services
        application = ContactDashboard(root)

    except (ValueError, OSError) as error:

        # Display startup errors without overwriting stored data
        root.withdraw()

        messagebox.showerror(
            "ContactHub Startup Error",
            str(error)
        )

        root.destroy()
        return

    # Start the Tkinter event loop
    root.mainloop()


if __name__ == "__main__":
    main()