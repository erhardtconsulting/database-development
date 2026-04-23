-- Beispiel 1: offene Tickets mit Team und verantwortlicher Person
SELECT
    t.id,
    t.title,
    t.status,
    t.priority,
    team.name AS team_name,
    assignee.display_name AS assigned_to
FROM tickets t
JOIN teams team ON team.id = t.team_id
LEFT JOIN users assignee ON assignee.id = t.assigned_to_id
WHERE t.status NOT IN ('resolved', 'closed')
ORDER BY t.priority DESC, t.created_at;

-- Beispiel 2: Ticket-Anzahl pro Team und Status
SELECT
    team.name AS team_name,
    t.status,
    COUNT(*) AS ticket_count
FROM tickets t
JOIN teams team ON team.id = t.team_id
GROUP BY team.name, t.status
ORDER BY team.name, t.status;

-- Beispiel 3: Tickets mit mehreren Labels
SELECT
    t.id,
    t.title,
    COUNT(tl.label_id) AS label_count
FROM tickets t
JOIN ticket_labels tl ON tl.ticket_id = t.id
GROUP BY t.id, t.title
HAVING COUNT(tl.label_id) > 1;
