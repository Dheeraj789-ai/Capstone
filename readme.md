# Data Pipeline – Book Catalog Scraping and Relational Database

## Overview

This module implements an end-to-end data pipeline using the public scraping-practice website `books.toscrape.com`.

The pipeline follows:

**Scrape → Clean → Transform → Store → Query → Analyze**

The project demonstrates web scraping, data cleaning, currency conversion, relational database design, SQL querying, and pandas-based analysis.

---

## Data Source

The data is collected from:

https://books.toscrape.com/

The website is specifically designed for scraping practice and does not require login, an API key, or a paid subscription.

The scraper collects books from the first 5 paginated catalogue pages, resulting in at least 60 book records.

---

## Technologies Used

* Python
* Requests
* BeautifulSoup
* Pandas
* SQLite
* SQL

---

## Installation

From the `data_pipeline` directory:

```bash
pip install -r requirements.txt
```

---

## How to Run

### Step 1 – Scrape and clean the data

```bash
python scraper.py
```

This creates:

```text
books.csv
```

The CSV contains:

* title
* price_gbp
* price_inr
* rating
* in_stock
* category

### Step 2 – Create the SQLite database

```bash
python database.py
```

This creates:

```text
books.db
```

The database contains the normalized `categories` and `books` tables.

### Step 3 – Execute SQL queries

```bash
python queries.py
```

This executes the required SQL queries and saves their outputs as CSV files.

---

## Data Cleaning Decisions

### Price

The website provides prices with the GBP currency symbol.

Example:

```text
£51.77
```

The currency symbol is removed and the value is converted to a floating-point number.

The resulting column is:

```text
price_gbp
```

### Rating

The website provides ratings as text:

```text
One
Two
Three
Four
Five
```

These are converted into integers:

```text
One   → 1
Two   → 2
Three → 3
Four  → 4
Five  → 5
```

### Availability

Availability text is converted to a boolean value.

```text
In stock → True
Otherwise → False
```

SQLite stores the boolean values as integers:

```text
True  → 1
False → 0
```

### Missing Values

If a numeric field cannot be parsed, median imputation is used.

For mandatory text fields such as `title` and `category`, rows with missing values are dropped because these fields are required to identify and classify a book correctly.

The pipeline therefore does not crash because of an unexpected numeric or rating value.

---

## Currency Conversion

The project requires a fixed baseline conversion rate.

```text
1 GBP = 105.50 INR
```

This is an artificial, project-defined constant.

No external currency API is used.

The INR price is calculated as:

```text
price_inr = price_gbp × 105.50
```

Example:

```text
£51.77 × 105.50 = ₹5461.74
```

---

## Database Design

The SQLite database is normalized into two related tables.

### categories

```text
category_id     INTEGER PRIMARY KEY
category_name   TEXT UNIQUE
```

### books

```text
book_id       INTEGER PRIMARY KEY
title         TEXT
price_gbp     REAL
price_inr     REAL
rating        INTEGER
in_stock      INTEGER
category_id   INTEGER FOREIGN KEY
```

The relationship is:

```text
categories
    |
    | 1-to-many
    |
books
```

`books.category_id` references `categories.category_id`.

This avoids repeatedly storing the category name for every book.

---

## SQL Queries

The project executes queries demonstrating:

1. `SELECT`
2. `WHERE`
3. `ORDER BY`
4. `LIMIT`
5. `DISTINCT`
6. `BETWEEN`
7. `JOIN`

### Query 1 – Five-star books

```sql
SELECT title, price_gbp, rating
FROM books
WHERE rating = 5;
```

### Query 2 – Books ordered by INR price

```sql
SELECT title, price_inr
FROM books
ORDER BY price_inr DESC;
```

### Query 3 – First 10 books

```sql
SELECT *
FROM books
LIMIT 10;
```

### Query 4 – Distinct ratings

```sql
SELECT DISTINCT rating
FROM books;
```

### Query 5 – Books between £20 and £40

```sql
SELECT title, price_gbp
FROM books
WHERE price_gbp BETWEEN 20 AND 40;
```

### Query 6 – Books with categories

```sql
SELECT
    b.title,
    c.category_name,
    b.rating,
    b.price_inr
FROM books b
JOIN categories c
ON b.category_id = c.category_id
ORDER BY b.rating DESC;
```

---

## Pandas Validation

The SQL JOIN result is loaded into pandas using:

```python
pd.read_sql()
```

The same relationship is reproduced using:

```python
pd.merge()
```

The outputs are compared using:

```python
sql_join.equals(merge_df)
```

The expected result is:

```text
True
```

This confirms that the SQL JOIN and pandas merge produce equivalent results.

---

## Output Files

The module produces:

```text
books.csv
books.db

Query1.csv
Query2.csv
Query3.csv
Query4.csv
Query5.csv
Join.csv
```

These files contain the cleaned dataset, SQLite database, and executed query outputs.

---

## Module Structure

```text
data_pipeline/
│
├── scraper.py
├── database.py
├── queries.py
├── books.csv
├── books.db
├── requirements.txt
├── README.md
│
├── Query1.csv
├── Query2.csv
├── Query3.csv
├── Query4.csv
├── Query5.csv
└── Join.csv
```

---

## End-to-End Pipeline

```text
books.toscrape.com
        ↓
Requests
        ↓
BeautifulSoup
        ↓
Raw book data
        ↓
Pandas cleaning
        ↓
GBP → INR conversion
        ↓
books.csv
        ↓
SQLite
        ↓
categories + books
        ↓
SQL queries
        ↓
pd.read_sql()
        ↓
pd.merge()
        ↓
Validation
```

## Conclusion

This module demonstrates a complete raw-to-relational data pipeline for catalog-style data. It covers extraction, transformation, validation, normalized database storage, SQL querying, and pandas-based analysis.
