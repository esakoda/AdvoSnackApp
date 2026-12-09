"""
Tests for the update allergies feature (feature 6).
Run them from the project folder with: python -m pytest -v

The fixtures (db_session, allergens, users, app) come from conftest.py.
In the users fixture, ellen is allergic to Milk and olivia has no allergies.

update_allergies() asks with input(), so each test uses monkeypatch
to "type" the answers in order. In the update menu:
    "1" = add an allergy, "2" = remove an allergy, "3" = go back
"""

from sqlalchemy.orm import Session

from models import Allergen, User


def type_answers(monkeypatch, answers):
    """Makes input() return these answers, one per call, in order."""
    typed = iter(answers)
    monkeypatch.setattr("builtins.input", lambda prompt="": next(typed))


def allergy_names(user):
    """The user's allergies as a sorted list of names, e.g. ["Milk", "Soy"]."""
    return sorted(a.name for a in user.allergies)


# Test for showing current allergies

def test_shows_current_allergies(app, users, monkeypatch, capsys):
    app.current_user = users["ellen"]
    type_answers(monkeypatch, ["3"])

    app.update_allergies()

    assert "Your allergies: Milk" in capsys.readouterr().out


def test_shows_message_when_user_has_no_allergies(app, users, monkeypatch, capsys):
    app.current_user = users["olivia"]
    type_answers(monkeypatch, ["3"])

    app.update_allergies()

    assert "You have no allergies saved." in capsys.readouterr().out


def test_go_back_does_not_change_anything(app, db_session, users, monkeypatch):
    app.current_user = users["ellen"]
    type_answers(monkeypatch, ["3"])

    app.update_allergies()

    assert allergy_names(users["ellen"]) == ["Milk"]
    assert not db_session.dirty


def test_invalid_menu_choice_asks_again(app, users, monkeypatch, capsys):
    app.current_user = users["ellen"]
    type_answers(monkeypatch, ["7", "3"])

    app.update_allergies()

    assert "Please type 1, 2, or 3." in capsys.readouterr().out


# Tests for adding new allergies

def test_add_one_allergy(app, users, monkeypatch, capsys):
    app.current_user = users["ellen"]
    type_answers(monkeypatch, ["1", "Peanuts", "3"])

    app.update_allergies()

    assert "Added Peanuts." in capsys.readouterr().out
    assert allergy_names(users["ellen"]) == ["Milk", "Peanuts"]


def test_added_allergy_is_saved_in_the_database(app, db_session, users, monkeypatch):
    app.current_user = users["ellen"]
    type_answers(monkeypatch, ["1", "Peanuts", "3"])

    app.update_allergies()

    # A brand new session has to read from the database, not from memory
    with Session(db_session.get_bind()) as new_session:
        ellen = new_session.query(User).filter_by(username="ellen").one()
        assert allergy_names(ellen) == ["Milk", "Peanuts"]


def test_add_several_allergies_one_at_a_time(app, users, monkeypatch):
    app.current_user = users["olivia"]
    type_answers(monkeypatch, ["1", "Soy", "1", "Corn", "1", "Eggs", "3"])

    app.update_allergies()

    assert allergy_names(users["olivia"]) == ["Corn", "Eggs", "Soy"]


def test_add_ignores_capitals_and_spaces(app, users, monkeypatch):
    app.current_user = users["ellen"]
    type_answers(monkeypatch, ["1", "  tree NUTS  ", "3"])

    app.update_allergies()

    assert allergy_names(users["ellen"]) == ["Milk", "Tree Nuts"]


def test_add_does_not_offer_allergies_the_user_already_has(app, users, monkeypatch, capsys):
    app.current_user = users["ellen"]
    type_answers(monkeypatch, ["1", "", "3"])

    app.update_allergies()

    can_add_line = [line for line in capsys.readouterr().out.splitlines()
                    if line.startswith("You can add:")][0]
    assert "Milk" not in can_add_line
    assert "Peanuts" in can_add_line


def test_add_allergy_already_saved_is_not_added_twice(app, users, monkeypatch, capsys):
    app.current_user = users["ellen"]
    type_answers(monkeypatch, ["1", "milk", "3"])

    app.update_allergies()

    assert "Milk is already one of your allergies." in capsys.readouterr().out
    assert allergy_names(users["ellen"]) == ["Milk"]


