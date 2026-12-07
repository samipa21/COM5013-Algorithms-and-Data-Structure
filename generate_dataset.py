import csv
import random

from pathlib import Path


def generate_dataset(size=1000):
    """Generate reproducible synthetic contact records."""

    random_generator = random.Random(42)

    categories = [
        "Family",
        "Friends",
        "Work",
        "Business",
        "Other"
    ]

    first_names = [
        "James", "David", "Sarah", "Emily",
        "Michael", "Olivia", "Daniel", "Sophia",
        "William", "Emma"
    ]

    last_names = [
        "Smith", "Brown", "Wilson", "Taylor",
        "Johnson", "Anderson", "Thomas", "Davis"
    ]

    # Create the datasets directory
    directory = Path("datasets")
    directory.mkdir(exist_ok=True)

    file_path = directory / f"contacts_{size}.csv"

    with file_path.open(
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.writer(file)

        writer.writerow([
            "name",
            "phone",
            "email",
            "address",
            "category",
            "favourite"
        ])

        for index in range(size):

            first_name = random_generator.choice(
                first_names
            )

            last_name = random_generator.choice(
                last_names
            )

            writer.writerow([
                f"{first_name} {last_name}",
                f"078{index:08d}",
                f"contact{index}@example.com",
                f"Synthetic Address {index}",
                random_generator.choice(categories),
                random_generator.choice(
                    [False, False, False, True]
                )
            ])

    print(f"Generated {size:,} synthetic contacts.")
    print(f"Dataset saved to: {file_path}")


if __name__ == "__main__":

    generate_dataset(100)
    generate_dataset(1000)
    generate_dataset(10000)