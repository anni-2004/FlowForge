-- run as the postgres superuser:
-- psql -U postgres -v pw="'YourDevPassword'" -f scripts/db_setup.sql
SELECT format('CREATE ROLE flowforge LOGIN PASSWORD %L', :pw)
WHERE NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'flowforge')\gexec

SELECT 'CREATE DATABASE flowforge OWNER flowforge ENCODING ''UTF8'' TEMPLATE template0'
WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'flowforge')\gexec