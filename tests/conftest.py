"""
Shared fixtures for all test files in this folder.
pytest finds this file automatically, so test files
never need to import from it.
"""

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app import SnackApp
from database import Base
from models import Advo, Allergen, User


# Gives each test its own empty, in-memory database so it doesn't touch the real database
@pytest.fixture
def db_session():
    # Create a connection to an empty database that lives in RAM
    engine = create_engine("sqlite:///:memory:")
    # Builds the tables
    Base.metadata.create_all(engine)
    # Opens a session
    session = Session(engine)

    # Pass session to the test; test begins to run
    yield session

    # Closes session and deletes database
    session.close()
    engine.dispose()


# Fake data: the allergens a user can choose from
@pytest.fixture
def allergens(db_session):
    names = ["Milk", "Eggs", "Peanuts", "Tree Nuts", "Wheat",
             "Soy", "Sesame", "Coconut", "Corn", "Shellfish"]
    rows = {name: Allergen(name=name) for name in names}
    db_session.add_all(rows.values())
    db_session.commit()
    return rows


# Fake data: one advo with two users already signed up.
# Built with the models, not register(), so a bug in our code can't break the setup.
@pytest.fixture
def users(db_session, allergens):
    wolf = Advo(name="Wolf")
    ellen = User(username="ellen", password="123", advo=wolf,
                 allergies=[allergens["Milk"]])
    olivia = User(username="olivia", password="456", advo=wolf)
    db_session.add_all([ellen, olivia])
    db_session.commit()
    return {"ellen": ellen, "olivia": olivia}


# The app, connected to the test database
@pytest.fixture
def app(db_session):
    return SnackApp(db_session)