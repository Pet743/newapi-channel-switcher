BEGIN;
CREATE OR REPLACE VIEW public.switcher_pricing_groups
WITH (security_barrier = true) AS
SELECT json_object_keys(value::json) AS name
FROM public.options
WHERE key = 'GroupRatio';
REVOKE ALL ON public.switcher_pricing_groups FROM PUBLIC;
GRANT SELECT ON public.switcher_pricing_groups TO newapi_channel_switcher;
COMMIT;
