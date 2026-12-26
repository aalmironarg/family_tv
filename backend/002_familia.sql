ALTER TABLE sesiones ADD COLUMN IF NOT EXISTS app text NOT NULL DEFAULT 'com.google.android.youtube.tv';
ALTER TABLE dias DROP CONSTRAINT IF EXISTS dias_limite_check;
ALTER TABLE dias ADD CONSTRAINT dias_limite_check CHECK (limite BETWEEN 1 AND 16200);
ALTER TABLE retos DROP CONSTRAINT IF EXISTS retos_premio_check;
ALTER TABLE retos ADD CONSTRAINT retos_premio_check CHECK (premio BETWEEN 0 AND 3600);
