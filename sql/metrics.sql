-- DAU: active means at least one session_start during a UTC calendar day.
SELECT DATE(event_time AT TIME ZONE 'UTC') AS event_date,
       COUNT(DISTINCT user_id) AS dau
FROM events WHERE event_name = 'session_start'
GROUP BY 1 ORDER BY 1;

-- Rolling 7-day active users.
WITH calendar AS (
  SELECT generate_series((SELECT MIN(event_time)::date FROM events),
                         (SELECT MAX(event_time)::date FROM events),
                         INTERVAL '1 day')::date AS day
)
SELECT c.day, COUNT(DISTINCT e.user_id) AS wau
FROM calendar c
LEFT JOIN events e ON e.event_name = 'session_start'
 AND e.event_time >= c.day - INTERVAL '6 days'
 AND e.event_time < c.day + INTERVAL '1 day'
GROUP BY c.day ORDER BY c.day;

-- Meaningful-action activation within 7 days of signup.
SELECT COUNT(DISTINCT e.user_id)::numeric /
       NULLIF(COUNT(DISTINCT u.user_id), 0) AS activation_rate
FROM users u LEFT JOIN events e ON e.user_id = u.user_id
 AND e.event_name IN ('like', 'comment', 'share')
 AND e.event_time >= u.signup_date
 AND e.event_time < u.signup_date + INTERVAL '8 days';

-- Signup-week cohort retention by week since signup.
WITH cohorts AS (
  SELECT user_id, DATE_TRUNC('week', signup_date)::date AS cohort_week FROM users
), activity AS (
  SELECT DISTINCT c.user_id, c.cohort_week,
         FLOOR(EXTRACT(EPOCH FROM (DATE_TRUNC('week', e.event_time) - c.cohort_week)) / 604800)::int AS week_number
  FROM cohorts c JOIN events e ON e.user_id = c.user_id
  WHERE e.event_name = 'session_start'
)
SELECT cohort_week, week_number, COUNT(DISTINCT user_id) AS retained_users
FROM activity WHERE week_number >= 0
GROUP BY 1, 2 ORDER BY 1, 2;
