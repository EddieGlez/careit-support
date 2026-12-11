USE careit_support;

-- Total number of support tickets

SELECT COUNT(*) AS total_tickets
FROM tickets;

-- Retrieve the first 10 tickets 
SELECT *
FROM tickets
ORDER BY ticket_id
LIMIT 10;

SELECT *
FROM tickets
ORDER BY ticket_id
LIMIT 2\G

SELECT *
FROM tickets
ORDER BY ticket_id
LIMIT 2\G

/*Identify applications with the most issues */
SELECT
    status,
    COUNT(*) AS total
FROM tickets
GROUP BY status
ORDER BY total DESC;

SELECT
    a.name AS application,
    COUNT(t.ticket_id) AS total_tickets
FROM applications a
LEFT JOIN tickets t
    ON a.application_id = t.application_id
GROUP BY a.application_id, a.name
ORDER BY total_tickets DESC;


/*Calculate average resolution time */
SELECT
    ROUND(
        AVG(
            TIMESTAMPDIFF(
                MINUTE,
                created_at,
                resolved_at
            )
        ) / 60.0,
        2
    ) AS average_resolution_hours
FROM tickets
WHERE resolved_at IS NOT NULL;
/* Calculate resolution rate */

SELECT
    COUNT(*) AS total_tickets,

    SUM(
        CASE
            WHEN status IN ('Resolved', 'Closed')
            THEN 1
            ELSE 0
        END
    ) AS completed_tickets,

    ROUND(
        100.0 * SUM(
            CASE
                WHEN status IN ('Resolved', 'Closed')
                THEN 1
                ELSE 0
            END
        ) / COUNT(*),
        2
    ) AS resolution_rate

FROM tickets;