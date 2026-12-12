-- Stage 3 index changes (apply after SCHEMA_001.sql).

-- Recipe dropdown on the meal-plan add/edit pages:
--   SELECT recipe_id, name FROM recipe ORDER BY name   (lookups.get_recipe_choices)
CREATE INDEX IF NOT EXISTS idx_recipe_name ON recipe(name);

-- Weekly schedule slot lookup and ordering (queries/meal_plan.py):
--   DELETE FROM meal_plan WHERE EXTRACT(ISODOW FROM meal_date) = :dow AND meal_type_id = :meal_type_id
--   ... ORDER BY EXTRACT(ISODOW FROM mp.meal_date), mt.meal_type_id
CREATE INDEX IF NOT EXISTS idx_meal_plan_dow_meal_type
    ON meal_plan ((EXTRACT(ISODOW FROM meal_date)), meal_type_id);

-- Only used for meal_date range filters, which no page sends any more
-- (the schedule repeats by weekday), so it is replaced by the index above.
DROP INDEX IF EXISTS idx_meal_plan_date;

-- Not part of the Stage 3 index design, so removed.
DROP INDEX IF EXISTS idx_meal_plan_recipe;
DROP INDEX IF EXISTS idx_recipe_ingr_ingredient;
DROP INDEX IF EXISTS idx_recipe_meal_type_meal_type;
