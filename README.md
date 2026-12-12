# Meal Planner (CS348 Project)

Flask + PostgreSQL app for managing recipes and a recurring weekly meal plan.

## Run

```bash
python -m venv .venv && source .venv/bin/activate
pip install flask flask-sqlalchemy psycopg2-binary
psql -d cs348_db -f SCHEMA_001.sql -f SCHEMA_002.sql -f TEST_DATA_001.sql
export DATABASE_URL=postgresql+psycopg2://<user>@localhost:5432/cs348_db   # optional
flask --app mealplanner:create_app run
```

## Stage 3

### 1. SQL injection protection

- **Prepared/parameterized statements everywhere.** All SQL lives in `mealplanner/queries/` and runs through
  SQLAlchemy `text()` with named bind parameters (`:recipe_id`, `:name`, …). Values are sent to Postgres
  separately from the SQL text by psycopg2, so user input is never parsed as SQL.
  Example: `queries/recipes.py` → `insert_recipe`, `queries/meal_plan.py` → `delete_meal_plan_entry`.
- **Dynamic filters stay parameterized.** The recipe report (`get_recipe_rows`) and meal-plan query
  (`get_meal_plan_rows`) build their `WHERE` clause only from fixed strings in the code; the user's
  cuisine/meal type/date values go in as bind parameters.
- **Input validation** (`mealplanner/validation.py`): numbers are converted with `int()`/`float()` and range
  checked, text is trimmed and length limited, and dropdown values (cuisine, meal type, ingredient, recipe)
  are checked against the database before use (`queries/lookups.py`). Bad input returns HTTP 400.
- **Output escaping:** Jinja2 autoescapes all values rendered into HTML.

### 2. Indexes

Index (table) | Query it supports | Where it is used
---|---|---
`cuisine_name_key` (UNIQUE on `cuisine.name`) | `SELECT name FROM cuisine ORDER BY name`; `SELECT cuisine_id FROM cuisine WHERE name = :name` | Cuisine dropdown/filter on Recipes page; recipe add/edit form validation
`meal_type_name_key` (UNIQUE on `meal_type.name`) | `SELECT meal_type_id FROM meal_type WHERE name = :name`; `EXISTS (... mt.name = :meal_type)` | Meal-type filter on the recipe report; recipe and meal-plan form validation
`ingredient_name_key` (UNIQUE on `ingredient.name`) | `SELECT ingredient_id, name, base_unit FROM ingredient ORDER BY name` | Ingredient picker on recipe add/edit
`idx_recipe_name` (`recipe.name`) | `SELECT recipe_id, name FROM recipe ORDER BY name` | Recipe dropdown on meal-plan add/edit pages
`idx_recipe_cuisine` (`recipe.cuisine_id`) | `JOIN cuisine c ON c.cuisine_id = r.cuisine_id WHERE c.name = :cuisine` | **Recipe report** filtered by cuisine; keeps `ON DELETE RESTRICT` checks fast
`recipe_meal_type_pkey` (`recipe_id, meal_type_id`) | `EXISTS (SELECT 1 FROM recipe_meal_type WHERE rmt.recipe_id = r.recipe_id ...)` and the meal-type subquery | **Recipe report** meal-type filter and meal-type column
`idx_recipe_meal_type_meal_type` (`recipe_meal_type.meal_type_id`) | Lookups from meal type → recipes; FK checks when a meal type is deleted | Meal-type filter; referential integrity
`recipe_ingredient_pkey` (`recipe_id, ingredient_id`) | `LEFT JOIN recipe_ingredient ri ON ri.recipe_id = r.recipe_id`; `DELETE ... WHERE recipe_id = :recipe_id` | **Recipe report** ingredient list (`STRING_AGG`); recipe edit form; saving ingredients
`idx_recipe_ingr_ingredient` (`recipe_ingredient.ingredient_id`) | `JOIN ingredient i ON i.ingredient_id = ri.ingredient_id`; FK `RESTRICT` checks | Recipe report; edit form ingredient rows
`idx_meal_plan_dow_meal_type` (`EXTRACT(ISODOW FROM meal_date), meal_type_id`) | `DELETE FROM meal_plan WHERE EXTRACT(ISODOW FROM meal_date) = :dow AND meal_type_id = :id`; `ORDER BY EXTRACT(ISODOW FROM meal_date), meal_type_id` | Adding/replacing a weekly slot; **weekly schedule report** ordering
`idx_meal_plan_recipe` (`meal_plan.recipe_id`) | `JOIN recipe r ON r.recipe_id = mp.recipe_id`; `ON DELETE CASCADE` from recipe | Weekly schedule report; deleting a recipe

Changes since Stage 2 (`SCHEMA_002.sql`): added `idx_recipe_name` and `idx_meal_plan_dow_meal_type`, and dropped
`idx_meal_plan_date`. The schedule now repeats by weekday, so no page filters by a date range any more.
`EXPLAIN` confirms both new indexes are chosen. With the small test data Postgres may prefer a sequential scan,
so `SET enable_seqscan = off` is used to show the plan.

### 3. Transactions and isolation levels

- **Each request is one transaction.** Routes call the query functions and then `db.session.commit()`. If anything
  fails (validation or a DB error), they call `db.session.rollback()`, so partial writes never persist. For example,
  adding a recipe inserts into `recipe`, `recipe_meal_type` and `recipe_ingredient` in a single transaction.
- **Default: READ COMMITTED** (`config.py` → `SQLALCHEMY_ENGINE_OPTIONS`). Pages that only read (the reports and
  dropdowns) only need committed data and should never block or be aborted, so the cheapest safe level is right.
- **Multi-step writes: SERIALIZABLE** (`db.py` → `begin_serializable()`, called in meal-plan add/edit and recipe add/edit).
  These writes delete rows and then re-insert them (replace a weekly slot; replace a recipe's ingredients and meal type).
  Under READ COMMITTED, two users saving the same slot at once could each delete nothing new and then both insert.
  That leaves two meals in one slot, or a duplicate-key error on `recipe_ingredient`. SERIALIZABLE makes Postgres abort one
  of the transactions (SQLSTATE `40001`). The app rolls it back and returns **409 "please try again"**
  (`db.is_conflict`).
- **Tested:** 8 concurrent requests saving the same weekly slot → 3 succeed one after another, 5 get 409, and the
  slot ends with exactly 1 row.

## AI Usage

- **Tools:** Claude Code (Anthropic) in VS Code. <!-- TODO: add any other tools you used (ChatGPT, Copilot, ...) -->
- **What AI assisted with:**
  - Stage 3: adding the SERIALIZABLE transaction helper and conflict handling (`db.py`, routes), the
    `SCHEMA_002.sql` indexes, a concurrency test script, and drafting this README.
  - <!-- TODO: list earlier help, e.g. Flask/Jinja templates, SQL queries, validation, test data -->
- **How I verified/modified the output:** <!-- TODO: in your own words, e.g. ran EXPLAIN to confirm index use,
  ran the app and tested add/edit/delete and the report filters, checked isolation-level behavior against the
  PostgreSQL docs (Transaction Isolation chapter) and the Flask-SQLAlchemy docs, and changed X/Y. -->
