# Stage 3 Demo Script (5–10 min)

Target times are in brackets. **Say** = talking points (put them in your own words). **Show** = what to put on screen.

---

## 0. Intro [~30s]

**Say:** "This is my Meal Planner app. It's built with Flask and PostgreSQL. In the last video I showed the filtration, updating and deleting features of the app. In this video I'll cover how I protected my app from SQL injection, my use of indexes and the various transactions and isolation levels I've added. 

**Show:** the app running: home page → Recipes page → Meal Plan page (quick click-through).

---

## 1. SQL injection protection [~2 min] (7%)

**Say:**
- "Every query uses prepared/parameterized statements. All my SQL is in the `queries/` folder and uses SQLAlchemy
  `text()` with named parameters like `:recipe_id`. psycopg2 sends the values to Postgres separately from the SQL,
  so user input is never run as SQL."
- "Even my dynamic filters are safe. The `WHERE` clause is built only from fixed strings in my code, and the
  user's values go in as bind parameters."
- "I also validate input on the server. Numbers are converted and range checked, text is trimmed and length limited,
  and dropdown values are checked against the database before I use them. Bad input gets a 400 error."
- "Jinja2 also auto-escapes output, which protects the HTML side."

**Show:**
| File | What to point at |
|---|---|
| [queries/recipes.py:150](mealplanner/queries/recipes.py#L150) `insert_recipe` | `VALUES (:name, :cuisine_id, ...)` plus the params dict |
| [queries/recipes.py:21](mealplanner/queries/recipes.py#L21) `get_recipe_rows` | `clauses.append("c.name = :cuisine")`: the user value goes in `params`, not the SQL string |
| [queries/lookups.py:43](mealplanner/queries/lookups.py#L43) `lookup_cuisine_id` | the dropdown value is checked against the DB |
| [validation.py:4](mealplanner/validation.py#L4) and [:40](mealplanner/validation.py#L40) | `require_non_negative_int`, `require_text` |
| [routes/recipes.py:39](mealplanner/routes/recipes.py#L39) `parse_recipe_form` | all form fields go through validators |

**Optional live demo:** in the browser dev tools, change the recipe dropdown value to `1 OR 1=1` and submit → you
get "Recipe must be a whole number." (400). Then show nothing changed.

---

## 2. Indexes [~2.5 min] (6%)

**Say:** "I indexed the queries that run most often: my reports, the dropdowns and the form lookups."

| Index | Query it helps | Feature / report | Code to show |
|---|---|---|---|
| `idx_recipe_cuisine` on `recipe(cuisine_id)` | `JOIN cuisine ... WHERE c.name = :cuisine` | **Recipe report** cuisine filter | [queries/recipes.py:21](mealplanner/queries/recipes.py#L21) |
| `recipe_meal_type_pkey` `(recipe_id, meal_type_id)` | `EXISTS (... WHERE rmt.recipe_id = r.recipe_id AND mt.name = :meal_type)` | **Recipe report** meal-type filter and column | [queries/recipes.py:46](mealplanner/queries/recipes.py#L46) |
| `recipe_ingredient_pkey` `(recipe_id, ingredient_id)` | `LEFT JOIN recipe_ingredient ri ON ri.recipe_id = r.recipe_id` | **Recipe report** ingredient list (`STRING_AGG`), edit form | [queries/recipes.py:21](mealplanner/queries/recipes.py#L21) |
| `idx_recipe_ingr_ingredient` on `recipe_ingredient(ingredient_id)` | `JOIN ingredient i ON i.ingredient_id = ri.ingredient_id`, FK `RESTRICT` checks | Recipe report, deleting ingredients | same |
| `cuisine_name_key`, `meal_type_name_key`, `ingredient_name_key` (UNIQUE) | `SELECT name FROM cuisine ORDER BY name`, `WHERE name = :name` | **Dropdowns** (cuisine, meal type, ingredient picker), form validation | [queries/lookups.py:11](mealplanner/queries/lookups.py#L11), [:43](mealplanner/queries/lookups.py#L43) |
| **NEW** `idx_recipe_name` on `recipe(name)` | `SELECT recipe_id, name FROM recipe ORDER BY name` | **Recipe dropdown** on meal-plan add/edit | [queries/lookups.py:37](mealplanner/queries/lookups.py#L37) |
| **NEW** `idx_meal_plan_dow_meal_type` on `(EXTRACT(ISODOW FROM meal_date), meal_type_id)` | `DELETE ... WHERE EXTRACT(ISODOW ...) = :dow AND meal_type_id = :id`, plus `ORDER BY EXTRACT(ISODOW ...)` | Replacing a weekly slot; **weekly schedule** ordering | [queries/meal_plan.py:112](mealplanner/queries/meal_plan.py#L112), [:43](mealplanner/queries/meal_plan.py#L43) |
| `idx_meal_plan_recipe` on `meal_plan(recipe_id)` | `JOIN recipe r ON r.recipe_id = mp.recipe_id`, `ON DELETE CASCADE` | Weekly schedule, deleting a recipe | [queries/meal_plan.py:17](mealplanner/queries/meal_plan.py#L17) |

**Say (for the expression index):** "My schedule repeats weekly, so I look up slots by weekday, not by date. A plain
index on `meal_date` can't help with `EXTRACT(ISODOW FROM meal_date)`. That's why I made an expression index on
exactly that expression."

**Show:** [SCHEMA_001.sql](SCHEMA_001.sql) (the original indexes) and [SCHEMA_002.sql](SCHEMA_002.sql) (the new ones). Then in psql:
```sql
SET enable_seqscan = off;   -- the test data is tiny, so Postgres would otherwise just scan
EXPLAIN SELECT recipe_id, name FROM recipe ORDER BY name;
EXPLAIN DELETE FROM meal_plan WHERE EXTRACT(ISODOW FROM meal_date) = 1 AND meal_type_id = 3;
```
You should see `Index Scan using idx_recipe_name` and `Index Scan using idx_meal_plan_dow_meal_type`.
**Say:** "I turn off seq scans only because my test data is small. With real data the planner would pick these indexes on its own."

---

## 3. Transactions and isolation levels [~2.5 min] (6%)

**Say:**
- "Each form submission is one transaction. The route calls the query functions, then `commit()`. If anything fails,
  it calls `rollback()`. For example, adding a recipe writes to `recipe`, `recipe_meal_type` and `recipe_ingredient`.
  Either all three are saved or none are."
- "The default isolation level is **READ COMMITTED**. The reports and dropdowns only read, so they just need committed
  data. This level never blocks or aborts them, and it's the cheapest one."
- "My multi-step writes use **SERIALIZABLE**. Saving a meal slot, or a recipe's ingredients, works as *delete the old
  rows, then insert the new ones*. Under READ COMMITTED, if two users save the same slot at the same time, both deletes
  find nothing and both inserts succeed. Then the slot has two meals, or `recipe_ingredient` hits a duplicate-key error.
  With SERIALIZABLE, Postgres aborts one of them. I roll it back and tell the user to try again (409)."
- "I chose SERIALIZABLE over locking with `SELECT ... FOR UPDATE` because the slot might be empty, so there's no row to lock."

**Show:**
| File | What to point at |
|---|---|
| [config.py:12](mealplanner/config.py#L12) | `SQLALCHEMY_ENGINE_OPTIONS = {"isolation_level": "READ COMMITTED"}` |
| [db.py:12](mealplanner/db.py#L12) `begin_serializable` | `SET TRANSACTION ISOLATION LEVEL SERIALIZABLE` |
| [db.py:23](mealplanner/db.py#L23) `is_conflict` | SQLSTATE `40001` / `40P01` |
| [routes/recipes.py:78](mealplanner/routes/recipes.py#L78) `add_recipe` | `begin_serializable()` → 3 writes → `commit()`, `rollback()` on error, 409 on conflict |
| [routes/meal_plan.py:31](mealplanner/routes/meal_plan.py#L31) `add_entry` | same pattern |
| [queries/meal_plan.py:112](mealplanner/queries/meal_plan.py#L112) `set_weekly_slot` | the DELETE + INSERT that needs protection |

**Live demo (two psql terminals, side by side).** Do it once with `READ COMMITTED` and once with `SERIALIZABLE`.
Use a slot that's empty, e.g. Sunday Breakfast:
```sql
-- Terminal A and Terminal B, step by step, alternating A then B:
BEGIN ISOLATION LEVEL SERIALIZABLE;      -- run again with READ COMMITTED
DELETE FROM meal_plan WHERE EXTRACT(ISODOW FROM meal_date) = 7 AND meal_type_id = 1;
INSERT INTO meal_plan (meal_date, meal_type_id, recipe_id, servings_planned)
  VALUES ('2026-12-13', 1, (SELECT min(recipe_id) FROM recipe), 1);
COMMIT;                                   -- A first, then B
-- check:
SELECT count(*) FROM meal_plan WHERE EXTRACT(ISODOW FROM meal_date) = 7 AND meal_type_id = 1;
-- cleanup:
DELETE FROM meal_plan WHERE meal_date = '2026-12-13' AND meal_type_id = 1;
```
Results (tested):
- READ COMMITTED: both commit, so the count is **2**. That's the bug.
- SERIALIZABLE: B fails with `could not serialize access due to read/write dependencies among transactions`, so the count is **1**.

---

## 4. Changes since Stage 2 [~45s]

**Say:**
- "I added `SCHEMA_002.sql`. It has two new indexes: one for the recipe dropdown and an expression index for weekly slots.
  I dropped `idx_meal_plan_date`, because after I changed the schedule to repeat by weekday, no page filters by date any more."
- "I made the isolation levels explicit: READ COMMITTED by default, and SERIALIZABLE plus conflict handling for multi-step writes."
- "I added a README with these notes and the AI Usage section."
- *(Add any other UI/design changes you made since your Stage 2 demo.)*

**Known minor bugs to acknowledge (the FAQ encourages this):**
- The recipe report has calories/protein columns, but they're hard-coded to 0 (`get_recipe_rows`). Nutrition data is
  stored per ingredient but not summed yet.
- Each recipe shows only one meal type (the lowest `meal_type_id`), even though the schema allows several.
- The meal-plan delete route has no try/except, unlike add/edit.

---

## 5. AI usage [~1 min] (6%)

**Say (fill in the truth):**
- **Tools:** "I used Claude Code in VS Code." *(+ any others: ChatGPT, Copilot, …)*
- **What it helped with:** "For Stage 3, it helped add the SERIALIZABLE helper and the 409 conflict handling, wrote
  `SCHEMA_002.sql`, wrote a concurrency test, and drafted the README. Earlier, it helped with …" *(templates? queries? validation? test data?)*
- **How I verified it:** "I ran `EXPLAIN` to confirm the indexes are used. I ran the two-terminal test to see the bug
  under READ COMMITTED and the fix under SERIALIZABLE. I tested add/edit/delete and the report filters in the app.
  I checked the isolation behavior against the PostgreSQL docs (the Transaction Isolation chapter) and the
  Flask-SQLAlchemy docs." *(+ anything you changed or rejected)*

**Show:** the `## AI Usage` section in [README.md](README.md). **Fill in the TODOs first.**

---

## 6. Wrap-up [~15s]

**Say:** "The code is on GitHub at github.com/priya2389/CS348, in the Project_One folder. Thanks!"

---

## Pre-recording checklist
- [ ] `psql -d cs348_db -f SCHEMA_002.sql` (already applied locally)
- [ ] Fill in the AI Usage TODOs in README.md
- [ ] Commit and push, and make sure the repo is accessible to the TAs
- [ ] App running: `flask --app mealplanner:create_app run`
- [ ] Two psql terminals open for the transaction demo
- [ ] Pick an empty slot for the demo, and run the cleanup after
