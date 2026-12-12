-- Additional ingredients
INSERT INTO ingredient (name, base_unit, calories_per_unit, protein_g_per_unit, carbs_g_per_unit, fat_g_per_unit) VALUES
    ('Greek yogurt', 'g', 0.59, 0.10, 0.04, 0.03),
    ('Lettuce', 'g', 0.15, 0.01, 0.03, 0.00),
    ('Cucumber', 'g', 0.16, 0.01, 0.04, 0.00),
    ('Tomato', 'g', 0.18, 0.01, 0.04, 0.00),
    ('Beef strips', 'g', 2.42, 0.26, 0.00, 0.15),
    ('Bell pepper', 'g', 0.31, 0.01, 0.06, 0.00),
    ('Soy sauce', 'ml', 0.85, 0.00, 0.20, 0.00),
    ('Oats', 'g', 3.81, 0.13, 0.67, 0.07),
    ('Banana', 'g', 0.89, 0.01, 0.23, 0.00),
    ('Blueberries', 'g', 0.57, 0.01, 0.14, 0.00),
    ('Honey', 'ml', 3.04, 0.00, 0.82, 0.00),
    ('Cabbage', 'g', 0.25, 0.01, 0.06, 0.00),
    ('Pork chop', 'g', 2.50, 0.20, 0.00, 0.15),
    ('Potato', 'g', 0.77, 0.02, 0.17, 0.00),
    ('Carrot', 'g', 0.41, 0.01, 0.10, 0.00)
ON CONFLICT (name) DO NOTHING;

-- Additional recipes
INSERT INTO recipe (name, cuisine_id, prep_minutes, cook_minutes, servings, instructions) VALUES
    ('Greek Chicken Salad', (SELECT cuisine_id FROM cuisine WHERE name = 'American'), 15, 0, 2,
     'Chop lettuce, cucumber, and tomato. Add grilled chicken and top with yogurt dressing.'),
    ('Veggie Omelet', (SELECT cuisine_id FROM cuisine WHERE name = 'Italian'), 10, 10, 2,
     'Sauté vegetables, whisk eggs, and cook until set.'),
    ('Beef Stir Fry', (SELECT cuisine_id FROM cuisine WHERE name = 'Japanese'), 15, 12, 2,
     'Cook beef with peppers and sauce until tender. Serve with rice.'),
    ('Berry Oat Bowl', (SELECT cuisine_id FROM cuisine WHERE name = 'American'), 5, 0, 1,
     'Combine oats, yogurt, banana, and berries.'),
    ('Cabbage Pork Bowl', (SELECT cuisine_id FROM cuisine WHERE name = 'Mexican'), 20, 25, 2,
     'Sauté pork with cabbage, carrots, and potatoes until cooked through.')
ON CONFLICT DO NOTHING;

