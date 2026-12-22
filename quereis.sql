-- Query 1: JOIN posts with their authors

SELECT p.title, u.username
FROM posts p
JOIN users u ON u.id = p.author_id
ORDER BY p.id;


-- Query 2: Count comments for each post using GROUP BY

SELECT p.title, COUNT(c.id) AS comments
FROM posts p
LEFT JOIN comments c ON c.post_id = p.id
GROUP BY p.id
ORDER BY p.id;


-- Query 3: Top 2 authors by number of posts

SELECT u.username, COUNT(p.id) AS total
FROM users u
JOIN posts p ON p.author_id = u.id
GROUP BY u.id
ORDER BY total DESC, u.username
LIMIT 2;


-- Query 4: Find all posts with the Python tag

SELECT p.title
FROM posts p
JOIN post_tags pt ON pt.post_id = p.id
JOIN tags t ON t.id = pt.tag_id
WHERE t.name = 'python'
ORDER BY p.id;


-- Query 5: Get all posts with their comments
-- Avoid the N+1 problem using a single JOIN

SELECT p.id, p.title, c.id AS comment_id, c.body
FROM posts p
LEFT JOIN comments c ON c.post_id = p.id
ORDER BY p.id, c.id;