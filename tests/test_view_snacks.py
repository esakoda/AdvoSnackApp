"""
Tests for the View all snacks feature (SnackApp.available_snacks).
Snacks are built with the models directly, not with app functions.
"""

from app import SnackApp
from models import Snack


def test_lists_every_snack_numbered_starting_at_one(db_session, capsys):
    # Arrange: input the data and commit to database
    db_session.add_all([
        Snack(name="Apple Chips"),
        Snack(name="Dried Mango"),
        Snack(name="Pretzels"),
    ])
    db_session.commit()

    # Act: run the test with our test data
    SnackApp(db_session).available_snacks()
    # Use capsys, which is a built-in pytest fixture, it collects everything that gets printed
    out = capsys.readouterr().out

    # Assert: expect it to print out all of our snacks regardless of allergens
    assert "Available snacks:" in out
    assert "1. Apple Chips" in out
    assert "2. Dried Mango" in out
    assert "3. Pretzels" in out


def test_lists_snacks_in_alphabetical_order_when_added_out_of_order(db_session, capsys):
    # Arrange: our test data and commit to database
    db_session.add(Snack(name="Pretzels"))
    db_session.add(Snack(name="Apple Chips"))
    db_session.commit()

    # Act: run the test on the available_snacks function and read everything that is printed
    SnackApp(db_session).available_snacks()
    out = capsys.readouterr().out

    # Assert: that the list was sorted in alphabetical order
    assert out.index("1. Apple Chips") < out.index("2. Pretzels")


def test_each_snack_name_appears_exactly_once_in_the_output(db_session, capsys):
    # Arrange: input our test data and commit to database
    db_session.add_all([
        Snack(name="Apple Chips"),
        Snack(name="Pretzels"),
    ])
    db_session.commit()

    # Act: call function that we are testing and get all the printed data
    SnackApp(db_session).available_snacks()
    out = capsys.readouterr().out

    # Assert: make sure that all snacks are unique and only once
    assert out.count("Apple Chips") == 1
    assert out.count("Pretzels") == 1


def test_does_not_show_allergens_or_category_in_the_output(db_session, capsys):
    # Arrange: input our test data and commit to database
    db_session.add(Snack(name="Pretzels", category="Salty"))
    db_session.commit()

    # Act: test on the function and read everything that is printed
    SnackApp(db_session).available_snacks()
    out = capsys.readouterr().out

    # Assert: Make sure it only displays the name
    assert "Salty" not in out
    assert "allergens" not in out.lower()


def test_empty_database_prints_no_snacks_available_and_no_heading(db_session, capsys):
    # No data to add because we are testing a empty database

    # Act
    SnackApp(db_session).available_snacks()
    out = capsys.readouterr().out

    # Assert: should expect a message for no snacks
    assert "No snacks available." in out
    assert "Available snacks:" not in out


def test_does_not_change_the_database_when_listing_snacks(db_session):
    # Arrange: input our test data
    db_session.add_all([
        Snack(name="Apple Chips"),
        Snack(name="Pretzels"),
    ])
    db_session.commit()

    # Act: run on our testing function
    SnackApp(db_session).available_snacks()

    # Assert: only two snacks in the database
    assert db_session.query(Snack).count() == 2
    # Assert: that the session has no unsaved changes of any kind
    assert not db_session.new
    assert not db_session.dirty
    assert not db_session.deleted
