BEGIN;

ALTER TABLE telegram_messages DROP CONSTRAINT fk_message_source;
ALTER TABLE telegram_topics DROP CONSTRAINT telegram_topics_chat_id_fkey;
ALTER TABLE telegram_sources DROP CONSTRAINT telegram_sources_pkey;
ALTER TABLE telegram_sources ADD COLUMN topic_id bigint;
ALTER TABLE telegram_sources ADD COLUMN topic_key bigint GENERATED ALWAYS AS (coalesce(topic_id, 0)) STORED;
ALTER TABLE telegram_sources ADD COLUMN theme_name text REFERENCES themes(name);
ALTER TABLE telegram_sources ADD CONSTRAINT ck_source_topic_id CHECK (topic_id IS NULL OR topic_id > 0);
ALTER TABLE telegram_sources ADD PRIMARY KEY (chat_id, topic_key);

INSERT INTO telegram_sources (chat_id, topic_id, theme_name, enabled, name, image_url, channel_type, is_accessible, access_checked_at)
SELECT t.chat_id, t.topic_id, t.theme_name, s.enabled, s.name, s.image_url, s.channel_type, s.is_accessible, s.access_checked_at
FROM telegram_topics t JOIN telegram_sources s ON s.chat_id = t.chat_id AND s.topic_id IS NULL;

INSERT INTO telegram_sources (chat_id, topic_id, enabled, name, image_url, channel_type, is_accessible, access_checked_at)
SELECT DISTINCT m.chat_id, m.topic_id, s.enabled, s.name, s.image_url, s.channel_type, s.is_accessible, s.access_checked_at
FROM telegram_messages m JOIN telegram_sources s ON s.chat_id=m.chat_id AND s.topic_id IS NULL
WHERE m.topic_id IS NOT NULL
ON CONFLICT (chat_id, topic_key) DO NOTHING;

ALTER TABLE telegram_messages ADD COLUMN topic_key bigint GENERATED ALWAYS AS (coalesce(topic_id, 0)) STORED;
ALTER TABLE telegram_messages ADD CONSTRAINT fk_message_source FOREIGN KEY (chat_id, topic_key)
REFERENCES telegram_sources (chat_id, topic_key);

DO $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM telegram_topics t LEFT JOIN telegram_sources s
        ON s.chat_id=t.chat_id AND s.topic_id=t.topic_id
        WHERE s.chat_id IS NULL OR s.theme_name IS DISTINCT FROM t.theme_name
    ) THEN
        RAISE EXCEPTION 'Topic migration verification failed';
    END IF;
END $$;
DROP TABLE telegram_topics;
COMMIT;
