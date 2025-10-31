# seed.py
from datetime import datetime
from sqlalchemy.exc import SQLAlchemyError
from data_models import db, Author, Book
from app import app  # Flask app for context

# Run inside the Flask app context
with app.app_context():
    print("⚙️  Seeding database...")

    try:
        # Reset database (drop all and recreate)
        db.drop_all()
        db.create_all()

        # === Authors ===
        authors = [
            Author(
                name="J.K. Rowling",
                birth_date=datetime.strptime("1965-07-31", "%Y-%m-%d").date(),
            ),
            Author(
                name="George Orwell",
                birth_date=datetime.strptime("1903-06-25", "%Y-%m-%d").date(),
                date_of_death=datetime.strptime("1950-01-21", "%Y-%m-%d").date(),
            ),
            Author(
                name="Haruki Murakami",
                birth_date=datetime.strptime("1949-01-12", "%Y-%m-%d").date(),
            ),
            Author(
                name="Jane Austen",
                birth_date=datetime.strptime("1775-12-16", "%Y-%m-%d").date(),
                date_of_death=datetime.strptime("1817-07-18", "%Y-%m-%d").date(),
            ),
            Author(
                name="Stephen King",
                birth_date=datetime.strptime("1947-09-21", "%Y-%m-%d").date(),
            ),
        ]

        # Validate and add authors
        for author in authors:
            author.validate()
            db.session.add(author)

        db.session.commit()
        print(f"✅ {len(authors)} authors added successfully.")

        # === Books ===
        books = [
            Book(
                title="Harry Potter and the Philosopher’s Stone",
                isbn="978-3-551-35400-1",
                publication_year=1997,
                author_id=authors[0].id,
            ),
            Book(
                title="Harry Potter and the Chamber of Secrets",
                isbn="978-3-551-35401-8",
                publication_year=1998,
                author_id=authors[0].id,
            ),
            Book(
                title="1984",
                isbn="978-0-452-28423-4",
                publication_year=1949,
                author_id=authors[1].id,
            ),
            Book(
                title="Animal Farm",
                isbn="978-0-452-28424-1",
                publication_year=1945,
                author_id=authors[1].id,
            ),
            Book(
                title="Kafka on the Shore",
                isbn="978-1-4000-7927-0",
                publication_year=2002,
                author_id=authors[2].id,
            ),
            Book(
                title="Norwegian Wood",
                isbn="978-0-375-70402-9",
                publication_year=1987,
                author_id=authors[2].id,
            ),
            Book(
                title="Pride and Prejudice",
                isbn="978-0-19-283355-2",
                publication_year=1813,
                author_id=authors[3].id,
            ),
            Book(
                title="Emma",
                isbn="978-0-14-143958-7",
                publication_year=1815,
                author_id=authors[3].id,
            ),
            Book(
                title="The Shining",
                isbn="978-0-385-12167-5",
                publication_year=1977,
                author_id=authors[4].id,
            ),
            Book(
                title="It",
                isbn="978-0-670-81302-5",
                publication_year=1986,
                author_id=authors[4].id,
            ),
        ]

        # Validate and add books
        for book in books:
            book.validate()
            db.session.add(book)

        db.session.commit()
        print(f"✅ {len(books)} books added successfully.")

    except ValueError as ve:
        db.session.rollback()
        print(f"❌ Validation error: {ve}")

    except SQLAlchemyError as e:
        db.session.rollback()
        print(f"❌ Database error: {str(e)}")

    except Exception as e:
        db.session.rollback()
        print(f"❌ Unexpected error: {str(e)}")

    finally:
        print("🏁 Seeding process completed.")
