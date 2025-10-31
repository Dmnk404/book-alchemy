from flask_sqlalchemy import SQLAlchemy
from datetime import date

# --- Initialize SQLAlchemy instance ---
db = SQLAlchemy()


class Author(db.Model):
    """
    Represents an author in the library database.

    Attributes:
        id (int): Primary key.
        name (str): The full name of the author (required).
        birth_date (date): The date of birth (required, must be valid date).
        date_of_death (date, optional): The date of death (if applicable).
        books (list[Book]): List of all books written by this author.
    """

    __tablename__ = "authors"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    birth_date = db.Column(db.Date, nullable=False)
    date_of_death = db.Column(db.Date, nullable=True)

    # Relationship: one author can have multiple books
    books = db.relationship(
        "Book",
        backref="author",
        cascade="all, delete",
        passive_deletes=True
    )

    def __repr__(self):
        return f"<Author {self.name}>"

    def validate(self):
        """
        Validate author data before saving to the database.

        Raises:
            ValueError: If the author's name or birth_date is invalid.
        """
        if not self.name or not self.name.strip():
            raise ValueError("Author name cannot be empty.")
        if not isinstance(self.birth_date, date):
            raise ValueError("Birth date must be a valid date object.")
        if self.date_of_death and not isinstance(self.date_of_death, date):
            raise ValueError("Date of death must be a valid date object.")


class Book(db.Model):
    """
    Represents a book in the library database.

    Attributes:
        id (int): Primary key.
        title (str): The title of the book (required).
        isbn (str): ISBN number (optional).
        publication_year (int): Year the book was published (optional but must be positive if set).
        author_id (int): Foreign key referencing the author (required).
    """

    __tablename__ = "books"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    isbn = db.Column(db.String(20))
    publication_year = db.Column(db.Integer)
    author_id = db.Column(db.Integer, db.ForeignKey("authors.id", ondelete="CASCADE"))

    def __repr__(self):
        return f"<Book {self.title}>"

    def validate(self):
        """
        Validate book data before saving to the database.

        Raises:
            ValueError: If the book's title, year, or ISBN is invalid.
        """
        if not self.title or not self.title.strip():
            raise ValueError("Book title cannot be empty.")
        if self.publication_year is not None:
            if not isinstance(self.publication_year, int) or self.publication_year <= 0:
                raise ValueError("Publication year must be a positive integer.")
