"""
Shared fixtures for all test files in this folder.
pytest finds this file automatically, so test files
never need to import from it.
"""

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from database import Base
import models 


# Gives each test its own empty, in-memory database so it doesn't touch the real database
@pytest.fixture
def db_session():
    # Create a connection to a empty database that lives in RAM
    engine = create_engine("sqlite:///:memory:")
    # Builds the table
    Base.metadata.create_all(engine)
    # Opens a session
    session = Session(engine)

    # Pass session to the test; test begins to run
    yield session  

    # Closes session and deletes database
    session.close()
    engine.dispose()
