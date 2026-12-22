\set ON_ERROR_STOP on

BEGIN;

CREATE ROLE variant_01_owner NOLOGIN;
CREATE ROLE variant_01_rw    NOLOGIN;
CREATE ROLE variant_01_ro    NOLOGIN;

CREATE USER variant_01_admin
    WITH PASSWORD 'Owner_Example_2026'
    IN ROLE variant_01_owner;
CREATE USER variant_01_writer
    WITH PASSWORD 'Writer_Example_2026'
    IN ROLE variant_01_rw;
CREATE USER variant_01_reader
    WITH PASSWORD 'Reader_Example_2026'
    IN ROLE variant_01_ro;

REVOKE ALL ON DATABASE course_db FROM PUBLIC;
GRANT CONNECT ON DATABASE course_db TO variant_01_owner, variant_01_rw, variant_01_ro;

ALTER SCHEMA variant_01 OWNER TO variant_01_owner;
REVOKE ALL ON SCHEMA variant_01 FROM PUBLIC;
GRANT USAGE ON SCHEMA variant_01 TO variant_01_rw, variant_01_ro;

DO $$
DECLARE
    obj record;
BEGIN
    FOR obj IN
        SELECT c.relname, c.relkind
        FROM pg_class AS c
        JOIN pg_namespace AS n ON n.oid = c.relnamespace
        WHERE n.nspname = 'variant_01'
          AND c.relkind IN ('r', 'v', 'm', 'p')
    LOOP
        EXECUTE format(
            'ALTER %s variant_01.%I OWNER TO variant_01_owner',
            CASE obj.relkind
                WHEN 'v' THEN 'VIEW'
                WHEN 'm' THEN 'MATERIALIZED VIEW'
                ELSE 'TABLE'
            END,
            obj.relname);
    END LOOP;

    FOR obj IN
        SELECT p.oid::regprocedure AS signature
        FROM pg_proc AS p
        JOIN pg_namespace AS n ON n.oid = p.pronamespace
        WHERE n.nspname = 'variant_01'
    LOOP
        EXECUTE format('ALTER ROUTINE %s OWNER TO variant_01_owner', obj.signature);
    END LOOP;
END;
$$;

REVOKE ALL ON ALL TABLES IN SCHEMA variant_01 FROM PUBLIC;
REVOKE ALL ON ALL SEQUENCES IN SCHEMA variant_01 FROM PUBLIC;
REVOKE ALL ON ALL FUNCTIONS IN SCHEMA variant_01 FROM PUBLIC;

GRANT SELECT, INSERT, UPDATE, DELETE
    ON ALL TABLES IN SCHEMA variant_01 TO variant_01_rw;
GRANT SELECT
    ON ALL TABLES IN SCHEMA variant_01 TO variant_01_ro;

GRANT USAGE, SELECT
    ON ALL SEQUENCES IN SCHEMA variant_01 TO variant_01_rw;
GRANT SELECT
    ON ALL SEQUENCES IN SCHEMA variant_01 TO variant_01_ro;

GRANT EXECUTE
    ON ALL FUNCTIONS IN SCHEMA variant_01 TO variant_01_rw;

ALTER DEFAULT PRIVILEGES FOR ROLE variant_01_owner IN SCHEMA variant_01
    GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO variant_01_rw;
ALTER DEFAULT PRIVILEGES FOR ROLE variant_01_owner IN SCHEMA variant_01
    GRANT SELECT ON TABLES TO variant_01_ro;
ALTER DEFAULT PRIVILEGES FOR ROLE variant_01_owner IN SCHEMA variant_01
    GRANT USAGE, SELECT ON SEQUENCES TO variant_01_rw;
ALTER DEFAULT PRIVILEGES FOR ROLE variant_01_owner IN SCHEMA variant_01
    GRANT SELECT ON SEQUENCES TO variant_01_ro;
ALTER DEFAULT PRIVILEGES FOR ROLE variant_01_owner
    REVOKE EXECUTE ON FUNCTIONS FROM PUBLIC;
ALTER DEFAULT PRIVILEGES FOR ROLE variant_01_owner IN SCHEMA variant_01
    GRANT EXECUTE ON FUNCTIONS TO variant_01_rw;

ALTER ROLE variant_01_admin  SET search_path = variant_01, public;
ALTER ROLE variant_01_writer SET search_path = variant_01, public;
ALTER ROLE variant_01_reader SET search_path = variant_01, public;
ALTER ROLE variant_01_admin  SET role = 'variant_01_owner';

COMMIT;
