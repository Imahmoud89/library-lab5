USE library;

-- F2.1: Books above the average price, most expensive first (uses the view book_details)
SELECT title, price, (SELECT AVG(price) FROM book_details) AS average_price
FROM book_details
WHERE price > (SELECT AVG(price) FROM book_details)
ORDER BY price DESC;

-- F2.2a: Books that were never borrowed
SELECT b.book_id, b.title
FROM book b
WHERE NOT EXISTS (SELECT * FROM loan l WHERE l.book_id = b.book_id);

-- F2.2b: Members who never borrowed a book
SELECT m.member_id, m.name
FROM member m
WHERE NOT EXISTS (SELECT * FROM loan l WHERE l.member_id = m.member_id);

-- F2.3a: Most expensive book of each category (uses the view book_details)
SELECT d.category_name, d.title, d.price
FROM book_details d
WHERE d.price = (SELECT MAX(x.price) FROM book_details x WHERE x.category_id = d.category_id)
ORDER BY d.category_name;

-- F2.3b: Books that cost more than the average price of their own category
SELECT d.category_name, d.title, d.price
FROM book_details d
WHERE d.price > (SELECT AVG(x.price) FROM book_details x WHERE x.category_id = d.category_id)
ORDER BY d.category_name, d.price DESC;

-- F2.4a: Average number of loans per member (members with 0 loans count too)
SELECT AVG(t.loans) AS average_loans_per_member
FROM (SELECT m.member_id, COUNT(l.loan_id) AS loans
      FROM member m LEFT JOIN loan l ON l.member_id = m.member_id
      GROUP BY m.member_id) t;

-- F2.4a2: Members who have more loans than this average
SELECT m.member_id, m.name, COUNT(l.loan_id) AS loans
FROM member m JOIN loan l ON l.member_id = m.member_id
GROUP BY m.member_id, m.name
HAVING COUNT(l.loan_id) > (SELECT AVG(t.loans)
                           FROM (SELECT COUNT(l2.loan_id) AS loans
                                 FROM member m2 LEFT JOIN loan l2 ON l2.member_id = m2.member_id
                                 GROUP BY m2.member_id) t);

-- F2.4b: Authors who have at least one book that was borrowed
SELECT a.author_id, a.name
FROM author a
WHERE EXISTS (SELECT * FROM book b JOIN loan l ON l.book_id = b.book_id
              WHERE b.author_id = a.author_id);

-- F2.5a: Every book with its number of reviews, average rating and a label
SELECT b.book_id, b.title,
       COUNT(r.review_id)                  AS reviews,
       COALESCE(ROUND(AVG(r.rating), 2), 0) AS average_rating,
       CASE WHEN COUNT(r.review_id) = 0 THEN 'No review'
            WHEN AVG(r.rating) >= 4.5   THEN 'Excellent'
            WHEN AVG(r.rating) >= 3.5   THEN 'Good'
            ELSE 'Fair' END               AS label
FROM book b LEFT JOIN review r ON r.book_id = b.book_id
GROUP BY b.book_id, b.title
ORDER BY b.book_id;

-- F2.5b: Books whose average rating is higher than the average of all the ratings
SELECT b.book_id, b.title, ROUND(AVG(r.rating), 2) AS average_rating
FROM book b JOIN review r ON r.book_id = b.book_id
GROUP BY b.book_id, b.title
HAVING AVG(r.rating) > (SELECT AVG(rating) FROM review);

-- F2.6a: Countries of the authors and of the publishers, each once
SELECT country FROM author UNION SELECT country FROM publisher ORDER BY country;

-- F2.6b: Countries that have both an author and a publisher (MySQL 8.0.31+)
SELECT country FROM author INTERSECT SELECT country FROM publisher ORDER BY country;

-- F2.6c: Countries that have an author but no publisher (MySQL 8.0.31+)
SELECT country FROM author EXCEPT SELECT country FROM publisher ORDER BY country;

-- F2.6d: Names of the authors and of the members, with a type column
SELECT name, 'Author' AS type FROM author
UNION ALL
SELECT name, 'Member' AS type FROM member
ORDER BY name;
