# Week 7 · Blog database

Five PostgreSQL tables model a blog. Each post has one author and any number of comments. A tag can appear on many posts. The composite key in post_tags prevents duplicate links.

## Start locally

Run these commands from the extracted week7 folder on macOS or Linux with Python 3.14 and Docker Desktop running. If blog-postgres-5433 is already running, skip the Docker command. If stopped, use `docker start blog-postgres-5433`.

```sh
docker run -d --name blog-postgres-5433 -p 127.0.0.1:5433:5432 -e POSTGRES_DB=blog -e POSTGRES_PASSWORD=postgres postgres:16
```

The local practice password and port are configured in alembic.ini. Wait for PostgreSQL to start, then run

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
alembic upgrade head
python seed.py
python queries.py
```

The migration already exists in migrations/versions. The seed reuses matching usernames and skips insertion if any posts or tags exist. The sample contains three authors, five posts, four tags, nine tag links and seven comments.

## ER diagram

```mermaid
erDiagram
    users ||--o{ posts : writes
    users ||--o{ comments : writes
    posts ||--o{ comments : receives
    posts ||--o{ post_tags : has
    tags ||--o{ post_tags : labels
    users {
        int id PK
        string username UK
        string email UK
        timestamp created_at
    }
    posts {
        int id PK
        int author_id FK
        string title
        text body
        string status
        timestamp created_at
        timestamp updated_at
    }
    comments {
        int id PK
        int post_id FK
        int author_id FK
        text body
        timestamp created_at
    }
    tags {
        int id PK
        string name UK
    }
    post_tags {
        int post_id PK,FK
        int tag_id PK,FK
    }
```

## Five queries

Compare [raw SQL](queries.sql) with [SQLAlchemy](queries.py). Run SQL alone with

```sh
docker exec -i blog-postgres-5433 psql -U postgres -d blog < queries.sql
```

1. Join posts to users to display the author's username.
2. Count comment IDs with a left join so a post with no comments returns zero.
3. Rank authors by post count, including drafts. Break ties alphabetically.
4. Find posts linked to the python tag through post_tags.
5. Read all posts with their comments. Lazy loading issues one query for posts and one per post for comments. With five posts that took six statements. selectinload fetched posts and then all related comments in two statements. Raw SQL uses one left join. The script checks all three outputs for equality.

## Results on a fresh database

IDs may differ on an existing database.

```text
Query 1
Introduction to Python | ali
Building APIs with FastAPI | ali
Understanding SQL | dana
PostgreSQL Basics | mira
SQLAlchemy Tutorial | dana

Query 2
Introduction to Python | 2
Building APIs with FastAPI | 2
Understanding SQL | 2
PostgreSQL Basics | 1
SQLAlchemy Tutorial | 0

Query 3
ali | 2
dana | 2

Query 4
Introduction to Python
Building APIs with FastAPI
SQLAlchemy Tutorial

Query 5
1 | Introduction to Python | 1 | Great introduction!
1 | Introduction to Python | 2 | Very helpful, thanks!
2 | Building APIs with FastAPI | 3 | Can you explain async functions?
2 | Building APIs with FastAPI | 4 | I love FastAPI!
3 | Understanding SQL | 5 | Can you explain JOIN?
3 | Understanding SQL | 6 | SQL is interesting.
4 | PostgreSQL Basics | 7 | Thanks for the tutorial!
5 | SQLAlchemy Tutorial | NULL | NULL
```
