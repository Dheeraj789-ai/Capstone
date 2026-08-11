import sqlite3
import pandas as pd

conn = sqlite3.connect("books.db")
cursor = conn.cursor()

query1 = """
SELECT title, price_gbp, rating
FROM books
WHERE rating = 5;
"""

query2 = """
SELECT title, price_inr
FROM books
ORDER BY price_inr DESC;
"""
query3 = """
SELECT *
FROM books
LIMIT 10;
"""

query4 = """
SELECT DISTINCT rating
FROM books;
"""
query5 = """
SELECT title, price_gbp
FROM books
WHERE price_gbp BETWEEN 20 AND 40;
"""
join_query = """
SELECT b.title, c.category_name, b.rating, b.price_inr
FROM books AS b
JOIN categories AS c ON b.category_id = c.category_id
ORDER BY b.rating, b.title;
"""
queries = [
    ("Query1", query1),
    ("Query2", query2),
    ("Query3", query3),
    ("Query4", query4),
    ("Query5", query5),
    ("Join", join_query)
]

for name , query in queries:
    print("\n" + "=" * 60)
    print(name)
    print("=" * 60)

    df = pd.read_sql(query,conn)
    print(df)
    
    df.to_csv(f"{name}.csv", index=False) 

books_df = pd.read_sql("SELECT * FROM books", conn)
categories_df = pd.read_sql("SELECT * FROM categories",conn)

sql_join = pd.read_sql(join_query,conn)
merge_df = books_df.merge(
    categories_df,
    left_on="category_id",
    right_on="category_id"
)

merge_df = merge_df[[
    "title",
    "category_name",
    "rating",
    "price_inr"
]]

merge_df = merge_df.sort_values(
    by=["rating", "title"],
    ascending=[True, True]
).reset_index(drop=True)

sql_join = sql_join.sort_values(
    by=["rating", "title"],
    ascending=[True, True]
).reset_index(drop=True)
print("\nSQL JOIN")
print(sql_join.head())


print("\nPandas Merge")
print(merge_df.head())

print("\nAre both outputs equal?")
print(sql_join.equals(merge_df))

conn.close()