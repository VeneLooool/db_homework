\set ON_ERROR_STOP on

\echo 'Удаляются схема variant_01 со всеми данными и роли variant_01_*'

BEGIN;

DROP SCHEMA IF EXISTS variant_01 CASCADE;

DO $$
DECLARE
    r text;
BEGIN
    FOREACH r IN ARRAY ARRAY['variant_01_admin', 'variant_01_writer', 'variant_01_reader',
                             'variant_01_owner', 'variant_01_rw', 'variant_01_ro']
    LOOP
        IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname = r) THEN
            EXECUTE format('DROP OWNED BY %I', r);
            EXECUTE format('DROP ROLE %I', r);
        END IF;
    END LOOP;
END;
$$;

GRANT CONNECT, TEMPORARY ON DATABASE course_db TO PUBLIC;

COMMIT;
