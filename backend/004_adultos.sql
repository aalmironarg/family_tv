CREATE TABLE IF NOT EXISTS control_adulto (
 id integer PRIMARY KEY CHECK(id=1), version integer NOT NULL DEFAULT 1,
 sal bytea, firma bytea, minutos integer NOT NULL DEFAULT 30 CHECK(minutos BETWEEN 1 AND 180),
 fallos integer NOT NULL DEFAULT 0, bloqueo timestamptz, sesion bytea, vence timestamptz
);
INSERT INTO control_adulto(id) VALUES(1) ON CONFLICT DO NOTHING;
