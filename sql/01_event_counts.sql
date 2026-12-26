-- Question: how many events and visitors are there for each event type?
SELECT
    event,
    COUNT(*)                                                        AS events,
    COUNT(DISTINCT visitor_id)                                      AS visitors,
    ROUND(100.0 * COUNT(*) / MAX(COUNT(*)) OVER (), 2)              AS events_per_100_views
FROM events
GROUP BY event
ORDER BY events DESC;
