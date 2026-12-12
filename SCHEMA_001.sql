CREATE TABLE cuisine (
    cuisine_id SERIAL PRIMARY KEY,
    name VARCHAR(50) NOT NULL UNIQUE
);

CREATE TABLE meal_type (
    meal_type_id SERIAL PRIMARY KEY,
    name VARCHAR(20) NOT NULL UNIQUE
);

CREATE TABLE ingredient (
    ingredient_id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    base_unit VARCHAR(20) NOT NULL,
    calories_per_unit NUMERIC(8,2) NOT NULL DEFAULT 0 CHECK (calories_per_unit >= 0),
    protein_g_per_unit NUMERIC(8,2) NOT NULL DEFAULT 0 CHECK (protein_g_per_unit >= 0),
    carbs_g_per_unit NUMERIC(8,2) NOT NULL DEFAULT 0 CHECK (carbs_g_per_unit >= 0),
    fat_g_per_unit NUMERIC(8,2) NOT NULL DEFAULT 0 CHECK (fat_g_per_unit >= 0)
);

CREATE TABLE recipe (
    recipe_id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    cuisine_id INT NOT NULL REFERENCES cuisine(cuisine_id) ON DELETE RESTRICT,
    prep_minutes INT NOT NULL DEFAULT 0 CHECK (prep_minutes >= 0),
    cook_minutes INT NOT NULL DEFAULT 0 CHECK (cook_minutes >= 0),
    servings INT NOT NULL CHECK (servings > 0),
    instructions TEXT
);

CREATE TABLE recipe_ingredient (
    recipe_id INT NOT NULL REFERENCES recipe(recipe_id) ON DELETE CASCADE,
    ingredient_id INT NOT NULL REFERENCES ingredient(ingredient_id) ON DELETE RESTRICT,
    quantity NUMERIC(8,2) NOT NULL CHECK (quantity > 0),
    PRIMARY KEY (recipe_id, ingredient_id)
);

CREATE TABLE recipe_meal_type (
    recipe_id INT NOT NULL REFERENCES recipe(recipe_id) ON DELETE CASCADE,
    meal_type_id INT NOT NULL REFERENCES meal_type(meal_type_id) ON DELETE RESTRICT,
    PRIMARY KEY (recipe_id, meal_type_id)
);

CREATE TABLE meal_plan (
    plan_id SERIAL PRIMARY KEY,
    meal_date DATE NOT NULL,
    meal_type_id INT NOT NULL REFERENCES meal_type(meal_type_id) ON DELETE RESTRICT,
    recipe_id INT NOT NULL REFERENCES recipe(recipe_id) ON DELETE CASCADE,
    servings_planned NUMERIC(4,1) NOT NULL DEFAULT 1 CHECK (servings_planned > 0)
);

CREATE INDEX idx_meal_plan_date ON meal_plan(meal_date);
CREATE INDEX idx_meal_plan_recipe ON meal_plan(recipe_id);
CREATE INDEX idx_recipe_cuisine ON recipe(cuisine_id);
CREATE INDEX idx_recipe_ingr_ingredient ON recipe_ingredient(ingredient_id);
CREATE INDEX idx_recipe_meal_type_meal_type ON recipe_meal_type(meal_type_id);

INSERT INTO meal_type (name) VALUES
    ('Breakfast'),
    ('Lunch'),
    ('Dinner');
