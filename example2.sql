select 
	genre_id
	, g.name
	, count(*) as cnt
	, sum(r.rating) /count(r.rating) as avg_rating
-- 	,r.id
-- 	,r.rating
-- 	,r.book_id
-- 	,b.title
-- 	,b.genre_id
-- 	,g.name
from readings as r
join books as b on r.book_id = b.id
join genres as g on b.genre_id = g.id
GROUP BY genre_id;