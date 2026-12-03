USE library;

-- Two authors from Egypt and three from the UK; Jane Austen (5) has no books;
-- Orwell (3) wrote 3 books; Egypt and UK have both authors and publishers.
INSERT INTO author (author_id, name, country) VALUES
(1, 'Naguib Mahfouz',         'Egypt'),
(2, 'Taha Hussein',           'Egypt'),
(3, 'George Orwell',          'UK'),
(4, 'Gabriel Garcia Marquez', 'Colombia'),   -- Colombia: an author and no publisher
(5, 'Jane Austen',            'UK'),         -- author with no books
(6, 'Stephen Hawking',        'UK');

INSERT INTO publisher (publisher_id, name, country) VALUES
(1, 'Dar El Shorouk', 'Egypt'),
(2, 'Penguin Books',  'UK'),
(3, 'Hachette',       'France');

INSERT INTO category (category_id, name) VALUES
(1, 'Fiction'), (2, 'History'), (3, 'Science');

-- Average price = 17.599. Books 2 (18.00), 4 (15.50) and 8 (19.00) are priced between 15 and 20.
-- Book 10 is never borrowed. Fiction has books with different prices.
INSERT INTO book (book_id, title, price, publish_year, author_id, publisher_id, category_id) VALUES
(1,  'Palace Walk',                    12.50, 1956, 1, 1, 1),
(2,  'Children of the Alley',          18.00, 1959, 1, 1, 1),
(3,  'The Days',                        9.99, 1929, 2, 1, 2),
(4,  '1984',                           15.50, 1949, 3, 2, 1),
(5,  'Animal Farm',                    10.00, 1945, 3, 2, 1),
(6,  'Homage to Catalonia',            14.00, 1938, 3, 2, 2),
(7,  'One Hundred Years of Solitude',  22.00, 1967, 4, 3, 1),
(8,  'Love in the Time of Cholera',    19.00, 1985, 4, 3, 1),
(9,  'A Brief History of Time',        25.00, 1988, 6, 2, 3),
(10, 'The Universe in a Nutshell',     30.00, 2001, 6, 3, 3);

-- Member 5 (Laila) has no loans. Loans 5, 8 and 12 are not returned yet.
-- Member 1 has 5 loans, the average is 12 / 5 = 2.4.
INSERT INTO member (member_id, name, email, join_date) VALUES
(1, 'Sara',   'sara@mail.com',   '2026-01-10'),
(2, 'Omar',   'omar@mail.com',   '2026-02-15'),
(3, 'Mona',   'mona@mail.com',   '2026-03-20'),
(4, 'Youssef','youssef@mail.com','2026-05-05'),
(5, 'Laila',  'laila@mail.com',  '2026-06-01');

INSERT INTO loan (loan_id, book_id, member_id, loan_date, return_date) VALUES
(1,  1, 1, '2026-09-01', '2026-09-10'),
(2,  4, 1, '2026-09-05', '2026-09-20'),
(3,  7, 1, '2026-09-12', '2026-09-30'),
(4,  2, 1, '2026-10-01', '2026-10-15'),
(5,  4, 1, '2026-11-01', NULL),
(6,  1, 2, '2026-09-03', '2026-09-12'),
(7,  4, 2, '2026-10-02', '2026-10-16'),
(8,  5, 2, '2026-10-10', NULL),
(9,  3, 3, '2026-09-20', '2026-10-01'),
(10, 8, 3, '2026-10-05', '2026-10-20'),
(11, 9, 4, '2026-10-08', '2026-10-22'),
(12, 6, 4, '2026-11-03', NULL);

-- Reviews (10). Average of all ratings = 3.8.
-- Book 1: two reviews with different ratings (5 and 4). Books 6 and 10: no review.
-- Books 1, 4, 7, 8 have an average rating above 3.8.
INSERT INTO review (review_id, book_id, member_id, rating, review_date) VALUES
(1,  1, 1, 5, '2026-09-12'),
(2,  1, 2, 4, '2026-09-14'),
(3,  4, 1, 5, '2026-09-22'),
(4,  4, 2, 4, '2026-10-18'),
(5,  7, 1, 5, '2026-10-01'),
(6,  3, 3, 3, '2026-10-02'),
(7,  5, 2, 3, '2026-10-12'),
(8,  8, 3, 4, '2026-10-21'),
(9,  9, 4, 2, '2026-10-23'),
(10, 2, 1, 3, '2026-10-16');
