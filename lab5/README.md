# Lab 5 - Problem 2 (library with reviews) and the website

**Team:** <names, IDs, who did what>

## Files
`problem2_DDL.sql` (7 tables + CHECK + UNIQUE + view `book_details`), `problem2_DML.sql` (seed data), `problem2_Queries.sql` (F2.1-F2.6), `website/`.

## How to run
1. MySQL 8.0.31 or later (INTERSECT and EXCEPT need it): `mysql -u root -p -e "SELECT VERSION();"`
2. `mysql -u root -p < problem2_DDL.sql` then `mysql -u root -p < problem2_DML.sql`
3. `cd website`, create a virtual environment, `pip install -r requirements.txt`
4. Copy `.env.example` to `.env` and set `DB_PASSWORD`
5. `python app.py`, open http://localhost:5000

The home page links to every page: CRUD for all tables (Lab 3), search/catalogue/reports/loans (Lab 4), and the Lab 5 pages. The report pages read the SQL from `website/queries_lab4.sql` and `website/queries_lab5.sql`, which are copies of the `problem2_Queries.sql` files, so keep them equal if you edit a query.

## Seed data checks
Average price 17.599 (books above it: 2, 7, 8, 9, 10) - book 10 never borrowed, books 6 and 10 without review - book 1 has reviews 5 and 4 - Colombia has an author and no publisher - Fiction has several prices - member 1 has 5 loans (average 2.4) - average of all ratings 3.8.
