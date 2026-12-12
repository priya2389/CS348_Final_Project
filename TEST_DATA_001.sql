-- Kaggle recipe dataset reference:
-- https://www.kaggle.com/datasets/irkaal/foodcom-recipes-and-reviews
-- This dataset can be used as a source for realistic recipe and ingredient examples.
-- The insert statements below are a small, schema-compatible test set for debugging.

-- Lookup data
INSERT INTO cuisine (name) VALUES
    ('American'),
    ('Italian'),
    ('Mexican'),
    ('Japanese')
ON CONFLICT (name) DO NOTHING;

INSERT INTO meal_type (name) VALUES
    ('Breakfast'),
    ('Lunch'),
    ('Dinner')
ON CONFLICT (name) DO NOTHING;

-- Ingredients
INSERT INTO ingredient (name, base_unit, calories_per_unit, protein_g_per_unit, carbs_g_per_unit, fat_g_per_unit) VALUES
    ('Chicken breast', 'g', 1.65, 0.23, 0.00, 0.08),
    ('Rice', 'g', 1.30, 0.03, 0.28, 0.01),
    ('Broccoli', 'g', 0.34, 0.03, 0.07, 0.01),
    ('Olive oil', 'ml', 8.84, 0.00, 0.00, 1.00),
    ('Pasta', 'g', 1.44, 0.05, 0.30, 0.01),
    ('Tomato', 'g', 0.18, 0.01, 0.04, 0.00),
    ('Cheese', 'g', 3.90, 0.25, 0.01, 0.32),
    ('Black beans', 'g', 1.32, 0.08, 0.23, 0.01),
    ('Egg', 'egg', 70.00, 6.00, 0.40, 5.00),
    ('Spinach', 'g', 0.23, 0.03, 0.04, 0.00),
    ('Salmon', 'g', 2.08, 0.20, 0.00, 0.13),
    ('Tortilla', 'g', 1.49, 0.04, 0.25, 0.02),
    ('Avocado', 'g', 1.60, 0.02, 0.06, 0.15),
    ('Onion', 'g', 0.40, 0.01, 0.09, 0.00),
    ('Garlic', 'g', 1.50, 0.06, 0.33, 0.00)
ON CONFLICT (name) DO NOTHING;

-- Recipes
INSERT INTO recipe (name, cuisine_id, prep_minutes, cook_minutes, servings, instructions) VALUES
    ('Chicken Rice Bowl', (SELECT cuisine_id FROM cuisine WHERE name = 'American'), 15, 25, 2,
     'Cook rice. Sauté chicken and broccoli. Combine and season.'),
    ('Tomato Pasta', (SELECT cuisine_id FROM cuisine WHERE name = 'Italian'), 10, 20, 3,
     'Boil pasta. Simmer tomato and garlic. Mix with cheese.'),
    ('Black Bean Burrito', (SELECT cuisine_id FROM cuisine WHERE name = 'Mexican'), 15, 10, 2,
     'Warm beans and rice. Add salsa, beans, and cheese to tortillas.'),
    ('Salmon Spinach Rice', (SELECT cuisine_id FROM cuisine WHERE name = 'Japanese'), 10, 20, 2,
     'Bake salmon, cook rice, add spinach and olive oil.')
ON CONFLICT DO NOTHING;

