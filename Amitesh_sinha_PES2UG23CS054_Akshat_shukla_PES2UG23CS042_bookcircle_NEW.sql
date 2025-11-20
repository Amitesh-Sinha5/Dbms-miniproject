-- Full BookCircle schema + sample data
-- Includes: members, clubs, events, categories, authors, books, tags,
-- book_authors, book_tags, borrows, reviews, wishlists, wishlist_books, transactions
-- Ready for MySQL 8.0+
CREATE DATABASE IF NOT EXISTS bookcircle_db;
USE bookcircle_db;

SET FOREIGN_KEY_CHECKS = 0;

DROP TABLE IF EXISTS transactions;
DROP TABLE IF EXISTS wishlist_books;
DROP TABLE IF EXISTS wishlists;
DROP TABLE IF EXISTS event_attendance;
DROP TABLE IF EXISTS club_events;
DROP TABLE IF EXISTS club_memberships;
DROP TABLE IF EXISTS clubs;
DROP TABLE IF EXISTS reviews;
DROP TABLE IF EXISTS borrows;
DROP TABLE IF EXISTS book_tags;
DROP TABLE IF EXISTS tags;
DROP TABLE IF EXISTS book_authors;
DROP TABLE IF EXISTS authors;
DROP TABLE IF EXISTS books;
DROP TABLE IF EXISTS categories;
DROP TABLE IF EXISTS members;

SET FOREIGN_KEY_CHECKS = 1;

-- Members
CREATE TABLE members (
  member_id INT AUTO_INCREMENT PRIMARY KEY,
  full_name VARCHAR(100) NOT NULL,
  email VARCHAR(150) NOT NULL UNIQUE,
  phone VARCHAR(20) UNIQUE,
  address VARCHAR(255),
  join_date DATE NOT NULL DEFAULT (CURRENT_DATE()),
  is_active TINYINT(1) NOT NULL DEFAULT 1,
  CHECK (is_active IN (0,1))
) ENGINE=InnoDB;

-- Clubs
CREATE TABLE clubs (
  club_id INT AUTO_INCREMENT PRIMARY KEY,
  club_name VARCHAR(100) NOT NULL UNIQUE,
  description TEXT,
  created_at DATE NOT NULL DEFAULT (CURRENT_DATE())
) ENGINE=InnoDB;

