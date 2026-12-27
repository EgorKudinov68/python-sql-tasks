import psycopg
from psycopg.rows import dict_row


conn = psycopg.connect(
    host="127.0.0.1",
    port=5432,
    user="python_sql_user",
    password="python_sql_password",
    dbname="python_sql_db",
    row_factory=dict_row,
)


# BEGIN (write your solution here)
def create_post(conn, post):
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO posts (title, content, author_id)
                VALUES (%s, %s, %s)
                RETURNING id
                """,
                (post["title"], post["content"], post["author_id"])
            )
            post_id = cur.fetchone()[0]

        conn.commit()
        return post_id

    except Exception:
        conn.rollback()
        raise

def add_comment(conn, comment):
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO comments (post_id, author_id, content)
                VALUES (%s, %s, %s)
                RETURNING id
                """,
                (
                    comment["post_id"],
                    comment["author_id"],
                    comment["content"]
                )
            )
            comment_id = cur.fetchone()[0]

        conn.commit()
        return comment_id

    except Exception:
        conn.rollback()
        raise

def get_latest_posts(conn, count):
    with conn.cursor() as cur:
        cur.execute(
            """
            SELECT id, title, content, author_id, created_at
            FROM posts
            ORDER BY created_at DESC, id DESC
            LIMIT %s
            """,
            (count,)
        )

        posts = cur.fetchall()

        result = []

        for post in posts:
            post_dict = {
                "id": post[0],
                "title": post[1],
                "content": post[2],
                "author_id": post[3],
                "created_at": post[4],
                "comments": []
            }

            cur.execute(
                """
                SELECT id, post_id, author_id, content, created_at
                FROM comments
                WHERE post_id = %s
                ORDER BY created_at, id
                """,
                (post[0],)
            )

            comments = cur.fetchall()

            post_dict["comments"] = [
                {
                    "id": comment[0],
                    "post_id": comment[1],
                    "author_id": comment[2],
                    "content": comment[3],
                    "created_at": comment[4]
                }
                for comment in comments
            ]

            result.append(post_dict)

        return result
# END
