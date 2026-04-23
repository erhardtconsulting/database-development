INSERT INTO teams (name, description) VALUES
    ('Platform', 'Interne Infrastruktur, Deployment und Datenbanken'),
    ('Workplace', 'Arbeitsplätze, Geräte und Benutzerzugänge'),
    ('Applications', 'Fachanwendungen und Schnittstellen'),
    ('Security', 'Berechtigungen, Vorfälle und Richtlinien');

INSERT INTO users (email, display_name, role, team_id) VALUES
    ('anna.keller@example.test', 'Anna Keller', 'employee', 2),
    ('ben.mueller@example.test', 'Ben Mueller', 'employee', 3),
    ('claudia.meier@example.test', 'Claudia Meier', 'supporter', 1),
    ('david.studer@example.test', 'David Studer', 'supporter', 2),
    ('eva.baumann@example.test', 'Eva Baumann', 'supporter', 4),
    ('fabian.roth@example.test', 'Fabian Roth', 'admin', 1);

INSERT INTO labels (name, color) VALUES
    ('datenbank', '#3366CC'),
    ('zugriff', '#CC3366'),
    ('frontend', '#33AA66'),
    ('dringend', '#CC6633'),
    ('onboarding', '#666666');

INSERT INTO tickets (
    title,
    description,
    status,
    priority,
    created_by_id,
    assigned_to_id,
    team_id,
    created_at,
    updated_at,
    resolved_at
) VALUES
    (
        'Reporting-Abfrage ist langsam',
        'Das monatliche Support-Reporting dauert seit gestern deutlich laenger.',
        'in_progress',
        'high',
        2,
        3,
        1,
        now() - interval '8 days',
        now() - interval '2 hours',
        NULL
    ),
    (
        'Neuer Laptop kann nicht auf VPN zugreifen',
        'Nach dem Geraetewechsel funktioniert der VPN-Login nicht mehr.',
        'waiting',
        'medium',
        1,
        4,
        2,
        now() - interval '6 days',
        now() - interval '1 day',
        NULL
    ),
    (
        'Rolle fuer neue Applikation fehlt',
        'Im Testsystem fehlt eine Rolle fuer die neue Freigabe-App.',
        'open',
        'medium',
        2,
        NULL,
        3,
        now() - interval '3 days',
        now() - interval '3 days',
        NULL
    ),
    (
        'Passwort-Reset fuer externen Benutzer',
        'Ein externer Projektpartner braucht einen neuen Zugang.',
        'resolved',
        'low',
        1,
        5,
        4,
        now() - interval '12 days',
        now() - interval '10 days',
        now() - interval '10 days'
    ),
    (
        'Datenbankverbindung bricht sporadisch ab',
        'Die interne Ticket-API meldet gelegentlich Verbindungsfehler zur Datenbank.',
        'in_progress',
        'urgent',
        3,
        6,
        1,
        now() - interval '1 day',
        now() - interval '30 minutes',
        NULL
    ),
    (
        'Onboarding-Checkliste unvollstaendig',
        'Beim Eintritt neuer Mitarbeitender fehlen einzelne Systemberechtigungen.',
        'closed',
        'medium',
        4,
        4,
        2,
        now() - interval '20 days',
        now() - interval '18 days',
        now() - interval '18 days'
    );

INSERT INTO ticket_labels (ticket_id, label_id) VALUES
    (1, 1),
    (1, 4),
    (2, 2),
    (3, 3),
    (4, 2),
    (5, 1),
    (5, 4),
    (6, 5);

INSERT INTO ticket_comments (ticket_id, author_id, body, internal, created_at) VALUES
    (1, 2, 'Das Reporting haengt besonders bei der Team-Auswertung.', false, now() - interval '8 days'),
    (1, 3, 'Ich pruefe zuerst den Query-Plan und die Filterspalten.', true, now() - interval '7 days'),
    (2, 1, 'Der alte Laptop funktioniert noch, der neue nicht.', false, now() - interval '6 days'),
    (2, 4, 'VPN-Profil wurde neu ausgerollt, Rueckmeldung ausstehend.', true, now() - interval '1 day'),
    (5, 3, 'Fehler tritt unter Last haeufiger auf.', false, now() - interval '1 day'),
    (5, 6, 'Bitte Verbindungspool und Transaktionsdauer pruefen.', true, now() - interval '30 minutes');

INSERT INTO ticket_events (ticket_id, actor_id, event_type, old_value, new_value, created_at) VALUES
    (1, 2, 'created', NULL, 'open', now() - interval '8 days'),
    (1, 3, 'assigned', NULL, 'Claudia Meier', now() - interval '7 days'),
    (1, 3, 'status_changed', 'open', 'in_progress', now() - interval '7 days'),
    (2, 1, 'created', NULL, 'open', now() - interval '6 days'),
    (2, 4, 'status_changed', 'open', 'waiting', now() - interval '1 day'),
    (3, 2, 'created', NULL, 'open', now() - interval '3 days'),
    (4, 5, 'status_changed', 'open', 'resolved', now() - interval '10 days'),
    (5, 3, 'created', NULL, 'open', now() - interval '1 day'),
    (5, 6, 'priority_changed', 'high', 'urgent', now() - interval '2 hours'),
    (6, 4, 'closed', 'resolved', 'closed', now() - interval '18 days');