-- Club Memberships
CREATE TABLE club_memberships (
  club_id INT NOT NULL,
  member_id INT NOT NULL,
  role VARCHAR(50) DEFAULT 'member',
  joined_at DATE NOT NULL DEFAULT (CURRENT_DATE()),
  PRIMARY KEY (club_id, member_id),
  CONSTRAINT fk_club_mem_club FOREIGN KEY (club_id)
    REFERENCES clubs(club_id) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT fk_club_mem_member FOREIGN KEY (member_id)
    REFERENCES members(member_id) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB;

-- Club Events
CREATE TABLE club_events (
  event_id INT AUTO_INCREMENT PRIMARY KEY,
  club_id INT NOT NULL,
  title VARCHAR(150) NOT NULL,
  event_date DATE NOT NULL,
  location VARCHAR(120),
  description TEXT,
  CONSTRAINT fk_event_club FOREIGN KEY (club_id)
    REFERENCES clubs(club_id) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB;

-- Event Attendance
CREATE TABLE event_attendance (
  event_id INT NOT NULL,
  member_id INT NOT NULL,
  rsvp_status VARCHAR(20) DEFAULT 'interested',
  PRIMARY KEY (event_id, member_id),
  CONSTRAINT fk_att_event FOREIGN KEY (event_id)
    REFERENCES club_events(event_id) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT fk_att_member FOREIGN KEY (member_id)
    REFERENCES members(member_id) ON DELETE CASCADE ON UPDATE CASCADE,
  CHECK (rsvp_status IN ('going','interested','not_going'))
) ENGINE=InnoDB;

-- Categories (one category per book)
CREATE TABLE categories (
  category_id SMALLINT AUTO_INCREMENT PRIMARY KEY,
  category_name VARCHAR(60) NOT NULL UNIQUE
) ENGINE=InnoDB;

-- Authors
CREATE TABLE authors (
  author_id INT AUTO_INCREMENT PRIMARY KEY,
  author_name VARCHAR(120) NOT NULL,
  bio TEXT,
  CONSTRAINT uq_author_name UNIQUE (author_name(100))
) ENGINE=InnoDB;

-- Books
CREATE TABLE books (
  book_id INT AUTO_INCREMENT PRIMARY KEY,
  title VARCHAR(255) NOT NULL,
  isbn VARCHAR(20) UNIQUE,
  publisher VARCHAR(120),
  publish_year INT,  -- changed from YEAR to INT
  category_id SMALLINT,
  total_copies INT NOT NULL DEFAULT 1,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_books_category FOREIGN KEY (category_id)
    REFERENCES categories(category_id) ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB;


-- Book Authors (many-to-many)
CREATE TABLE book_authors (
  book_id INT NOT NULL,
  author_id INT NOT NULL,
  contribution VARCHAR(80) DEFAULT 'author',
  PRIMARY KEY (book_id, author_id),
  CONSTRAINT fk_ba_book FOREIGN KEY (book_id)
    REFERENCES books(book_id) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT fk_ba_author FOREIGN KEY (author_id)
    REFERENCES authors(author_id) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB;

-- Tags (flexible labels)
CREATE TABLE tags (
  tag_id INT AUTO_INCREMENT PRIMARY KEY,
  tag_name VARCHAR(50) NOT NULL UNIQUE
) ENGINE=InnoDB;

-- Book Tags (many-to-many)
CREATE TABLE book_tags (
  book_id INT NOT NULL,
  tag_id INT NOT NULL,
  PRIMARY KEY (book_id, tag_id),
  CONSTRAINT fk_bt_book FOREIGN KEY (book_id)
    REFERENCES books(book_id) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT fk_bt_tag FOREIGN KEY (tag_id)
    REFERENCES tags(tag_id) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB;

-- Borrows (lending events)
CREATE TABLE borrows (
  borrow_id INT AUTO_INCREMENT PRIMARY KEY,
  book_id INT NOT NULL,
  lender_id INT,
  borrower_id INT,
  borrow_date DATE NOT NULL DEFAULT (CURRENT_DATE()),
  due_date DATE,
  return_date DATE,
  status VARCHAR(20) NOT NULL DEFAULT 'borrowed',
  CONSTRAINT fk_bor_book FOREIGN KEY (book_id)
    REFERENCES books(book_id) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT fk_bor_lender FOREIGN KEY (lender_id)
    REFERENCES members(member_id) ON DELETE SET NULL ON UPDATE CASCADE,
  CONSTRAINT fk_bor_borrower FOREIGN KEY (borrower_id)
    REFERENCES members(member_id) ON DELETE SET NULL ON UPDATE CASCADE,
  CHECK (status IN ('borrowed','returned','overdue','cancelled'))
) ENGINE=InnoDB;

-- Reviews & Ratings
CREATE TABLE reviews (
  review_id INT AUTO_INCREMENT PRIMARY KEY,
  book_id INT NOT NULL,
  member_id INT NOT NULL,
  rating TINYINT NOT NULL,
  review_text TEXT,
  review_date DATE NOT NULL DEFAULT (CURRENT_DATE()),
  CONSTRAINT fk_rev_book FOREIGN KEY (book_id)
    REFERENCES books(book_id) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT fk_rev_member FOREIGN KEY (member_id)
    REFERENCES members(member_id) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT chk_rating CHECK (rating BETWEEN 1 AND 5),
  CONSTRAINT uq_member_book_review UNIQUE (book_id, member_id)
) ENGINE=InnoDB;

-- Wishlists
CREATE TABLE wishlists (
  wishlist_id INT AUTO_INCREMENT PRIMARY KEY,
  member_id INT NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_wishlist_member FOREIGN KEY (member_id)
    REFERENCES members(member_id) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB;

CREATE TABLE wishlist_books (
  wishlist_id INT NOT NULL,
  book_id INT NOT NULL,
  added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (wishlist_id, book_id),
  CONSTRAINT fk_wb_wishlist FOREIGN KEY (wishlist_id)
    REFERENCES wishlists(wishlist_id) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT fk_wb_book FOREIGN KEY (book_id)
    REFERENCES books(book_id) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB;

-- Transactions (fines / fees / payments)
CREATE TABLE transactions (
  transaction_id INT AUTO_INCREMENT PRIMARY KEY,
  borrow_id INT NOT NULL,
  transaction_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  amount DECIMAL(8,2) NOT NULL DEFAULT 0.00,
  transaction_type VARCHAR(30) NOT NULL, -- e.g. 'borrow_fee','late_fine','membership_fee'
  payment_method VARCHAR(30) DEFAULT 'cash',
  status VARCHAR(20) NOT NULL DEFAULT 'completed',
  CONSTRAINT fk_txn_borrow FOREIGN KEY (borrow_id)
    REFERENCES borrows(borrow_id) ON DELETE CASCADE ON UPDATE CASCADE,
  CHECK (status IN ('pending','completed','failed'))
) ENGINE=InnoDB;

-- -------------------------------
-- Sample data: members (12 rows)
-- -------------------------------
INSERT INTO members (full_name, email, phone, address, join_date) VALUES
('Amitesh Sinha','amitesh.sinha@example.com','+91-9988776655','Bengaluru, India','2024-07-12'),
('Akshat Shukla','akshat.shukla@example.com','+91-9876543210','Mysuru, India','2024-08-05'),
('Priya Mehta','priya.mehta@example.com','+91-9123456789','Hyderabad, India','2023-11-20'),
('Rohit Verma','rohit.verma@example.com','+91-9012345678','New Delhi, India','2024-01-15'),
('Sara Khan','sara.khan@example.com','+91-9023456781','Pune, India','2024-03-02'),
('Neha Sharma','neha.sharma@example.com','+91-9345678901','Chennai, India','2023-05-19'),
('Vikram Patel','vikram.patel@example.com','+91-9234567890','Ahmedabad, India','2023-12-11'),
('Ananya Rao','ananya.rao@example.com','+91-9456123789','Bengaluru, India','2024-02-10'),
('Karan Malhotra','karan.malhotra@example.com','+91-9785612345','Mumbai, India','2023-09-17'),
('Meera Iyer','meera.iyer@example.com','+91-9456723456','Kolkata, India','2024-04-04'),
('Siddharth Roy','siddharth.roy@example.com','+91-9011223344','Noida, India','2023-06-21'),
('Isha Gupta','isha.gupta@example.com','+91-9122334455','Jaipur, India','2024-05-12');

-- -------------------------------
-- Categories (10 rows)
-- -------------------------------
INSERT INTO categories (category_name) VALUES
('Fiction'),('Non-Fiction'),('Science Fiction'),('Self-Help'),('Mystery'),
('Biography'),('Romance'),('Fantasy'),('Thriller'),('Poetry');
SELECT * FROM categories;
-- -- -------------------------------
-- -- Authors (12 rows)
-- -- -------------------------------
INSERT INTO authors (author_name, bio) VALUES
('George Orwell','English novelist and critic'),
('Agatha Christie','Detective novelist'),
('Isaac Asimov','Science fiction writer and professor'),
('Rupi Kaur','Poet and illustrator'),
('J.K. Rowling','Author of the Harry Potter series'),
('Paulo Coelho','Brazilian novelist and lyricist'),
('Stephen King','Horror and suspense author'),
('Chetan Bhagat','Indian author of contemporary fiction'),
('Arundhati Roy','Indian author'),
('Jane Austen','English novelist'),
('Mark Twain','American writer'),
('Harper Lee','Author of To Kill a Mockingbird');

-- -- -------------------------------
-- -- Books (12 rows)
-- -- (IDs will be 1..12 in this insertion order)
-- -- -------------------------------
INSERT INTO books (title, isbn, publisher, publish_year, category_id, total_copies) VALUES
('1984','9780451524935','Secker & Warburg',1949,1,4),
('Murder on the Orient Express','9780007119318','Collins Crime Club',1934,5,3),
('Foundation','9780553293357','Gnome Press',1951,3,5),
('The Subtle Art of Not Giving a F*ck','9780062457714','Harper',2016,4,3),
('The Alchemist','9780061122415','HarperOne',1988,1,6),
('Harry Potter and the Philosopher''s Stone','9780747532699','Bloomsbury',1997,8,8),
('It','9781501142970','Viking Press',1986,9,3),
('Half Girlfriend','9788129135728','Rupa Publications',2014,7,4),
('The God of Small Things','9780679457312','IndiaInk',1997,1,3),
('Pride and Prejudice','9780141199078','T. Egerton',1813,7,5),
('Adventures of Huckleberry Finn','9780486280615','Chatto & Windus',1884,1,2),
('To Kill a Mockingbird','9780061120084','J. B. Lippincott & Co.',1960,1,4);
SELECT * FROM books;
-- -- -------------------------------
-- -- Book <-> Author links
-- -- -------------------------------
-- -- mapping books 1..12 to appropriate authors
INSERT INTO book_authors (book_id, author_id) VALUES
(1,1),  -- 1984 -> George Orwell
(2,2),  -- Murder... -> Agatha Christie
(3,3),  -- Foundation -> Isaac Asimov
(4,4),  -- Subtle Art -> Rupi Kaur (demo)
(5,6),  -- The Alchemist -> Paulo Coelho
(6,5),  -- HP Stone -> J.K. Rowling
(7,7),  -- It -> Stephen King
(8,8),  -- Half Girlfriend -> Chetan Bhagat
(9,9),  -- The God of Small Things -> Arundhati Roy
(10,10), -- Pride and Prejudice -> Jane Austen
(11,11), -- Huckleberry Finn -> Mark Twain
(12,12); -- To Kill a Mockingbird -> Harper Lee
SELECT * FROM book_authors;

-- -- -------------------------------
-- -- Tags (12 rows)
-- -- -------------------------------
INSERT INTO tags (tag_name) VALUES
('Classic'),('Bestseller'),('Young Adult'),('Philosophy'),('Motivational'),
('Detective'),('Fantasy'),('Thriller'),('Romance'),('Award-Winning'),
('Coming-of-Age'),('Social Issues');
SELECT * FROM tags;
-- -- -------------------------------
-- -- Book Tags (many-to-many)
-- -- -------------------------------
INSERT INTO book_tags (book_id, tag_id) VALUES
(1,1),(1,4),           -- 1984: Classic, Philosophy
(2,6),(2,2),           -- Murder...: Detective, Bestseller
(3,2),(3,7),           -- Foundation: Bestseller, Fantasy-ish (sci-fi)
(4,5),(4,2),           -- Subtle Art: Motivational, Bestseller
(5,2),(5,9),(5,10),    -- The Alchemist: Bestseller, Romance (fable-ish), Award-Winning
(6,3),(6,7),(6,2),     -- HP: Young Adult, Fantasy, Bestseller
(7,8),(7,1),           -- It: Thriller, Classic
(8,11),(8,2),          -- Half Girlfriend: Coming-of-Age, Bestseller
(9,10),(9,1),(9,12),   -- God of Small Things: Award-Winning, Classic, Social Issues
(10,1),(10,9),         -- Pride and Prejudice: Classic, Romance
(11,1),(11,11),        -- Huck Finn: Classic, Coming-of-Age
(12,10),(12,1);        -- To Kill a Mockingbird: Award-Winning, Classic
SELECT * FROM book_tags;
-- -- -------------------------------
-- -- Clubs (4 rows)
-- -- -------------------------------
INSERT INTO clubs (club_name, description, created_at) VALUES
('Sci-Fi Readers','Club for science fiction lovers','2024-01-01'),
('Mystery Lovers','Club for detective & mystery novels','2024-02-01'),
('Self-Help Circle','Discusses motivational/self-help books','2024-03-01'),
('Classic Corner','Discusses classic literature','2024-04-01');
SELECT * FROM clubs;
-- -- -------------------------------
-- -- Club Memberships (several rows)
-- -- -------------------------------
INSERT INTO club_memberships (club_id, member_id, role, joined_at) VALUES
(1,1,'admin','2024-01-05'),
(1,3,'member','2024-01-10'),
(1,7,'member','2024-02-02'),
(2,2,'admin','2024-02-10'),
(2,4,'member','2024-02-15'),
(2,6,'member','2024-03-01'),
(3,5,'admin','2024-03-05'),
(3,8,'member','2024-03-10'),
(3,9,'member','2024-03-12'),
(4,10,'admin','2024-04-05'),
(4,11,'member','2024-04-10'),
(4,12,'member','2024-04-12');
SELECT * FROM club_memberships;
-- -- -------------------------------
-- -- Club Events (6 rows)
-- -- -------------------------------
INSERT INTO club_events (club_id, title, event_date, location, description) VALUES
(1,'Asimov Night','2024-07-15','Bengaluru','Discussion on Asimov''s Foundation and robots'),
(1,'Sci-Fi Roundtable','2024-10-12','Bengaluru','Short presentations by members'),
(2,'Agatha Christie Reading','2024-08-10','Mysuru','Murder mystery reading circle'),
(3,'Motivation Meetup','2024-09-05','Ahmedabad','Discussing top self-help books'),
(4,'Austen Afternoon','2024-11-02','Kolkata','Pride and Prejudice discussion'),
(4,'Classics Marathon','2024-12-20','Delhi','Week-long classics reading schedule');
SELECT * FROM club_events;
-- -- -------------------------------
-- -- Event Attendance (many rows)
-- -- -------------------------------
INSERT INTO event_attendance (event_id, member_id, rsvp_status) VALUES
(1,1,'going'),(1,3,'going'),(1,7,'interested'),
(2,1,'interested'),(2,7,'going'),(2,3,'going'),
(3,2,'going'),(3,4,'going'),(3,6,'interested'),
(4,5,'going'),(4,8,'going'),(4,9,'interested'),
(5,10,'going'),(5,11,'interested'),(5,12,'going'),
(6,10,'going'),(6,11,'going'),(6,12,'interested');
SELECT * FROM event_attendance;
-- -- -------------------------------
-- -- Borrows (15 rows) - lending events
-- -- -------------------------------
INSERT INTO borrows (book_id, lender_id, borrower_id, borrow_date, due_date, return_date, status) VALUES
(1,1,3,'2024-09-01','2024-09-21','2024-09-20','returned'),
(1,2,4,'2024-11-12','2024-12-03',NULL,'borrowed'),
(2,3,1,'2024-10-05','2024-10-26','2024-10-25','returned'),
(3,5,2,'2024-12-01','2024-12-21',NULL,'borrowed'),
(5,4,1,'2024-08-15','2024-09-05','2024-09-01','returned'),
(5,2,3,'2024-09-10','2024-09-30','2024-09-28','returned'),
(6,6,7,'2024-10-15','2024-11-05','2024-11-02','returned'),
(7,7,8,'2024-12-12','2025-01-02',NULL,'borrowed'),
(8,8,9,'2024-07-01','2024-07-21','2024-07-20','returned'),
(9,9,10,'2024-09-25','2024-10-15','2024-10-10','returned'),
(10,10,1,'2024-11-05','2024-11-25',NULL,'borrowed'),
(11,11,12,'2024-06-10','2024-07-01','2024-06-30','returned'),
(12,12,11,'2024-08-20','2024-09-10','2024-09-05','returned'),
(3,1,5,'2025-01-05','2025-01-25',NULL,'borrowed'),
(4,5,2,'2024-10-20','2024-11-10','2024-11-08','returned');
SELECT * FROM borrows;
-- -- -------------------------------
-- -- Reviews (15+ rows)
-- -- -------------------------------
INSERT INTO reviews (book_id, member_id, rating, review_text, review_date) VALUES
(1,3,5,'A chilling classic — must read.','2024-09-21'),
(1,4,4,'Very thought-provoking.','2024-11-20'),
(1,11,5,'Timeless and important.','2024-06-30'),
(2,1,5,'Classic whodunit with surprises.','2024-10-26'),
(2,6,4,'Great pacing and twists.','2024-11-02'),
(3,2,4,'Great world-building.','2024-12-05'),
(3,7,5,'Loved the history of galactic empire.','2024-10-10'),
(4,5,3,'Practical but blunt.','2024-07-10'),
(4,9,4,'Good life lessons, short chapters.','2024-09-12'),
(5,1,5,'Inspiring and beautifully written.','2024-09-01'),
(5,3,4,'Lovely fable about following your dream.','2024-09-28'),
(6,6,5,'Magical and imaginative.', '2024-10-20'),
(7,7,4,'Creepy and thrilling.','2024-12-15'),
(9,9,5,'Beautiful and thought-provoking.','2024-09-30'),
(10,10,4,'A timeless romance classic.','2024-11-15'),
(11,11,4,'Adventurous and funny.','2024-06-30'),
(12,12,5,'Powerful and moving.','2024-09-05');
SELECT * FROM reviews;
-- -- -------------------------------
-- -- Wishlists & Wishlist Books
-- -- -------------------------------
INSERT INTO wishlists (member_id) VALUES
(1),(2),(3),(4),(5);
SELECT * FROM wishlists;
INSERT INTO wishlist_books (wishlist_id, book_id, added_at) VALUES
(1,3,'2024-09-01 10:00:00'),(1,6,'2024-09-01 10:05:00'),(1,5,'2024-09-01 10:10:00'),
(2,8,'2024-10-01 09:00:00'),(2,2,'2024-10-02 09:10:00'),
(3,1,'2024-11-01 11:00:00'),(3,10,'2024-11-01 11:05:00'),
(4,12,'2024-08-20 12:00:00'),(4,11,'2024-08-20 12:10:00'),
(5,9,'2024-07-15 08:00:00');
SELECT * FROM wishlist_books;
-- -- -------------------------------
-- -- Transactions (linked to borrows)
-- -- Note: these reference borrow_id values created above (1..15) in order.
-- -- -------------------------------
INSERT INTO transactions (borrow_id, amount, transaction_type, payment_method, status) VALUES
(1, 25.00, 'borrow_fee', 'UPI', 'completed'),
(2, 0.00, 'deposit', 'card', 'completed'),
(3, 0.00, 'borrow_fee', 'cash', 'completed'),
(4, 10.00, 'late_fine', 'UPI', 'completed'),
(5, 25.00, 'borrow_fee', 'UPI', 'completed'),
(6, 0.00, 'borrow_fee', 'cash', 'completed'),
(7, 25.00, 'borrow_fee', 'card', 'completed'),
(8, 0.00, 'borrow_fee', 'UPI', 'pending'),
(9, 5.00, 'late_fine', 'cash', 'completed'),
(10, 25.00, 'borrow_fee', 'UPI', 'completed'),
(11, 25.00, 'borrow_fee', 'card', 'completed'),
(12, 0.00, 'borrow_fee', 'cash', 'completed'),
(13, 0.00, 'borrow_fee', 'UPI', 'completed'),
(14, 20.00, 'late_fine', 'card', 'completed'),
(15, 25.00, 'borrow_fee', 'UPI', 'completed');
SELECT * FROM transactions;
-- -- -------------------------------
-- -- Helpful queries for screenshots / evaluation
-- -- -------------------------------

-- -- Query 1: Top 5 most borrowed books with average rating
SELECT 
  b.book_id,
  b.title,
  COALESCE(c.category_name,'Unknown') AS category,
  COUNT(br.borrow_id) AS borrow_count,
  ROUND(AVG(rv.rating),2) AS avg_rating,
  COUNT(DISTINCT rv.member_id) AS rating_count
FROM books b
LEFT JOIN borrows br ON b.book_id = br.book_id
LEFT JOIN reviews rv ON b.book_id = rv.book_id
LEFT JOIN categories c ON b.category_id = c.category_id
GROUP BY b.book_id, b.title, c.category_name
ORDER BY borrow_count DESC, avg_rating DESC
LIMIT 5;
-- -- Query 2: Books with categories and tags
SELECT
  b.book_id,
  b.title,
  COALESCE(c.category_name,'Unknown') AS category,
  GROUP_CONCAT(DISTINCT t.tag_name ORDER BY t.tag_name SEPARATOR ', ') AS tags
FROM books b
LEFT JOIN categories c ON b.category_id = c.category_id
LEFT JOIN book_tags bt ON b.book_id = bt.book_id
LEFT JOIN tags t ON bt.tag_id = t.tag_id
GROUP BY b.book_id, b.title, c.category_name
ORDER BY b.book_id;

-- -- Query 3: Upcoming club events with attendee count (only 'going' counted)
SELECT
  e.event_id,
  e.title,
  e.event_date,
  cl.club_name,
  COUNT(a.member_id) AS attendees_going
FROM club_events e
JOIN clubs cl ON e.club_id = cl.club_id
LEFT JOIN event_attendance a ON e.event_id = a.event_id AND a.rsvp_status = 'going'
GROUP BY e.event_id, e.title, e.event_date, cl.club_name
ORDER BY e.event_date ASC;

-- -- Query 4: Member wishlists (list books saved by each member)
SELECT
  m.member_id,
  m.full_name,
  GROUP_CONCAT(DISTINCT b.title ORDER BY b.title SEPARATOR ', ') AS wishlist_books
FROM wishlists w
JOIN members m ON w.member_id = m.member_id
LEFT JOIN wishlist_books wb ON w.wishlist_id = wb.wishlist_id
LEFT JOIN books b ON wb.book_id = b.book_id
GROUP BY m.member_id, m.full_name
ORDER BY m.member_id;

-- -- Query 5: Transactions summary (list)
SELECT
  t.transaction_id,
  t.transaction_date,
  t.amount,
  t.transaction_type,
  t.payment_method,
  t.status,
  br.borrow_id,
  b.title AS book_title,
  br.borrower_id
FROM transactions t
JOIN borrows br ON t.borrow_id = br.borrow_id
JOIN books b ON br.book_id = b.book_id
ORDER BY t.transaction_date DESC
LIMIT 50;

-- -- Query 6: Monthly total of transaction amounts (fees/fines) - example aggregation
SELECT
  DATE_FORMAT(transaction_date, '%Y-%m') AS month,
  COUNT(*) AS total_transactions,
  ROUND(SUM(amount),2) AS total_amount_collected
FROM transactions
WHERE status = 'completed'
GROUP BY DATE_FORMAT(transaction_date, '%Y-%m')
ORDER BY month DESC;

-- -- End of script
/*****************************************************************************************
 REVIEW-3 : FUNCTIONS • PROCEDURES • TRIGGERS
 Project : BOOKCIRCLE  (PES2UG23CS054 – Amitesh Sinha  |  PES2UG23CS042 – Akshat Shukla)
 DBMS : MySQL 8.0+
 ------------------------------------------------------------------------------------------
 This script extends Review-2 (tables + sample data) with application logic for automation,
 validation and analytics.
*****************************************************************************************/

USE bookcircle_db;

-- ======================================================================================
-- 1️ FUNCTION : fn_avg_rating(book_id)
-- Purpose : Calculates the average rating for a specific book based on reviews table.
-- Returns : DECIMAL(4,2) average value. Returns 0 if no reviews.
-- ======================================================================================

DELIMITER $$
CREATE FUNCTION fn_avg_rating(p_book_id INT)
RETURNS DECIMAL(4,2)
DETERMINISTIC
BEGIN
  DECLARE v_avg DECIMAL(4,2);
  SELECT ROUND(AVG(rating),2) INTO v_avg
  FROM reviews
  WHERE book_id = p_book_id;
  RETURN IFNULL(v_avg,0);
END$$
DELIMITER ;

-- Test :
-- SELECT fn_avg_rating(1);


-- ======================================================================================
-- 2️ FUNCTION : fn_due_status(borrow_id)
-- Purpose : Determines the current borrow status dynamically
-- Returns : 'borrowed', 'returned', 'returned_late', or 'overdue'
-- ======================================================================================

DELIMITER $$
CREATE FUNCTION fn_due_status(p_borrow_id INT)
RETURNS VARCHAR(20)
DETERMINISTIC
BEGIN
  DECLARE v_due DATE;
  DECLARE v_return DATE;
  DECLARE result VARCHAR(20);

  SELECT due_date, return_date INTO v_due, v_return
  FROM borrows WHERE borrow_id = p_borrow_id;

  IF v_return IS NULL AND v_due < CURDATE() THEN
      SET result = 'overdue';
  ELSEIF v_return IS NOT NULL AND v_return > v_due THEN
      SET result = 'returned_late';
  ELSEIF v_return IS NOT NULL THEN
      SET result = 'returned';
  ELSE
      SET result = 'borrowed';
  END IF;

  RETURN result;
END$$
DELIMITER ;

-- Test :
-- SELECT borrow_id, fn_due_status(borrow_id) FROM borrows;


-- ======================================================================================
-- 3️ FUNCTION : fn_late_fine(days_overdue)
-- Purpose : Computes the fine amount given number of overdue days
-- Policy   : ₹5 per day of delay
-- ======================================================================================

DELIMITER $$
CREATE FUNCTION fn_late_fine(p_days INT)
RETURNS DECIMAL(8,2)
DETERMINISTIC
BEGIN
  RETURN IF(p_days > 0, p_days * 5.00, 0.00);
END$$
DELIMITER ;

-- Test :
-- SELECT fn_late_fine(3);   --> 15.00


-- ======================================================================================
-- 4️ PROCEDURE : sp_borrow_book
-- Purpose : Creates a borrow record safely, ensuring book copies are available.
-- Parameters :
--   p_book_id     → Book to borrow
--   p_lender_id   → Member lending the book
--   p_borrower_id → Member borrowing
--   p_due_date    → Expected return date
-- ======================================================================================

DELIMITER $$
CREATE PROCEDURE sp_borrow_book (
  IN p_book_id INT,
  IN p_lender_id INT,
  IN p_borrower_id INT,
  IN p_due_date DATE
)
BEGIN
  DECLARE v_available INT;
  DECLARE v_borrowed  INT;

  -- Get total copies and currently borrowed copies
  SELECT total_copies INTO v_available FROM books WHERE book_id = p_book_id;
  SELECT COUNT(*) INTO v_borrowed FROM borrows
   WHERE book_id = p_book_id AND status IN ('borrowed','overdue');

  -- Validation : no more copies available
  IF v_borrowed >= v_available THEN
      SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'No copies available for borrowing';
  ELSE
      INSERT INTO borrows (book_id, lender_id, borrower_id, borrow_date, due_date, status)
      VALUES (p_book_id, p_lender_id, p_borrower_id, CURDATE(), p_due_date, 'borrowed');
  END IF;
END$$
DELIMITER ;

-- Test :
-- CALL sp_borrow_book(1,1,2,'2025-11-15');


-- ======================================================================================
-- 5️ PROCEDURE : sp_return_book
-- Purpose : Marks a borrow as returned, updates its status, and automatically inserts
--           a fine record in transactions if the book is returned late.
-- ======================================================================================

DELIMITER $$
CREATE PROCEDURE sp_return_book (
  IN p_borrow_id INT
)
BEGIN
  DECLARE v_due  DATE;
  DECLARE v_days INT;
  DECLARE v_fine DECIMAL(8,2);

  -- Fetch due date
  SELECT due_date INTO v_due FROM borrows WHERE borrow_id = p_borrow_id;

  -- Calculate days of delay and fine amount
  SET v_days = DATEDIFF(CURDATE(), v_due);
  SET v_fine = fn_late_fine(v_days);

  -- Update borrow record with return info
  UPDATE borrows
     SET return_date = CURDATE(),
         status = IF(v_days > 0,'overdue','returned')
   WHERE borrow_id = p_borrow_id;

  -- If fine applicable, log transaction automatically
  IF v_fine > 0 THEN
     INSERT INTO transactions (borrow_id, amount, transaction_type, payment_method, status)
     VALUES (p_borrow_id, v_fine, 'late_fine', 'UPI', 'completed');
  END IF;
END$$
DELIMITER ;

-- Test :
-- CALL sp_return_book(4);
-- SELECT * FROM transactions ORDER BY transaction_id DESC LIMIT 1;


-- ======================================================================================
-- 6️ TRIGGER : trg_update_avg_rating
-- Purpose : Recalculate and display average rating whenever a review is added or changed.
-- Implementation Note : For demonstration, uses AFTER INSERT trigger.
-- ======================================================================================

DELIMITER $$
CREATE TRIGGER trg_update_avg_rating
AFTER INSERT ON reviews
FOR EACH ROW
BEGIN
  -- Logically recompute and display average rating (can store in separate summary table)
  SELECT CONCAT('Average rating for book_id ',
                NEW.book_id, ' = ', fn_avg_rating(NEW.book_id)) AS info;
END$$
DELIMITER ;

-- Test :
-- INSERT INTO reviews (book_id, member_id, rating, review_text)
-- VALUES (5,9,5,'Fantastic read!');
-- Observe console output message.


-- ======================================================================================
-- 7️TRIGGER : trg_prevent_duplicate_membership
-- Purpose : Prevents the same member from joining the same club more than once.
-- ======================================================================================

DELIMITER $$
CREATE TRIGGER trg_prevent_duplicate_membership
BEFORE INSERT ON club_memberships
FOR EACH ROW
BEGIN
  IF (SELECT COUNT(*) FROM club_memberships
        WHERE club_id = NEW.club_id AND member_id = NEW.member_id) > 0 THEN
     SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Member already exists in this club';
  END IF;
END$$
DELIMITER ;

-- Test :
-- INSERT INTO club_memberships (club_id, member_id, role)
-- VALUES (1,1,'member');  -- should throw error


-- ======================================================================================
-- 8️TRIGGER : trg_auto_late_fine
-- Purpose : Whenever a borrow’s status changes to 'overdue', automatically create
--           a pending transaction record for fine payment.
-- ======================================================================================

DELIMITER $$
CREATE TRIGGER trg_auto_late_fine
AFTER UPDATE ON borrows
FOR EACH ROW
BEGIN
  DECLARE v_days INT;
  DECLARE v_fine DECIMAL(8,2);

  -- Check if status just turned to 'overdue'
  IF NEW.status = 'overdue' AND OLD.status <> 'overdue' THEN
      SET v_days = DATEDIFF(CURDATE(), NEW.due_date);
      SET v_fine = fn_late_fine(v_days);

      IF v_fine > 0 THEN
         INSERT INTO transactions (borrow_id, amount, transaction_type, payment_method, status)
         VALUES (NEW.borrow_id, v_fine, 'late_fine', 'cash', 'pending');
      END IF;
  END IF;
END$$
DELIMITER ;

-- Test :
-- UPDATE borrows SET status='overdue' WHERE borrow_id=2;
-- SELECT * FROM transactions ORDER BY transaction_id DESC LIMIT 1;


-- ======================================================================================
-- END OF REVIEW-3 SCRIPT
-- Summary :
--   Functions  → fn_avg_rating, fn_due_status, fn_late_fine
--   Procedures → sp_borrow_book, sp_return_book
--   Triggers   → trg_update_avg_rating, trg_prevent_duplicate_membership, trg_auto_late_fine
-- ======================================================================================
CALL sp_borrow_book(1,1,2,'2025-11-15');
SELECT * FROM borrows ORDER BY borrow_id DESC LIMIT 1;

