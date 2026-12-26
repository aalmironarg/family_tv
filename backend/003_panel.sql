CREATE TABLE IF NOT EXISTS panel_config(id integer PRIMARY KEY CHECK(id=1),version integer NOT NULL,datos jsonb NOT NULL);
