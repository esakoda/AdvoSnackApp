"""
Tests for the Verify snack feature 
"""

from models import Advo, Allergen, Snack, User
# Import my constants to check against the assert messages
from app import (
    NOT_FOUND_MESSAGE,
    NOT_SAFE_MESSAGE,
    NO_ADVO_MESSAGE,
    SAFE_MESSAGE,
)

# --Test snack_is_safe--
# Create a function that takes in any number of arguments: any number of allergy lists
def make_advo(db_session, *students_allergies):
    advo = Advo(name="Test Advo")
    # Iterate through the list of lists of allergies, creating a student per each
    users = [
        User(username=f"student{i}", password="pw", advo=advo, allergies=list(allergies))
        for i, allergies in enumerate(students_allergies)
    ]
    db_session.add(advo)
    db_session.add_all(users)
    db_session.commit()
    # Returns a tuple
    return advo, users


def test_snack_is_safe_when_no_allergens_match_any_student(app, db_session):
    # Arrange: set up sample data and initialize an advo and students
    milk, peanuts = Allergen(name="Milk"), Allergen(name="Peanuts")
    snack = Snack(name="Pretzels", allergens=[peanuts])
    advo, _ = make_advo(db_session, [milk], [])

    # Act
    result = app.snack_is_safe(snack, advo)

    # Assert
    assert result is True


def test_snack_is_not_safe_when_an_allergen_matches_one_student(app, db_session):
    # Arrange: set up sample data and initialize an advo and students
    peanuts = Allergen(name="Peanuts")
    snack = Snack(name="Pretzels", allergens=[peanuts])
    advo, _ = make_advo(db_session, [], [peanuts])

    # Act
    result = app.snack_is_safe(snack, advo)

    # Assert
    assert result is False


def test_snack_with_no_allergens_is_safe_even_if_students_have_allergies(app, db_session):
    # Arrange: set up sample data and initialize an advo and students
    snack = Snack(name="Dried Mango")
    advo, _ = make_advo(db_session, [Allergen(name="Milk")])

    # Act
    result = app.snack_is_safe(snack, advo)

    # Assert
    assert result is True


# --test verify_snack--

def test_verify_snack_says_safe_when_no_allergens_match_the_advo(app, db_session):
    # Arrange: set up sample data and initialize an advo and students
    milk, peanuts = Allergen(name="Milk"), Allergen(name="Peanuts")
    db_session.add(Snack(name="Pretzels", allergens=[peanuts]))
    _, users = make_advo(db_session, [milk])

    # Act
    message = app.verify_snack(users[0], "Pretzels")

    # Assert
    assert message == SAFE_MESSAGE


def test_verify_snack_says_not_safe_when_another_student_in_the_advo_is_allergic(app, db_session):
    # Arrange: set up sample data and initialize an advo and students
    peanuts = Allergen(name="Peanuts")
    db_session.add(Snack(name="Pretzels", allergens=[peanuts]))
    _, users = make_advo(db_session, [], [peanuts])

    # Act
    message = app.verify_snack(users[0], "Pretzels")

    # Assert
    assert message == NOT_SAFE_MESSAGE


def test_verify_snack_says_not_safe_when_the_user_themselves_is_allergic(app, db_session):
    # Arrange: set up sample data and initialize an advo and students
    peanuts = Allergen(name="Peanuts")
    db_session.add(Snack(name="Pretzels", allergens=[peanuts]))
    _, users = make_advo(db_session, [peanuts])

    # Act
    message = app.verify_snack(users[0], "Pretzels")

    # Assert
    assert message == NOT_SAFE_MESSAGE


def test_verify_snack_ignores_capitalization_and_spaces_around_the_name(app, db_session):
    # Arrange: set up sample data and initialize an advo and students
    db_session.add(Snack(name="Apple Chips"))
    _, users = make_advo(db_session, [])

    # Act
    message = app.verify_snack(users[0], "   aPPle chips  ")

    # Assert
    assert message == SAFE_MESSAGE


def test_verify_snack_says_not_found_when_the_name_is_misspelled(app, db_session):
    # Arrange: set up sample data and initialize an advo and students
    db_session.add(Snack(name="Pretzels"))
    _, users = make_advo(db_session, [])

    # Act
    message = app.verify_snack(users[0], "Pretzles")

    # Assert
    assert message == NOT_FOUND_MESSAGE


def test_verify_snack_says_not_found_when_the_snack_does_not_exist(app, db_session):
    # Arrange: set up sample data and initialize an advo and students
    _, users = make_advo(db_session, [])

    # Act
    message = app.verify_snack(users[0], "Pretzels")

    # Assert
    assert message == NOT_FOUND_MESSAGE


def test_verify_snack_says_not_in_an_advo_when_the_user_has_no_advo(app, db_session):
    # Arrange: set up sample data and initialize an advo and students
    db_session.add(Snack(name="Pretzels"))
    loner = User(username="loner", password="pw")
    db_session.add(loner)
    db_session.commit()

    # Act
    message = app.verify_snack(loner, "Pretzels")

    # Assert
    assert message == NO_ADVO_MESSAGE


def test_verify_snack_does_not_change_the_database(app, db_session):
    # Arrange: set up sample data and initialize an advo and students
    peanuts = Allergen(name="Peanuts")
    db_session.add(Snack(name="Pretzels", allergens=[peanuts]))
    _, users = make_advo(db_session, [peanuts])

    # Act
    app.verify_snack(users[0], "Pretzels")

    # Assert
    assert db_session.query(Snack).count() == 1
    assert db_session.query(User).count() == 1
    assert not db_session.new
    assert not db_session.dirty
    assert not db_session.deleted
