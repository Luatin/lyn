-- 为 detection_results 补齐当前 Agent 结果链路依赖的字段。
-- 可重复执行：使用 IF NOT EXISTS 避免重复报错。

ALTER TABLE public.detection_results
  ADD COLUMN IF NOT EXISTS status text NOT NULL DEFAULT 'pending';

ALTER TABLE public.detection_results
  ADD COLUMN IF NOT EXISTS risk_score double precision;

ALTER TABLE public.detection_results
  ADD COLUMN IF NOT EXISTS risk_labels jsonb NOT NULL DEFAULT '[]'::jsonb;

ALTER TABLE public.detection_results
  ADD COLUMN IF NOT EXISTS skills_triggered jsonb NOT NULL DEFAULT '[]'::jsonb;

ALTER TABLE public.detection_results
  ADD COLUMN IF NOT EXISTS evidence jsonb NOT NULL DEFAULT '[]'::jsonb;

ALTER TABLE public.detection_results
  ADD COLUMN IF NOT EXISTS recommendations jsonb NOT NULL DEFAULT '[]'::jsonb;
