import os
import sqlite3
import pandas as pd

df = pd.read_csv("books.csv")

df["price_gbp"] = pd.to_numeric(df["price_gbp"], errors="coerce").fillna(0.0)
df["price_inr"] = pd.to_numeric(df["price_inr"], errors="coerce").fillna(0.0)
df["rating"] = pd.to_numeric(df["rating"], errors="coerce").fillna(0).astype(int)
df["in_stock"] = df["in_stock"].astype(bool).astype(int)

if os.path.exists("books.db"):
    os.remove("books.db")

conn = sqlite3.connect("books.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE categories(

    category_id INTEGER PRIMARY KEY AUTOINCREMENT,

    category_name TEXT UNIQUE

)
""")

cursor.execute("""
CREATE TABLE books(

    book_id INTEGER PRIMARY KEY AUTOINCREMENT,

    title TEXT,

    price_gbp REAL,

    price_inr REAL,

    rating INTEGER,

    in_stock INTEGER,

    category_id INTEGER,

    FOREIGN KEY(category_id)

    REFERENCES categories(category_id)

)
""")

categories = [str(category) for category in df["category"].dropna().unique()]
for category in categories:
    cursor.execute("""

    INSERT OR IGNORE INTO categories(category_name)

    VALUES(?)

    """, (category,))

conn.commit()

cursor.execute("""

SELECT

category_id,

category_name

FROM categories

""")

category_dict = {}
for row in cursor.fetchall():
    category_dict[row[1]] = row[0]

for _, row in df.iterrows():
    cursor.execute("""

    INSERT INTO books(

        title,

        price_gbp,

        price_inr,

        rating,

        in_stock,

        category_id

    )

    VALUES(?,?,?,?,?,?)

    """,
    (
        str(row["title"]),
        float(row["price_gbp"]),
        float(row["price_inr"]),
        int(row["rating"]),
        int(row["in_stock"]),
        category_dict[str(row["category"])]
    ))

conn.commit()

print("Database Created Successfully")

print("Books Inserted :", len(df))

print("Categories :", len(categories))

conn.close()
