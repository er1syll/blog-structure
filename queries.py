from pathlib import Path

from sqlalchemy import event, func, select, text
from sqlalchemy.orm import Session, selectinload

from models import Comment, Post, Tag, User
from seed import engine


statements = [

    # Query 1: JOIN posts with their authors
    select(Post.title, User.username)
    .join(Post.author)
    .order_by(Post.id),

    # Query 2: Count comments for each post
    select(
        Post.title,
        func.count(Comment.id).label("comments")
    )
    .outerjoin(Post.comments)
    .group_by(Post.id)
    .order_by(Post.id),

    # Query 3: Top 2 authors by number of posts
    select(
        User.username,
        func.count(Post.id).label("total")
    )
    .join(User.posts)
    .group_by(User.id)
    .order_by(func.count(Post.id).desc(), User.username)
    .limit(2),

    # Query 4: Find posts with the Python tag
    select(Post.title)
    .join(Post.tags)
    .where(Tag.name == "python")
    .order_by(Post.id),
]


# Query 5: Demonstrate and fix the N+1 problem
def load_comments(eager):
    calls = []

    # Count executed SQL statements
    def record(conn, cursor, statement, parameters, context, executemany):
        calls.append(statement)

    query = select(Post).order_by(Post.id)

    # Fix N+1 using selectinload
    if eager:
        query = query.options(selectinload(Post.comments))

    event.listen(engine, "before_cursor_execute", record)

    try:
        rows = []

        with Session(engine) as session:

            for post in session.scalars(query):

                comments = sorted(
                    post.comments,
                    key=lambda item: item.id
                )

                for comment in comments or [None]:

                    rows.append((
                        post.id,
                        post.title,
                        comment.id if comment else None,
                        comment.body if comment else None
                    ))

        return rows, len(calls)

    finally:
        event.remove(engine, "before_cursor_execute", record)


def main():

    # Read raw SQL queries from queries.sql
    sql = Path(__file__).with_name("queries.sql").read_text()

    queries = [
        part.strip()
        for part in sql.split(";")
        if part.strip()
    ]

    with Session(engine) as session:

        # Execute raw SQL queries
        results = [
            session.execute(text(q)).all()
            for q in queries
        ]

        # Execute SQLAlchemy queries
        orm = [
            session.execute(q).all()
            for q in statements
        ]

    # N+1 problem
    lazy, before = load_comments(False)

    # N+1 solution
    eager, after = load_comments(True)

    # Compare SQL and SQLAlchemy results
    if lazy != eager or results != orm + [eager]:
        raise ValueError(
            "The two implementations returned different rows."
        )

    # Print results
    for i, rows in enumerate(results, 1):

        print(f"Query {i}")

        for row in rows:
            print(
                " | ".join(
                    str(value) if value is not None else "NULL"
                    for value in row
                )
            )

        print()

    print(f"Lazy loading: {before} SQL statements")
    print(f"Selectinload: {after} SQL statements")

    print("All five SQL and ORM results match.")


if __name__ == "__main__":
    main()