def test_add_allergy_not_in_the_list_is_rejected(app, db_session, users, monkeypatch, capsys):
    app.current_user = users["ellen"]
    type_answers(monkeypatch, ["1", "Banana", "3"])

    app.update_allergies()

    assert "Banana is not in the list." in capsys.readouterr().out
    assert allergy_names(users["ellen"]) == ["Milk"]
    assert db_session.query(Allergen).filter_by(name="Banana").count() == 0


def test_add_two_allergies_at_once_is_rejected(app, users, monkeypatch, capsys):
    # The feature adds one allergy at a time
    app.current_user = users["olivia"]
    type_answers(monkeypatch, ["1", "Milk, Soy", "3"])

    app.update_allergies()

    assert "not in the list" in capsys.readouterr().out
    assert users["olivia"].allergies == []


def test_add_enter_cancels(app, users, monkeypatch):
    app.current_user = users["ellen"]
    type_answers(monkeypatch, ["1", "", "3"])

    app.update_allergies()

    assert allergy_names(users["ellen"]) == ["Milk"]


def test_add_when_user_already_has_every_allergen(app, db_session, users, allergens, monkeypatch, capsys):
    users["olivia"].allergies = list(allergens.values())
    db_session.commit()
    app.current_user = users["olivia"]
    type_answers(monkeypatch, ["1", "3"])   # no allergy name: it shouldn't ask for one

    app.update_allergies()

    assert "You already have every allergen in the list." in capsys.readouterr().out


# Tests for removing current allergies

def test_remove_one_allergy(app, users, monkeypatch, capsys):
    app.current_user = users["ellen"]
    type_answers(monkeypatch, ["2", "Milk", "3"])

    app.update_allergies()

    assert "Removed Milk." in capsys.readouterr().out
    assert users["ellen"].allergies == []


def test_removed_allergy_is_saved_in_the_database(app, db_session, users, monkeypatch):
    app.current_user = users["ellen"]
    type_answers(monkeypatch, ["2", "Milk", "3"])

    app.update_allergies()

    with Session(db_session.get_bind()) as new_session:
        ellen = new_session.query(User).filter_by(username="ellen").one()
        assert ellen.allergies == []


def test_remove_does_not_delete_the_allergen_itself(app, db_session, users, monkeypatch):
    # Milk should come off ellen's list but stay in the allergen list for everyone
    app.current_user = users["ellen"]
    type_answers(monkeypatch, ["2", "Milk", "3"])

    app.update_allergies()

    assert db_session.query(Allergen).filter_by(name="Milk").count() == 1


def test_remove_ignores_capitals_and_spaces(app, users, monkeypatch):
    app.current_user = users["ellen"]
    type_answers(monkeypatch, ["2", "  MILK ", "3"])

    app.update_allergies()

    assert users["ellen"].allergies == []


def test_remove_allergy_the_user_does_not_have(app, users, monkeypatch, capsys):
    app.current_user = users["ellen"]
    type_answers(monkeypatch, ["2", "Peanuts", "3"])

    app.update_allergies()

    assert "Peanuts is not one of your allergies." in capsys.readouterr().out
    assert allergy_names(users["ellen"]) == ["Milk"]


def test_remove_enter_cancels(app, users, monkeypatch):
    app.current_user = users["ellen"]
    type_answers(monkeypatch, ["2", "", "3"])

    app.update_allergies()

    assert allergy_names(users["ellen"]) == ["Milk"]


def test_remove_when_user_has_no_allergies(app, users, monkeypatch, capsys):
    app.current_user = users["olivia"]
    type_answers(monkeypatch, ["2", "3"])   # no allergy name: it shouldn't ask for one

    app.update_allergies()

    assert "You have no allergies to remove." in capsys.readouterr().out


# Tests for both adding and removing

def test_add_then_remove(app, users, monkeypatch):
    app.current_user = users["ellen"]
    type_answers(monkeypatch, ["1", "Soy", "2", "Milk", "3"])

    app.update_allergies()

    assert allergy_names(users["ellen"]) == ["Soy"]


def test_only_changes_the_current_user(app, users, monkeypatch):
    users["olivia"].allergies.append(users["ellen"].allergies[0])   # olivia also has Milk
    app.current_user = users["ellen"]
    type_answers(monkeypatch, ["1", "Peanuts", "2", "Milk", "3"])

    app.update_allergies()

    assert allergy_names(users["olivia"]) == ["Milk"]