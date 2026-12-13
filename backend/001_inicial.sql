-- Un hogar por base. Los perfiles comparten el presupuesto de YouTube.
CREATE TABLE IF NOT EXISTS perfiles (
    id uuid PRIMARY KEY,
    nivel smallint NOT NULL CHECK (nivel BETWEEN 1 AND 3)
);
CREATE TABLE IF NOT EXISTS dias (
    dia date PRIMARY KEY,
    limite integer NOT NULL CHECK (limite BETWEEN 1 AND 3600),
    ganado integer NOT NULL DEFAULT 0 CHECK (ganado BETWEEN 0 AND limite),
    usado integer NOT NULL DEFAULT 0 CHECK (usado BETWEEN 0 AND ganado)
);
CREATE TABLE IF NOT EXISTS retos (
    id uuid PRIMARY KEY,
    perfil uuid NOT NULL REFERENCES perfiles,
    dia date NOT NULL REFERENCES dias,
    letra char(1) NOT NULL CHECK (letra IN ('A','B','C')),
    pista text NOT NULL,
    premio integer NOT NULL CHECK (premio BETWEEN 1 AND 3600),
    resuelto timestamptz,
    credito integer CHECK (credito BETWEEN 0 AND premio),
    CHECK ((credito IS NULL) = (resuelto IS NULL))
);
CREATE TABLE IF NOT EXISTS sesiones (
    id uuid PRIMARY KEY,
    perfil uuid NOT NULL REFERENCES perfiles,
    dia date NOT NULL REFERENCES dias,
    inicio timestamptz NOT NULL,
    vence timestamptz NOT NULL CHECK (vence > inicio),
    fin timestamptz CHECK (fin BETWEEN inicio AND vence)
);
CREATE UNIQUE INDEX IF NOT EXISTS una_sesion_por_dia ON sesiones(dia) WHERE fin IS NULL;
CREATE INDEX IF NOT EXISTS retos_por_perfil ON retos(perfil, dia);
