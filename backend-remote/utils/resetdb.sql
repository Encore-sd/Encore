BEGIN;

-- Wipe everything in the public schema
DROP SCHEMA IF EXISTS public CASCADE;
CREATE SCHEMA public;

COMMIT;
