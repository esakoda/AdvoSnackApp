"""
SnackApp holds the main menu and the actions a user can pick from it.
"""
from sqlalchemy import func

from database import init_db, session as default_session
from models import Advo, Allergen, User, Snack

# Constants for the messages shown by verify_snack
SAFE_MESSAGE = "This snack is safe for your advo."
NOT_SAFE_MESSAGE = "This snack is not safe for your advo."
NOT_FOUND_MESSAGE = "Snack not found."
NO_ADVO_MESSAGE = "You are not in an advo."

# Constants for the messages shown by check_my_allergens
NO_MATCH_MESSAGE = "This snack has none of your allergens."
MATCH_MESSAGE = "This snack contains your allergens: "

class SnackApp:
    def __init__(self, session=default_session):
        # If there is no sessions, use the real database
        self.session = session
        # Start app with no user logged in
        self.current_user = None

    def sign_up(self):
        username = self.ask_new_username()
        password = self.ask_new_password()
        advo = self.ask_advo()
        allergies = self.ask_allergies()

        user = User(username=username, password=password, advo=advo, allergies=allergies)
        self.session.add(user)
        # Save user and new advo (if created)
        self.session.commit()

        self.current_user = user
        print(f"\nWelcome, {user.username}! You're in the {advo.name} advo.")
        if allergies:
            print("Allergies saved: " + ", ".join(a.name for a in allergies))
        else:
            print("No allergies saved.")
        return user    

    def ask_new_username(self):
        while True:
            username = input("Choose a username: ").strip()
            if not username:
                print("Username can't be empty")
                continue

            # Case does not matter
            taken = self.session.query(User).filter(func.lower(User.username) == username.lower()).first()
            if taken:
                print(f"Sorry, {username} is already taken. Pick another one.")
                continue

            return username

    def ask_new_password(self):
        while True:
            password = input("Choose a password: ")
            if not password:
                print("Password can't be empty.")
                continue

            confirm = input("Type your password again: ")
            if password != confirm:
                print("Passwords didn't match. Try again.")
                continue

            return password

    def ask_advo(self):
        advos = self.session.query(Advo).order_by(Advo.name).all()
        if advos:
            print("Existing advos: " + ", ".join(a.name for a in advos))

        while True:
            name = input("Which advo are you in? ").strip()
            if not name:
                print("Advo can't be empty.")
                continue

            # Searches for advo in database, makes advo names lowercase so case does not matter when comparing
            advo = self.session.query(Advo).filter(func.lower(Advo.name) == name.lower()).first()
            if advo:
                return advo

            answer = input(f"There's no advo called {name} yet. Create it? (y/n) ")
            if answer.strip().lower() == "y":
                advo = Advo(name=name)
                self.session.add(advo)
                return advo

    def ask_allergies(self):
        allergens = self.session.query(Allergen).order_by(Allergen.name).all()

        print("\nAllergens:")
        for number, allergen in enumerate(allergens, start=1):
            print(f"{number}. {allergen.name}")

        while True:
            answer = input("Type your allergies by name, separated by commas (or press enter for none): ").strip()

            if not answer:
                return []

            # Sorts allergies into chosen (allergens that exist in the database) or unknown (anything that doesn't match an allergen)
            chosen = []
            unknown = []
            for item in answer.split(","):
                item = item.strip()
                if not item:
                    continue

                match = None
                for allergen in allergens:
                    if allergen.name.lower() == item.lower():
                        match = allergen
                        break

                if match is None:
                    unknown.append(item)
                elif match not in chosen:
                    chosen.append(match)

            # If the user enters any allergies that are not in the database, re prompt
            if unknown:
                print("Not in the list: " + ", ".join(unknown) + ". Try again.")
                continue
            
            return chosen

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

    # Looks up a snack by name in the database and returns the snack row
    def find_snack(self, name):
        # Any captilization and spaces around the user input (name) does not matter
        return self.session.query(Snack).filter(func.lower(Snack.name) == name.strip().lower()).first()

    # Check if any of the snack's allergens match an allergy of any student in the advo; if so, return true
    def snack_is_safe(self, snack, advo):
        # Store the list of Allergen objects in the snack 
        snack_allergens = set(snack.allergens)

        # Go through each student in the advo
        for student in advo.users:
            # &: is an operation that looks for intersection
            # By comparing two sets, it gives items that are in both sets
            # Therefore, if it is not empty, meaning the condition is true, then there is at least one shared allergen
            # If it is an empty set, that means none of the allergens in the snack matches any student's allergies in the advo
            if snack_allergens & set(student.allergies):
                return False
        return True

    # Checks a snack against everyone in the user's advo; returns the message to show. Read-only.
    def verify_snack(self, user, snack_name):
        # Edge Case
        if user.advo is None:
            return NO_ADVO_MESSAGE

        # Takes user input, finds matching snack in the database, and returns the row of data into an object
        snack = self.find_snack(snack_name)

        # If the object did not exist
        if snack is None:
            return NOT_FOUND_MESSAGE

        # Check if the snack is safe for all students in the advo
        if self.snack_is_safe(snack, user.advo):
            return SAFE_MESSAGE
        return NOT_SAFE_MESSAGE

    # Returns the snack's allergens that this user is allergic to, sorted by name
    def matching_allergens(self, user, snack):
        # Set intersection to keep only allergens that are in both the snack and the user's allergies
        shared = set(snack.allergens) & set(user.allergies)
        return sorted(shared, key=lambda a: a.name)

    # Compares one snack against only the user's own allergies; returns the message to show. Read-only.
    def check_my_allergens(self, user, snack_name):
        # Select a snack
        snack = self.find_snack(snack_name)

        # If snack does not exist
        if snack is None:
            return NOT_FOUND_MESSAGE

        # Match the same allergens that the user is allergic to and is in the snack
        matches = self.matching_allergens(user, snack)
        # Returns either safe snack or the allergens that are present that are not safe
        if not matches:
            return NO_MATCH_MESSAGE
        return MATCH_MESSAGE + ", ".join(a.name for a in matches)

    def login(self):
        while True:
            username = input("Username (or press enter to go back): ").strip()
            if not username:
                return None
            password = input("Password: ")
            # Query for user with username
            user = self.session.query(User).filter(func.lower(User.username) == username.lower()).first()

            # Check that user exists and that password is valid
            if user is None or user.password != password:
                print("Wrong username or password. Try again.")
                continue
            self.current_user = user
            print(f"\nWelcome back, {user.username}!")
            return user

    # Allow user to add or delete their allergies
    def update_allergies(self):
            user = self.current_user
            while True:
                if user.allergies:
                    print("\nYour allergies: " + ", ".join(sorted(a.name for a in user.allergies)))
                else:
                    print("\nYou have no allergies saved.")

                print("1. Add an allergy")
                print("2. Remove an allergy")
                print("3. Go back")
                choice = input("Choose an option: ").strip()

                if choice == "1":
                    self.add_allergy()
                elif choice == "2":
                    self.remove_allergy()
                elif choice == "3":
                    return
                else:
                    print("Please type 1, 2, or 3.")    

    # Allow user to add new allergies
    def add_allergy(self):
        user = self.current_user
        allergens = self.session.query(Allergen).order_by(Allergen.name).all()

        # Only offer allergens that the user doesn't have
        can_add = [a for a in allergens if a not in user.allergies]
        if not can_add:
            print("You already have every allergen in the list.")
            return
        print("You can add: " + ", ".join(a.name for a in can_add))

        name = input("Type one allergy to add (or press Enter to cancel): ").strip()
        if not name:
            return

        # Find the allergen with that name (capitals don't matter)
        match = None
        for allergen in allergens: 
            if allergen.name.lower() == name.lower():
                match = allergen
                break

        if match is None:
            print(f"{name} is not in the list.")
        elif match in user.allergies:
            print(f"{match.name} is already one of your allergies.")
        else:
            user.allergies.append(match)
            self.session.commit()
            print(f"Added {match.name}.")

    # Allow user to remove allergies they no longer have
    def remove_allergy(self):
        user = self.current_user
        if not user.allergies:
            print("You have no allergies to remove.")
            return

        name = input("Type one allergy to remove (or press Enter to cancel): ").strip()
        if not name:
            return

        # Look only in this user's alleries (capitals dont matter)
        match = None
        for allergen in user.allergies:
            if allergen.name.lower() == name.lower():
                match = allergen
                break

        if match is None:
            print(f"{name} is not one of your allergies.")
        else:
            user.allergies.remove(match)
            self.session.commit()
            print(f"Removed {match.name}.")

    def main_menu(self):
        while True:
            print(f"\n--- Main menu ({self.current_user.username}) ---")
            print("1. View available snacks")
            print("2. Verify a snack is safe")
            print("3. Check a snack against my allergies")
            print("4. Update allergies")
            print("5. Log out")
            choice = input("Choose an option: ").strip()

            if choice == "1":
                self.available_snacks()
            elif choice == "2":
                snack_name = input("Which snack do you want to check? ")
                print(self.verify_snack(self.current_user, snack_name))
            elif choice == "3":
                snack_name = input("Which snack do you want to check? ")
                print(self.check_my_allergens(self.current_user, snack_name))
            elif choice == "4":
                self.update_allergies()
            elif choice == "5":
                print(f"Bye, {self.current_user.username}!")
                self.current_user = None
                return
            else:
                print("Please type 1, 2, 3, 4, or 5.")

    def run(self):
        # Shows the start menu until the user signs up or quits
        print("Welcome to the Advo Snack App!")
        while self.current_user is None:
            print("\n1. Sign up")
            print("2. Log in")
            print("3. Quit")
            choice = input("Choose an option: ").strip()

            if choice == "1":
                self.sign_up()
                self.main_menu()
            elif choice == "2":
                # If login succesful enter main menu
                if self.login():
                    self.main_menu()
            elif choice == "3":
                print("Bye!")
                return
            else:
                print("Please type 1, 2, or 3.")

if __name__ == "__main__":
    from database import session
    SnackApp(session).run()