-- Connect recipe ingredients
INSERT INTO recipe_ingredient (recipe_id, ingredient_id, quantity)
SELECT r.recipe_id, i.ingredient_id, 200
FROM recipe r
JOIN ingredient i ON i.name = 'Chicken breast'
WHERE r.name = 'Greek Chicken Salad'
UNION ALL
SELECT r.recipe_id, i.ingredient_id, 80
FROM recipe r
JOIN ingredient i ON i.name = 'Lettuce'
WHERE r.name = 'Greek Chicken Salad'
UNION ALL
SELECT r.recipe_id, i.ingredient_id, 60
FROM recipe r
JOIN ingredient i ON i.name = 'Cucumber'
WHERE r.name = 'Greek Chicken Salad'
UNION ALL
SELECT r.recipe_id, i.ingredient_id, 60
FROM recipe r
JOIN ingredient i ON i.name = 'Tomato'
WHERE r.name = 'Greek Chicken Salad'
UNION ALL
SELECT r.recipe_id, i.ingredient_id, 40
FROM recipe r
JOIN ingredient i ON i.name = 'Greek yogurt'
WHERE r.name = 'Greek Chicken Salad'
UNION ALL
SELECT r.recipe_id, i.ingredient_id, 4
FROM recipe r
JOIN ingredient i ON i.name = 'Egg'
WHERE r.name = 'Veggie Omelet'
UNION ALL
SELECT r.recipe_id, i.ingredient_id, 60
FROM recipe r
JOIN ingredient i ON i.name = 'Bell pepper'
WHERE r.name = 'Veggie Omelet'
UNION ALL
SELECT r.recipe_id, i.ingredient_id, 40
FROM recipe r
JOIN ingredient i ON i.name = 'Onion'
WHERE r.name = 'Veggie Omelet'
UNION ALL
SELECT r.recipe_id, i.ingredient_id, 30
FROM recipe r
JOIN ingredient i ON i.name = 'Spinach'
WHERE r.name = 'Veggie Omelet'
UNION ALL
SELECT r.recipe_id, i.ingredient_id, 200
FROM recipe r
JOIN ingredient i ON i.name = 'Beef strips'
WHERE r.name = 'Beef Stir Fry'
UNION ALL
SELECT r.recipe_id, i.ingredient_id, 100
FROM recipe r
JOIN ingredient i ON i.name = 'Bell pepper'
WHERE r.name = 'Beef Stir Fry'
UNION ALL
SELECT r.recipe_id, i.ingredient_id, 20
FROM recipe r
JOIN ingredient i ON i.name = 'Soy sauce'
WHERE r.name = 'Beef Stir Fry'
UNION ALL
SELECT r.recipe_id, i.ingredient_id, 150
FROM recipe r
JOIN ingredient i ON i.name = 'Rice'
WHERE r.name = 'Beef Stir Fry'
UNION ALL
SELECT r.recipe_id, i.ingredient_id, 80
FROM recipe r
JOIN ingredient i ON i.name = 'Oats'
WHERE r.name = 'Berry Oat Bowl'
UNION ALL
SELECT r.recipe_id, i.ingredient_id, 100
FROM recipe r
JOIN ingredient i ON i.name = 'Greek yogurt'
WHERE r.name = 'Berry Oat Bowl'
UNION ALL
SELECT r.recipe_id, i.ingredient_id, 50
FROM recipe r
JOIN ingredient i ON i.name = 'Banana'
WHERE r.name = 'Berry Oat Bowl'
UNION ALL
SELECT r.recipe_id, i.ingredient_id, 60
FROM recipe r
JOIN ingredient i ON i.name = 'Blueberries'
WHERE r.name = 'Berry Oat Bowl'
UNION ALL
SELECT r.recipe_id, i.ingredient_id, 200
FROM recipe r
JOIN ingredient i ON i.name = 'Pork chop'
WHERE r.name = 'Cabbage Pork Bowl'
UNION ALL
SELECT r.recipe_id, i.ingredient_id, 120
FROM recipe r
JOIN ingredient i ON i.name = 'Cabbage'
WHERE r.name = 'Cabbage Pork Bowl'
UNION ALL
SELECT r.recipe_id, i.ingredient_id, 80
FROM recipe r
JOIN ingredient i ON i.name = 'Potato'
WHERE r.name = 'Cabbage Pork Bowl'
UNION ALL
SELECT r.recipe_id, i.ingredient_id, 50
FROM recipe r
JOIN ingredient i ON i.name = 'Carrot'
WHERE r.name = 'Cabbage Pork Bowl';

-- Map each recipe to one meal type
INSERT INTO recipe_meal_type (recipe_id, meal_type_id)
SELECT r.recipe_id, mt.meal_type_id
FROM recipe r
JOIN meal_type mt ON mt.name = 'Lunch'
WHERE r.name = 'Greek Chicken Salad'
UNION ALL
SELECT r.recipe_id, mt.meal_type_id
FROM recipe r
JOIN meal_type mt ON mt.name = 'Breakfast'
WHERE r.name = 'Veggie Omelet'
UNION ALL
SELECT r.recipe_id, mt.meal_type_id
FROM recipe r
JOIN meal_type mt ON mt.name = 'Dinner'
WHERE r.name = 'Beef Stir Fry'
UNION ALL
SELECT r.recipe_id, mt.meal_type_id
FROM recipe r
JOIN meal_type mt ON mt.name = 'Breakfast'
WHERE r.name = 'Berry Oat Bowl'
UNION ALL
SELECT r.recipe_id, mt.meal_type_id
FROM recipe r
JOIN meal_type mt ON mt.name = 'Dinner'
WHERE r.name = 'Cabbage Pork Bowl'
ON CONFLICT DO NOTHING;

-- Meal plan examples using the new recipes
INSERT INTO meal_plan (meal_date, meal_type_id, recipe_id, servings_planned) VALUES
    ('2026-11-12', (SELECT meal_type_id FROM meal_type WHERE name = 'Lunch'),
     (SELECT recipe_id FROM recipe WHERE name = 'Greek Chicken Salad'), 1),
    ('2026-11-13', (SELECT meal_type_id FROM meal_type WHERE name = 'Breakfast'),
     (SELECT recipe_id FROM recipe WHERE name = 'Veggie Omelet'), 2),
    ('2026-11-14', (SELECT meal_type_id FROM meal_type WHERE name = 'Dinner'),
     (SELECT recipe_id FROM recipe WHERE name = 'Beef Stir Fry'), 2),
    ('2026-11-15', (SELECT meal_type_id FROM meal_type WHERE name = 'Breakfast'),
     (SELECT recipe_id FROM recipe WHERE name = 'Berry Oat Bowl'), 1)
ON CONFLICT DO NOTHING;