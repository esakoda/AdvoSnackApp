"""
Tests for checking a snack against the student's own allergies.
In the users fixture, ellen is allergic to Milk and olivia has no allergies.
"""

from models import Snack
# Import the constant messages 
from app import MATCH_MESSAGE, NOT_FOUND_MESSAGE, NO_MATCH_MESSAGE


# Helper function that reates a snack with the given allergens and saves it to the test database
def add_snack(db_session, name, allergens):
    snack = Snack(name=name, allergens=allergens)
    db_session.add(snack)
    db_session.commit()
    return snack


# Every allergen that is in the snack and in the student's allergies should be listed
def test_shows_every_allergen_the_student_is_allergic_to(app, db_session, allergens, users):
    ellen = users["ellen"]
    # Ellen starts with Milk, so adding Soy gives her two allergies
    ellen.allergies.append(allergens["Soy"])
    db_session.commit()
    add_snack(db_session, "Cookie", [allergens["Soy"], allergens["Milk"]])

    result = app.check_my_allergens(ellen, "Cookie")

    # Names are sorted alphabetically (Milk comes before Soy)
    assert result == MATCH_MESSAGE + "Milk, Soy"


# Allergens in the snack that the student is NOT allergic to must stay hidden
def test_does_not_show_allergens_the_student_is_not_allergic_to(app, db_session, allergens, users):
    # Ellen is only allergic to Milk, so Wheat and Eggs should not appear
    add_snack(db_session, "Cookie", [allergens["Milk"], allergens["Wheat"], allergens["Eggs"]])

    result = app.check_my_allergens(users["ellen"], "Cookie")

    assert "Milk" in result
    assert "Wheat" not in result
    assert "Eggs" not in result


# If the snack has allergens but none match the student's, show the "none" message
def test_no_matches_shows_none_message(app, db_session, allergens, users):
    add_snack(db_session, "Pretzels", [allergens["Wheat"]])

    assert app.check_my_allergens(users["ellen"], "Pretzels") == NO_MATCH_MESSAGE


# A snack with no allergens at all can't match anything, so show the "none" message
def test_snack_with_no_allergens_shows_none_message(app, db_session, users):
    add_snack(db_session, "Dried Mango", [])

    assert app.check_my_allergens(users["ellen"], "Dried Mango") == NO_MATCH_MESSAGE


# A student with no allergies can't match anything either
def test_student_with_no_allergies_shows_none_message(app, db_session, allergens, users):
    # Olivia has no allergies in the users fixture
    add_snack(db_session, "Cookie", [allergens["Milk"]])

    assert app.check_my_allergens(users["olivia"], "Cookie") == NO_MATCH_MESSAGE


# A snack that isn't in the database should give the "not found" message
def test_unknown_snack_shows_not_found(app, users):
    assert app.check_my_allergens(users["ellen"], "Nope") == NOT_FOUND_MESSAGE


# The snack name should work no matter the capitalization or extra spaces
def test_name_ignores_case_and_spaces(app, db_session, allergens, users):
    add_snack(db_session, "Cookie", [allergens["Milk"]])

    assert app.check_my_allergens(users["ellen"], "  cOOkie ") == MATCH_MESSAGE + "Milk"


# Checking a snack is read-only: it must not change the student's allergies or the database
def test_does_not_change_anything(app, db_session, allergens, users):
    add_snack(db_session, "Cookie", [allergens["Milk"]])

    app.check_my_allergens(users["ellen"], "Cookie")

    # Ellen's allergies are still just Milk
    assert [a.name for a in users["ellen"].allergies] == ["Milk"]
    # dirty means there are unsaved changes, so this should be empty
    assert not db_session.dirty


# Choosing option 3 in the main menu should ask for a snack and print the result
def test_menu_option_3_prints_result(app, db_session, allergens, users, monkeypatch, capsys):
    add_snack(db_session, "Cookie", [allergens["Milk"]])
    app.current_user = users["ellen"]
    # Fake the typed inputs: option 3, the snack name, then option 5 to log out
    answers = iter(["3", "Cookie", "5"])
    monkeypatch.setattr("builtins.input", lambda prompt="": next(answers))

    app.main_menu()

    # capsys captures whatever the menu printed so we can check it
    assert MATCH_MESSAGE + "Milk" in capsys.readouterr().out