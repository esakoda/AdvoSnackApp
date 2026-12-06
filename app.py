"""
SnackApp holds the main menu and the actions a user can pick from it.
"""

from database import init_db, session as default_session
from models import Snack


class SnackApp:
    def __init__(self, session=default_session):
        # If there is no sessions, use the real database
        self.session = session

    # Lists all available snacks without checking if it is safe or not
    def available_snacks(self):
        # Go into the database and get the snack column in the list, ordered alphabetically by name 
        snacks = self.session.query(Snack).order_by(Snack.name).all()
       
        # If the database is empty
        if not snacks:
            print("No snacks available.")
            return

        # Display available snacks
        print("Available snacks:")
        # Iterate through the snacks, enumerate allows us to keep a iterable counter as well
        for number, snack in enumerate(snacks, start=1):
            # Print current snack
            print(f"{number}. {snack.name}")

