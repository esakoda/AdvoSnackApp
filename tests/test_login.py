"""
Tests for the login feature (feature 2).
Run them from the project folder with: python -m pytest -v
"""

from models import User


def type_answers(monkeypatch, answers):
    """Makes input() return these answers, one per call, in order."""
    typed = iter(answers)
    monkeypatch.setattr("builtins.input", lambda prompt="": next(typed))


# Testing login features

def test_login_with_correct_password_returns_the_user(app, users, monkeypatch):
    type_answers(monkeypatch, ["ellen", "123"])

    user = app.login()

    assert user is users["ellen"]


def test_login_sets_current_user(app, users, monkeypatch):
    type_answers(monkeypatch, ["olivia", "456"])

    app.login()

    assert app.current_user is users["olivia"]


def test_login_prints_welcome_back(app, users, monkeypatch, capsys):
    type_answers(monkeypatch, ["ellen", "123"])

    app.login()

    assert "Welcome back, ellen!" in capsys.readouterr().out


def test_login_username_ignores_capitals(app, users, monkeypatch):
    type_answers(monkeypatch, ["ELLEN", "123"])

    user = app.login()

    assert user is users["ellen"]


def test_login_ignores_spaces_around_username(app, users, monkeypatch):
    type_answers(monkeypatch, ["  ellen  ", "123"])

    user = app.login()

    assert user is users["ellen"]


# Testing if user enters wrong information

def test_login_wrong_password_asks_again(app, users, monkeypatch, capsys):
    type_answers(monkeypatch, ["ellen", "wrong", "ellen", "123"])

    user = app.login()

    assert "Wrong username or password" in capsys.readouterr().out
    assert user is users["ellen"]


def test_login_unknown_username_asks_again(app, users, monkeypatch, capsys):
    type_answers(monkeypatch, ["nobody", "123", "ellen", "123"])

    user = app.login()

    assert "Wrong username or password" in capsys.readouterr().out
    assert user is users["ellen"]


def test_login_password_is_case_sensitive(app, db_session, users, monkeypatch, capsys):
    # Give a user a password with letters so capitals matter
    users["ellen"].password = "abc"
    db_session.commit()
    type_answers(monkeypatch, ["ellen", "ABC", "ellen", "abc"])

    user = app.login()

    assert "Wrong username or password" in capsys.readouterr().out
    assert user is users["ellen"]


def test_login_cannot_use_another_users_password(app, users, monkeypatch, capsys):
    # olivia's password is "456", not ellen's
    type_answers(monkeypatch, ["ellen", "456", "ellen", "123"])

    app.login()

    assert "Wrong username or password" in capsys.readouterr().out


def test_login_same_message_for_wrong_username_and_wrong_password(app, users, monkeypatch, capsys):
    type_answers(monkeypatch, ["nobody", "123", ""])
    app.login()
    wrong_username = capsys.readouterr().out

    type_answers(monkeypatch, ["ellen", "wrong", ""])
    app.login()
    wrong_password = capsys.readouterr().out

    # Nobody can tell from the message whether a username exists
    assert wrong_username == wrong_password


def test_login_not_logged_in_after_wrong_password(app, users, monkeypatch):
    type_answers(monkeypatch, ["ellen", "wrong", ""])   # then give up

    app.login()

    assert app.current_user is None


# Tests for going back if login unsuccessful

def test_login_enter_goes_back_and_returns_none(app, users, monkeypatch):
    type_answers(monkeypatch, [""])

    user = app.login()

    assert user is None
    assert app.current_user is None


def test_login_with_no_users_in_database(app, monkeypatch, capsys):
    # No users fixture, so the database has no users at all
    type_answers(monkeypatch, ["ellen", "123", ""])

    user = app.login()

    assert "Wrong username or password" in capsys.readouterr().out
    assert user is None


# Database tests

def test_login_does_not_change_the_database(app, db_session, users, monkeypatch):
    type_answers(monkeypatch, ["ellen", "123"])

    app.login()

    assert db_session.query(User).count() == 2
    assert not db_session.new
    assert not db_session.dirty
    assert not db_session.deleted