-- Recipe ingredients
INSERT INTO recipe_ingredient (recipe_id, ingredient_id, quantity)
SELECT r.recipe_id, i.ingredient_id, 200
FROM recipe r
JOIN ingredient i ON i.name = 'Chicken breast'
WHERE r.name = 'Chicken Rice Bowl'
UNION ALL
SELECT r.recipe_id, i.ingredient_id, 150
FROM recipe r
JOIN ingredient i ON i.name = 'Rice'
WHERE r.name = 'Chicken Rice Bowl'
UNION ALL
SELECT r.recipe_id, i.ingredient_id, 150
FROM recipe r
JOIN ingredient i ON i.name = 'Broccoli'
WHERE r.name = 'Chicken Rice Bowl'
UNION ALL
SELECT r.recipe_id, i.ingredient_id, 15
FROM recipe r
JOIN ingredient i ON i.name = 'Olive oil'
WHERE r.name = 'Chicken Rice Bowl'
UNION ALL
SELECT r.recipe_id, i.ingredient_id, 180
FROM recipe r
JOIN ingredient i ON i.name = 'Pasta'
WHERE r.name = 'Tomato Pasta'
UNION ALL
SELECT r.recipe_id, i.ingredient_id, 200
FROM recipe r
JOIN ingredient i ON i.name = 'Tomato'
WHERE r.name = 'Tomato Pasta'
UNION ALL
SELECT r.recipe_id, i.ingredient_id, 10
FROM recipe r
JOIN ingredient i ON i.name = 'Olive oil'
WHERE r.name = 'Tomato Pasta'
UNION ALL
SELECT r.recipe_id, i.ingredient_id, 60
FROM recipe r
JOIN ingredient i ON i.name = 'Cheese'
WHERE r.name = 'Tomato Pasta'
UNION ALL
SELECT r.recipe_id, i.ingredient_id, 30
FROM recipe r
JOIN ingredient i ON i.name = 'Onion'
WHERE r.name = 'Tomato Pasta'
UNION ALL
SELECT r.recipe_id, i.ingredient_id, 10
FROM recipe r
JOIN ingredient i ON i.name = 'Garlic'
WHERE r.name = 'Tomato Pasta'
UNION ALL
SELECT r.recipe_id, i.ingredient_id, 180
FROM recipe r
JOIN ingredient i ON i.name = 'Black beans'
WHERE r.name = 'Black Bean Burrito'
UNION ALL
SELECT r.recipe_id, i.ingredient_id, 120
FROM recipe r
JOIN ingredient i ON i.name = 'Rice'
WHERE r.name = 'Black Bean Burrito'
UNION ALL
SELECT r.recipe_id, i.ingredient_id, 2
FROM recipe r
JOIN ingredient i ON i.name = 'Tortilla'
WHERE r.name = 'Black Bean Burrito'
UNION ALL
SELECT r.recipe_id, i.ingredient_id, 80
FROM recipe r
JOIN ingredient i ON i.name = 'Cheese'
WHERE r.name = 'Black Bean Burrito'
UNION ALL
SELECT r.recipe_id, i.ingredient_id, 50
FROM recipe r
JOIN ingredient i ON i.name = 'Tomato'
WHERE r.name = 'Black Bean Burrito'
UNION ALL
SELECT r.recipe_id, i.ingredient_id, 40
FROM recipe r
JOIN ingredient i ON i.name = 'Avocado'
WHERE r.name = 'Black Bean Burrito'
UNION ALL
SELECT r.recipe_id, i.ingredient_id, 220
FROM recipe r
JOIN ingredient i ON i.name = 'Salmon'
WHERE r.name = 'Salmon Spinach Rice'
UNION ALL
SELECT r.recipe_id, i.ingredient_id, 150
FROM recipe r
JOIN ingredient i ON i.name = 'Rice'
WHERE r.name = 'Salmon Spinach Rice'
UNION ALL
SELECT r.recipe_id, i.ingredient_id, 80
FROM recipe r
JOIN ingredient i ON i.name = 'Spinach'
WHERE r.name = 'Salmon Spinach Rice'
UNION ALL
SELECT r.recipe_id, i.ingredient_id, 12
FROM recipe r
JOIN ingredient i ON i.name = 'Olive oil'
WHERE r.name = 'Salmon Spinach Rice';

-- Recipe meal types
INSERT INTO recipe_meal_type (recipe_id, meal_type_id)
SELECT r.recipe_id, mt.meal_type_id
FROM recipe r
JOIN meal_type mt ON mt.name = 'Dinner'
WHERE r.name = 'Chicken Rice Bowl'
UNION ALL
SELECT r.recipe_id, mt.meal_type_id
FROM recipe r
JOIN meal_type mt ON mt.name = 'Dinner'
WHERE r.name = 'Tomato Pasta'
UNION ALL
SELECT r.recipe_id, mt.meal_type_id
FROM recipe r
JOIN meal_type mt ON mt.name = 'Lunch'
WHERE r.name = 'Tomato Pasta'
UNION ALL
SELECT r.recipe_id, mt.meal_type_id
FROM recipe r
JOIN meal_type mt ON mt.name = 'Lunch'
WHERE r.name = 'Black Bean Burrito'
UNION ALL
SELECT r.recipe_id, mt.meal_type_id
FROM recipe r
JOIN meal_type mt ON mt.name = 'Dinner'
WHERE r.name = 'Black Bean Burrito'
UNION ALL
SELECT r.recipe_id, mt.meal_type_id
FROM recipe r
JOIN meal_type mt ON mt.name = 'Breakfast'
WHERE r.name = 'Salmon Spinach Rice'
UNION ALL
SELECT r.recipe_id, mt.meal_type_id
FROM recipe r
JOIN meal_type mt ON mt.name = 'Dinner'
WHERE r.name = 'Salmon Spinach Rice';

-- Meal plan entries
INSERT INTO meal_plan (meal_date, meal_type_id, recipe_id, servings_planned) VALUES
    ('2026-11-09', (SELECT meal_type_id FROM meal_type WHERE name = 'Dinner'),
     (SELECT recipe_id FROM recipe WHERE name = 'Chicken Rice Bowl'), 2),
    ('2026-11-09', (SELECT meal_type_id FROM meal_type WHERE name = 'Lunch'),
     (SELECT recipe_id FROM recipe WHERE name = 'Tomato Pasta'), 1),
    ('2026-11-10', (SELECT meal_type_id FROM meal_type WHERE name = 'Breakfast'),
     (SELECT recipe_id FROM recipe WHERE name = 'Salmon Spinach Rice'), 1),
    ('2026-11-10', (SELECT meal_type_id FROM meal_type WHERE name = 'Dinner'),
     (SELECT recipe_id FROM recipe WHERE name = 'Black Bean Burrito'), 2),
    ('2026-11-11', (SELECT meal_type_id FROM meal_type WHERE name = 'Dinner'),
     (SELECT recipe_id FROM recipe WHERE name = 'Chicken Rice Bowl'), 1)
ON CONFLICT DO NOTHING;
