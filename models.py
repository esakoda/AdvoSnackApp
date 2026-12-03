"""
The file that holds the schema/classes
that will be used to create objects
and connect to data tables.
"""

from database import Base

from sqlalchemy import Column, ForeignKey, Integer, String, Table, create_engine
from sqlalchemy.orm import declarative_base, relationship, sessionmaker

Base = declarative_base()

# Relationship tables

# A user can have many allergies; an allergen can belong to many users
user_allergens = Table(
    "user_allergens",
    Base.metadata,
    Column("user_id", Integer, ForeignKey("users.id"), primary_key=True),
    Column("allergen_id", Integer, ForeignKey("allergens.id"), primary_key=True),
)

# A snack can contain many allergens; an allergen can be in many snacks
snack_allergens = Table(
    "snack_allergens",
    Base.metadata,
    Column("snack_id", Integer, ForeignKey("snacks.id"), primary_key=True),
    Column("allergen_id", Integer, ForeignKey("allergens.id"), primary_key=True),
)

# Classes

class Advo(Base):
    __tablename__ = "advos"

    id = Column(Integer, primary_key=True)
    name = Column(String, unique=True, nullable=False)

    # One advo -> many users
    users = relationship("User", back_populates="advo")

    def __init__(self, name):
        self.name = name

    def __repr__(self):
        return f"<Advo {self.name}>"


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    username = Column(String, unique=True, nullable=False)
    password = Column(String, nullable=False)
    advo_id = Column(Integer, ForeignKey("advos.id"))

    # Many users -> one advo
    advo = relationship("Advo", back_populates="users")

    # Many-to-many with allergens
    allergies = relationship("Allergen", secondary=user_allergens, back_populates="users")

    def __init__(self, username, password, advo=None, allergies=None):
        self.username = username
        self.password = password
        self.advo = advo
        self.allergies = allergies if allergies is not None else []

    def __repr__(self):
        return f"<User {self.username}>"


class Allergen(Base):
    __tablename__ = "allergens"

    id = Column(Integer, primary_key=True)
    name = Column(String, unique=True, nullable=False)

    users = relationship("User", secondary=user_allergens, back_populates="allergies")
    snacks = relationship("Snack", secondary=snack_allergens, back_populates="allergens")

    def __init__(self, name):
        self.name = name

    def __repr__(self):
        return f"<Allergen {self.name}>"


class Snack(Base):
    __tablename__ = "snacks"

    id = Column(Integer, primary_key=True)
    name = Column(String, unique=True, nullable=False)
    category = Column(String)

    allergens = relationship("Allergen", secondary=snack_allergens, back_populates="snacks")

    def __init__(self, name, category=None, allergens=None):
        self.name = name
        self.category = category
        self.allergens = allergens if allergens is not None else []

    def __repr__(self):
        return f"<Snack {self.name}>"


# ---------- Database setup ----------

engine = create_engine("sqlite:///advo_snacks.db")
Session = sessionmaker(bind=engine)