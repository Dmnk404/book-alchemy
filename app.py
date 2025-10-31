import os
from flask import Flask, render_template, request, redirect, url_for, flash
from sqlalchemy.exc import SQLAlchemyError
from data_models import db, Author, Book
from datetime import datetime

# --- Create Flask app ---
app = Flask(__name__)
app.config["SECRET_KEY"] = "supersecret"

# --- Database path setup ---
basedir = os.path.abspath(os.path.dirname(__file__))
os.makedirs(os.path.join(basedir, "data"), exist_ok=True)
db_path = os.path.join(basedir, "data", "library.sqlite")
app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{db_path}"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

# --- Initialize SQLAlchemy ---
db.init_app(app)

# --- Create tables if they don’t exist ---
with app.app_context():
    db.create_all()


@app.route('/')
def home():
    """
    Render the home page displaying all books or search results.

    Query parameter:
        query (str): Optional search term to match book titles or author names.
    """
    search_query = request.args.get('query')
    if search_query:
        books = Book.query.join(Book.author).filter(
            (Book.title.ilike(f"%{search_query}%")) |
            (Author.name.ilike(f"%{search_query}%"))
        ).order_by(Book.title).all()

        if not books:
            flash(f"No books found containing '{search_query}'.", "warning")
    else:
        books = Book.query.order_by(Book.title).all()

    return render_template('home.html', books=books)


@app.route('/add_author', methods=['GET', 'POST'])
def add_author():
    """
    Handle adding a new author via form submission.

    Validates:
        - Name must not be empty.
        - Dates must be valid (format YYYY-MM-DD).

    Uses Author.validate() before committing to the database.
    """
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        birth_date_str = request.form.get('birth_date', '')
        death_date_str = request.form.get('date_of_death', '')

        if not name:
            flash("Author name is required.", "danger")
            return redirect(url_for('add_author'))

        # Parse dates (optional fields)
        birth_date = None
        date_of_death = None
        try:
            if birth_date_str:
                birth_date = datetime.strptime(birth_date_str, '%Y-%m-%d').date()
            if death_date_str:
                date_of_death = datetime.strptime(death_date_str, '%Y-%m-%d').date()
        except ValueError:
            flash("Invalid date format. Use YYYY-MM-DD.", "danger")
            return redirect(url_for('add_author'))

        # Create and validate Author object
        new_author = Author(name=name, birth_date=birth_date, date_of_death=date_of_death)
        try:
            new_author.validate()  # <-- NEW: Validate before committing
            db.session.add(new_author)
            db.session.commit()
            flash(f"Author '{name}' added successfully!", "success")

        except ValueError as ve:
            db.session.rollback()
            flash(f"Validation error: {ve}", "danger")

        except SQLAlchemyError as e:
            db.session.rollback()
            flash(f"Database error: {str(e)}", "danger")

        return redirect(url_for('add_author'))

    return render_template('add_author.html')

@app.route('/add_book', methods=['GET', 'POST'])
def add_book():
    """
    Handle adding a new book via form submission.

    Validates:
        - Title and ISBN must not be empty.
        - Publication year must be a positive integer.
        - Author must exist.

    Uses Book.validate() before committing to the database.
    """
    authors = Author.query.all()

    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        isbn = request.form.get('isbn', '').strip()
        publication_year_str = request.form.get('publication_year', '').strip()
        author_id = request.form.get('author_id')

        # Convert year if provided
        publication_year = None
        if publication_year_str:
            if not publication_year_str.isdigit() or int(publication_year_str) <= 0:
                flash("Publication year must be a positive number.", "danger")
                return redirect(url_for('add_book'))
            publication_year = int(publication_year_str)

        if not author_id:
            flash("Please select an author.", "danger")
            return redirect(url_for('add_book'))

        # Create and validate Book object
        new_book = Book(
            title=title,
            isbn=isbn,
            publication_year=publication_year,
            author_id=int(author_id)
        )

        try:
            new_book.validate()  # <-- NEW: validate before writing
            db.session.add(new_book)
            db.session.commit()
            flash(f"Book '{title}' added successfully!", "success")

        except ValueError as ve:
            db.session.rollback()
            flash(f"Validation error: {ve}", "danger")

        except SQLAlchemyError as e:
            db.session.rollback()
            flash(f"Database error: {str(e)}", "danger")

        return redirect(url_for('add_book'))

    return render_template('add_book.html', authors=authors)

@app.route('/book/<int:book_id>/delete', methods=['POST'])
def delete_book(book_id):
    """
    Delete a book by ID, and delete the author if no books remain.
    Rolls back on database errors.
    """
    try:
        book = Book.query.get_or_404(book_id)
        author = book.author

        db.session.delete(book)
        db.session.commit()

        remaining_books = Book.query.filter_by(author_id=author.id).count()
        if remaining_books == 0:
            db.session.delete(author)
            db.session.commit()
            flash(f"Book '{book.title}' and author '{author.name}' deleted.", "success")
        else:
            flash(f"Book '{book.title}' deleted.", "success")

    except SQLAlchemyError as e:
        db.session.rollback()
        flash(f"Database error: {str(e)}", "danger")

    return redirect(url_for('home'))


@app.route('/book/<int:book_id>')
def book_detail(book_id):
    """
    Display detailed information about a specific book.
    """
    book = Book.query.get_or_404(book_id)
    return render_template('book_detail.html', book=book)


@app.route('/author/<int:author_id>')
def author_detail(author_id):
    """
    Display details about an author and their books.
    """
    author = Author.query.get_or_404(author_id)
    books = Book.query.filter_by(author_id=author.id).all()
    return render_template('author_detail.html', author=author, books=books)


@app.route('/author/<int:author_id>/delete', methods=['POST'])
def delete_author(author_id):
    """
    Delete an author and all their books.
    Rolls back on database errors.
    """
    try:
        author = Author.query.get_or_404(author_id)
        db.session.delete(author)
        db.session.commit()
        flash(f"Author '{author.name}' and their books deleted.", "success")
    except SQLAlchemyError as e:
        db.session.rollback()
        flash(f"Database error: {str(e)}", "danger")

    return redirect(url_for('home'))


if __name__ == '__main__':
    app.run(debug=True)
