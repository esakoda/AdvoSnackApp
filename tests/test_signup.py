"""
Tests for the sign up feature (feature 1).
Run them from the project folder with: python -m pytest -v

The fixtures (db_session, allergens, users, app) come from conftest.py.
sign_up() asks questions with input(), so each test uses monkeypatch
to "type" the answers in order.
"""

from sqlalchemy.orm import Session

from models import Advo, Allergen, User


def type_answers(monkeypatch, answers):
    """Makes input() return these answers, one per call, in order."""
    typed = iter(answers)
    monkeypatch.setattr("builtins.input", lambda prompt="": next(typed))


# ---------- Saving the user ----------

def test_sign_up_saves_user(app, db_session, allergens, monkeypatch):
    type_answers(monkeypatch, ["sam", "abc", "abc", "Wolf", "y", "Milk, Peanuts"])
    app.sign_up()

    found = db_session.query(User).filter_by(username="sam")
    assert found.count() == 1


def test_sign_up_saves_password_advo_and_allergies(app, db_session, allergens, monkeypatch):
    type_answers(monkeypatch, ["sam", "abc", "abc", "Wolf", "y", "Milk, Peanuts"])
    app.sign_up()

    sam = db_session.query(User).filter_by(username="sam").one()
    assert sam.password == "abc"
    assert sam.advo.name == "Wolf"
    assert sorted(a.name for a in sam.allergies) == ["Milk", "Peanuts"]


def test_sign_up_with_no_allergies(app, allergens, monkeypatch):
    type_answers(monkeypatch, ["sam", "abc", "abc", "Wolf", "y", ""])
    sam = app.sign_up()
    assert sam.allergies == []


def test_sign_up_logs_in_the_new_user(app, allergens, monkeypatch):
    type_answers(monkeypatch, ["sam", "abc", "abc", "Wolf", "y", ""])
    sam = app.sign_up()
    assert app.current_user is sam


def test_signed_up_user_is_still_there_in_a_new_session(app, db_session, allergens, monkeypatch):
    type_answers(monkeypatch, ["sam", "abc", "abc", "Wolf", "y", "Milk"])
    app.sign_up()

    # A brand new session has to read from the database, not from memory
    with Session(db_session.get_bind()) as new_session:
        sam = new_session.query(User).filter_by(username="sam").one()
        assert sam.advo.name == "Wolf"
        assert [a.name for a in sam.allergies] == ["Milk"]


# ---------- Username ----------

def test_sign_up_rejects_taken_username(app, db_session, users, monkeypatch, capsys):
    type_answers(monkeypatch, ["ellen", "sam", "abc", "abc", "Wolf", ""])
    sam = app.sign_up()

    assert "already taken" in capsys.readouterr().out
    assert sam.username == "sam"
    assert db_session.query(User).count() == 3   # ellen, olivia, sam


def test_sign_up_rejects_taken_username_with_different_capitals(app, users, monkeypatch, capsys):
    type_answers(monkeypatch, ["ELLEN", "sam", "abc", "abc", "Wolf", ""])
    sam = app.sign_up()

    assert "already taken" in capsys.readouterr().out
    assert sam.username == "sam"


def test_sign_up_rejects_empty_username(app, allergens, monkeypatch, capsys):
    type_answers(monkeypatch, ["   ", "sam", "abc", "abc", "Wolf", "y", ""])
    sam = app.sign_up()

    assert "Username can't be empty" in capsys.readouterr().out
    assert sam.username == "sam"


# ---------- Password ----------

def test_sign_up_asks_again_when_passwords_dont_match(app, allergens, monkeypatch, capsys):
    type_answers(monkeypatch, ["sam", "abc", "xyz", "pw", "pw", "Wolf", "y", ""])
    sam = app.sign_up()

    assert "Passwords didn't match" in capsys.readouterr().out
    assert sam.password == "pw"


def test_sign_up_rejects_empty_password(app, allergens, monkeypatch, capsys):
    type_answers(monkeypatch, ["sam", "", "pw", "pw", "Wolf", "y", ""])
    sam = app.sign_up()

    assert "Password can't be empty" in capsys.readouterr().out
    assert sam.password == "pw"


# ---------- Advo ----------

def test_sign_up_joins_existing_advo(app, db_session, users, monkeypatch):
    type_answers(monkeypatch, ["sam", "abc", "abc", "wolf", ""])   # lowercase on purpose
    sam = app.sign_up()

    assert sam.advo is users["ellen"].advo
    assert db_session.query(Advo).count() == 1   # no duplicate advo


def test_sign_up_creates_new_advo(app, db_session, allergens, monkeypatch):
    type_answers(monkeypatch, ["sam", "abc", "abc", "Bear", "y", ""])
    sam = app.sign_up()

    assert sam.advo.name == "Bear"
    assert db_session.query(Advo).filter_by(name="Bear").count() == 1


def test_sign_up_does_not_create_advo_when_user_says_no(app, db_session, users, monkeypatch):
    type_answers(monkeypatch, ["sam", "abc", "abc", "Wofl", "n", "Wolf", ""])
    sam = app.sign_up()

    assert sam.advo.name == "Wolf"
    assert db_session.query(Advo).filter_by(name="Wofl").count() == 0


# ---------- Allergies ----------

def test_sign_up_allergies_ignore_capitals_and_repeats(app, allergens, monkeypatch):
    type_answers(monkeypatch, ["sam", "abc", "abc", "Wolf", "y", "tree nuts, MILK, Milk"])
    sam = app.sign_up()
    assert sorted(a.name for a in sam.allergies) == ["Milk", "Tree Nuts"]


def test_sign_up_rejects_allergy_not_in_database(app, db_session, allergens, monkeypatch, capsys):
    type_answers(monkeypatch, ["sam", "abc", "abc", "Wolf", "y", "Milk, Banana", "Milk"])
    sam = app.sign_up()

    assert "Not in the list: Banana" in capsys.readouterr().out
    assert [a.name for a in sam.allergies] == ["Milk"]
    assert db_session.query(Allergen).filter_by(name="Banana").count() == 0