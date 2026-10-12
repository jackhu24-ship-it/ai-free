-- ==========================================================
-- PHANTOM GRID :: ARIA TITAN 資料庫綱要 (Supabase PostgreSQL)
-- 適用場景：Aria Titan 智慧體遙測、指令傳遞與戰情大盤同步
-- 具備 RLS 權限控管與 Realtime 即時推播廣播
-- ==========================================================

-- 1. 遙測日誌與系統心跳表
CREATE TABLE IF NOT EXISTS public.aria_telemetry (
  id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  node_name TEXT NOT NULL DEFAULT 'COMMAND_HQ',
  metric_name TEXT NOT NULL,
  metric_value NUMERIC NOT NULL,
  unit TEXT DEFAULT '',
  status TEXT DEFAULT 'NORMAL',
  details JSONB DEFAULT '{}'::jsonb,
  created_at TIMESTAMPTZ DEFAULT NOW()
);

-- 2. 外部指令與事件排程表
CREATE TABLE IF NOT EXISTS public.aria_directives (
  id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  directive_code TEXT NOT NULL,
  payload JSONB DEFAULT '{}'::jsonb,
  issued_by TEXT NOT NULL DEFAULT 'JACK_HU',
  executed BOOLEAN DEFAULT FALSE,
  executed_at TIMESTAMPTZ,
  created_at TIMESTAMPTZ DEFAULT NOW()
);

-- 3. 安全權限設定 (RLS)
ALTER TABLE public.aria_telemetry ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.aria_directives ENABLE ROW LEVEL SECURITY;

GRANT SELECT, INSERT ON public.aria_telemetry TO anon;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO anon;

GRANT SELECT, INSERT, UPDATE ON public.aria_directives TO anon;

CREATE POLICY "anyone can read telemetry" ON public.aria_telemetry
  FOR SELECT TO anon USING (true);

CREATE POLICY "anyone can insert telemetry" ON public.aria_telemetry
  FOR INSERT TO anon WITH CHECK (true);

CREATE POLICY "anyone can read directives" ON public.aria_directives
  FOR SELECT TO anon USING (true);

CREATE POLICY "anyone can update directives" ON public.aria_directives
  FOR UPDATE TO anon USING (true);

-- 4. 開啟 Realtime 即時串流
ALTER PUBLICATION supabase_realtime ADD TABLE public.aria_telemetry;
ALTER PUBLICATION supabase_realtime ADD TABLE public.aria_directives;
