SET client_min_messages TO WARNING;
START TRANSACTION READ ONLY;

DO $$
DECLARE
    expected_counts CONSTANT jsonb := '{
        "teams": 4,
        "users": 6,
        "labels": 6,
        "tickets": 6,
        "ticket_labels": 8,
        "ticket_comments": 6,
        "ticket_events": 10
    }'::jsonb;
    table_name text;
    expected_count bigint;
    actual_count bigint;
    visible_ticket_count bigint;
BEGIN
    FOR table_name, expected_count IN
        SELECT key, value::bigint FROM jsonb_each_text(expected_counts)
    LOOP
        EXECUTE format('SELECT count(*) FROM %I', table_name) INTO actual_count;
        IF actual_count <> expected_count THEN
            RAISE EXCEPTION 'seed count for %: expected %, got %',
                table_name, expected_count, actual_count;
        END IF;
    END LOOP;

    SELECT count(*) INTO visible_ticket_count
    FROM tickets
    WHERE status NOT IN ('resolved', 'closed');
    IF visible_ticket_count <> 4 THEN
        RAISE EXCEPTION 'open diagnostic result: expected 4 tickets, got %', visible_ticket_count;
    END IF;

    IF (SELECT count(*) FROM tickets WHERE status IN ('resolved', 'closed')) <> 2 THEN
        RAISE EXCEPTION 'closed diagnostic exclusion: expected 2 tickets';
    END IF;

    IF EXISTS (
        SELECT 1
        FROM tickets ticket
        LEFT JOIN users creator ON creator.id = ticket.created_by_id
        LEFT JOIN teams team ON team.id = ticket.team_id
        WHERE creator.id IS NULL OR team.id IS NULL
    ) THEN
        RAISE EXCEPTION 'ticket foreign-key readback failed';
    END IF;

    IF EXISTS (
        SELECT 1
        FROM ticket_comments comment
        LEFT JOIN tickets ticket ON ticket.id = comment.ticket_id
        LEFT JOIN users author ON author.id = comment.author_id
        WHERE ticket.id IS NULL OR author.id IS NULL
    ) THEN
        RAISE EXCEPTION 'comment foreign-key readback failed';
    END IF;
END $$;

SELECT 'fresh synthetic ticket-system fixture verified' AS result;
COMMIT;
