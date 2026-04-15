ALTER TABLE public.detection_results
  ADD COLUMN IF NOT EXISTS status text NOT NULL DEFAULT 'pending';

ALTER TABLE public.detection_results
  ADD COLUMN IF NOT EXISTS summary text;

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
