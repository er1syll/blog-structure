from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session
from alembic.config import Config
from models import User, Post, Comment, Tag


config = Config("alembic.ini")
database_url = config.get_main_option("sqlalchemy.url")

engine = create_engine(database_url)


def seed():
    with Session(engine) as session:
        if session.scalar(select(Post.id).limit(1)) or session.scalar(select(Tag.id).limit(1)):
            print("Posts or tags already exist. Skipping sample data.")
            return

        # 1. Create or retrieve users
        user1 = session.scalar(
            select(User).where(User.username == "ali")
        )
        user2 = session.scalar(
            select(User).where(User.username == "dana")
        )
        user3 = session.scalar(
            select(User).where(User.username == "mira")
        )

        if user1 is None:
            user1 = User(
                username="ali",
                email="ali@example.com"
            )

        if user2 is None:
            user2 = User(
                username="dana",
                email="dana@example.com"
            )

        if user3 is None:
            user3 = User(
                username="mira",
                email="mira@example.com"
            )

        session.add_all([user1, user2, user3])

        # 2. Create tags
        tag1 = Tag(name="python")
        tag2 = Tag(name="fastapi")
        tag3 = Tag(name="sql")
        tag4 = Tag(name="postgresql")

        session.add_all([tag1, tag2, tag3, tag4])

        # 3. Create posts
        post1 = Post(
            title="Introduction to Python",
            body="Python is a beginner-friendly language.",
            author=user1,
            status="published",
            tags=[tag1]
        )

        post2 = Post(
            title="Building APIs with FastAPI",
            body="FastAPI helps us build REST APIs.",
            author=user1,
            status="published",
            tags=[tag1, tag2]
        )

        post3 = Post(
            title="Understanding SQL",
            body="SQL allows us to query databases.",
            author=user2,
            status="published",
            tags=[tag3, tag4]
        )

        post4 = Post(
            title="PostgreSQL Basics",
            body="PostgreSQL is a relational database.",
            author=user3,
            status="published",
            tags=[tag4]
        )

        post5 = Post(
            title="SQLAlchemy Tutorial",
            body="Learn how to use ORM in Python.",
            author=user2,
            status="draft",
            tags=[tag1, tag3, tag4]
        )

        session.add_all([
            post1, post2, post3, post4, post5
        ])

        # 4. Create comments
        comment1 = Comment(
            body="Great introduction!",
            author=user2,
            post=post1
        )

        comment2 = Comment(
            body="Very helpful, thanks!",
            author=user3,
            post=post1
        )

        comment3 = Comment(
            body="Can you explain async functions?",
            author=user2,
            post=post2
        )

        comment4 = Comment(
            body="I love FastAPI!",
            author=user3,
            post=post2
        )

        comment5 = Comment(
            body="Can you explain JOIN?",
            author=user1,
            post=post3
        )

        comment6 = Comment(
            body="SQL is interesting.",
            author=user3,
            post=post3
        )

        comment7 = Comment(
            body="Thanks for the tutorial!",
            author=user1,
            post=post4
        )

        session.add_all([
            comment1, comment2, comment3,
            comment4, comment5, comment6,
            comment7
        ])

        # 5. Save everything
        session.commit()

        print("Database seeded successfully!")


if __name__ == "__main__":
    seed()