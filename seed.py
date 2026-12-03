"""
Code to fill the database with sample data.
Run once on an empty database: python fill_data.py
"""

from database import init_db, session

# Initialize our database
init_db()

from models import Base, engine, Session, Allergen, Snack

ALLERGENS = ["Milk", "Eggs", "Peanuts", "Tree Nuts", "Wheat",
             "Soy", "Sesame", "Coconut", "Corn", "Shellfish"]

SNACKS = [
    ("Dark Chocolate Peanut Butter Cups", "Sweet", ["Milk", "Peanuts", "Soy"]),
    ("Peanut Butter Filled Pretzels", "Salty", ["Wheat", "Peanuts"]),
    ("Joe-Joe's Chocolate Sandwich Cookies", "Sweet", ["Wheat", "Soy"]),
    ("Dark Chocolate Covered Almonds", "Sweet", ["Milk", "Tree Nuts", "Soy"]),
    ("Chili & Lime Rolled Corn Tortilla Chips", "Salty", ["Corn"]),
    ("Elote Corn Chip Dippers", "Salty", ["Corn", "Milk"]),
    ("Partially Popped Popcorn", "Salty", ["Corn"]),
    ("Roasted Seaweed Snack", "Salty", ["Sesame"]),
    ("Plantain Chips", "Salty", []),
    ("Unsweetened Dried Mango", "Fruit", []),
    ("Speculoos Cookies", "Sweet", ["Wheat", "Soy"]),
    ("Chocolate Chip Dunkers", "Sweet", ["Wheat", "Milk", "Eggs", "Soy"]),
    ("Toasted Coconut Chips", "Sweet", ["Coconut"]),
    ("Thai Lime & Chili Cashews", "Salty", ["Tree Nuts"]),
    ("White Cheddar Corn Puffs", "Salty", ["Corn", "Milk"]),
    ("Pita Bite Crackers", "Salty", ["Wheat"]),
    ("Almond Windmill Cookies", "Sweet", ["Wheat", "Tree Nuts", "Soy"]),
    ("Scandinavian Swimmers", "Sweet", ["Corn"]),
    ("Rice Cracker Medley", "Salty", ["Wheat", "Soy", "Sesame"]),
    ("Crispy Crunchy Chocolate Chip Cookies", "Sweet", ["Wheat", "Milk", "Eggs", "Soy"]),
]


def seed():
    Base.metadata.drop_all(engine)    # start fresh each time you run this
    Base.metadata.create_all(engine)

    with Session() as session:
        allergens = {name: Allergen(name=name) for name in ALLERGENS}
        session.add_all(allergens.values())

        for name, category, contains in SNACKS:
            snack = Snack(name=name, category=category,
                          allergens=[allergens[a] for a in contains])
            session.add(snack)

        session.commit()
    print("Database seeded: 10 allergens, 20 snacks, 0 users, 0 advos.")


if __name__ == "__main__":
    seed()