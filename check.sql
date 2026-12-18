SELECT current_database(), inet_server_port();
SELECT id, day, kind, category, cents, cents / 100.0 AS usd
FROM public.entries ORDER BY id;
SELECT month, cents / 100.0 AS budget_usd FROM public.budgets;
