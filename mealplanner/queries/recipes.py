"""Recipe reads (report + edit form) and writes (insert / update / delete)."""
from sqlalchemy import text

from ..db import db

# Single meal type shown per recipe (lowest meal_type_id).
_FIRST_MEAL_TYPE_SQL = """
    (
        SELECT mt.name
        FROM recipe_meal_type rmt
        JOIN meal_type mt ON mt.meal_type_id = rmt.meal_type_id
        WHERE rmt.recipe_id = r.recipe_id
        ORDER BY mt.meal_type_id
        LIMIT 1
    ) AS meal_type
"""


# ---------- reads ----------

def get_recipe_rows(cuisine_filter="All", meal_type_filter="All"):
    """Recipe report, optionally filtered by cuisine and/or meal type."""
    sql = f"""
        SELECT
            r.recipe_id AS id,
            r.name,
            c.name AS cuisine,
            (r.prep_minutes + r.cook_minutes) AS total_time,
            r.servings,
            COALESCE(STRING_AGG(DISTINCT i.name, ', ' ORDER BY i.name), '') AS ingredients,
            {_FIRST_MEAL_TYPE_SQL}
        FROM recipe r
        JOIN cuisine c ON c.cuisine_id = r.cuisine_id
        LEFT JOIN recipe_ingredient ri ON ri.recipe_id = r.recipe_id
        LEFT JOIN ingredient i ON i.ingredient_id = ri.ingredient_id
    """
    params = {}
    clauses = []

    if cuisine_filter != "All":
        clauses.append("c.name = :cuisine")
        params["cuisine"] = cuisine_filter

    if meal_type_filter != "All":
        clauses.append("""
            EXISTS (
                SELECT 1
                FROM recipe_meal_type rmt
                JOIN meal_type mt ON mt.meal_type_id = rmt.meal_type_id
                WHERE rmt.recipe_id = r.recipe_id
                  AND mt.name = :meal_type
            )
        """)
        params["meal_type"] = meal_type_filter

    if clauses:
        sql += " WHERE " + " AND ".join(clauses)

    sql += " GROUP BY r.recipe_id, r.name, c.name, r.prep_minutes, r.cook_minutes, r.servings ORDER BY r.recipe_id"
    rows = db.session.execute(text(sql), params).mappings().all()
    return [
        {
            'id': row['id'],
            'name': row['name'],
            'cuisine': row['cuisine'],
            'total_time': row['total_time'],
            'calories': 0,
            'protein': 0,
            'meal_type': row['meal_type'],
            'ingredients': row['ingredients'],
            'servings': row['servings']
        }
        for row in rows
    ]


def get_recipe_ingredient_rows(recipe_id):
    rows = db.session.execute(
        text(
            """
            SELECT ri.ingredient_id, i.name AS ingredient_name, ri.quantity, i.base_unit
            FROM recipe_ingredient ri
            JOIN ingredient i ON i.ingredient_id = ri.ingredient_id
            WHERE ri.recipe_id = :recipe_id
            ORDER BY i.name
            """
        ),
        {"recipe_id": recipe_id},
    ).mappings().all()
    return [
        {
            'ingredient_id': row['ingredient_id'],
            'name': row['ingredient_name'],
            'quantity': row['quantity'],
            'base_unit': row['base_unit'],
        }
        for row in rows
    ]


def get_recipe_by_id(recipe_id):
    row = db.session.execute(
        text(
            f"""
            SELECT
                r.recipe_id AS id,
                r.name,
                c.name AS cuisine,
                r.prep_minutes,
                r.cook_minutes,
                r.servings,
                {_FIRST_MEAL_TYPE_SQL}
            FROM recipe r
            JOIN cuisine c ON c.cuisine_id = r.cuisine_id
            WHERE r.recipe_id = :recipe_id
            """
        ),
        {"recipe_id": recipe_id},
    ).mappings().one_or_none()

    if row is None:
        return None

    ingredients = get_recipe_ingredient_rows(recipe_id)
    return {
        'id': row['id'],
        'name': row['name'],
        'cuisine': row['cuisine'],
        'prep_minutes': row['prep_minutes'],
        'cook_minutes': row['cook_minutes'],
        'servings': row['servings'],
        'meal_type': row['meal_type'],
        'total_time': row['prep_minutes'] + row['cook_minutes'],
        'ingredients': ingredients,
        'ingredient_ids': [item['ingredient_id'] for item in ingredients],
    }


def recipe_exists(recipe_id):
    return db.session.execute(
        text("SELECT 1 FROM recipe WHERE recipe_id = :recipe_id"),
        {"recipe_id": recipe_id},
    ).scalar_one_or_none() is not None


# ---------- writes (caller commits) ----------

#THIRD
#Query is below, values given from the user entering 
def insert_recipe(name, cuisine_id, prep_minutes, cook_minutes, servings, instructions):
    return db.session.execute(
        text(
            """
            INSERT INTO recipe (name, cuisine_id, prep_minutes, cook_minutes, servings, instructions)
            VALUES (:name, :cuisine_id, :prep_minutes, :cook_minutes, :servings, :instructions)
            RETURNING recipe_id
            """
        ),
        {
            "name": name,
            "cuisine_id": cuisine_id,
            "prep_minutes": prep_minutes,
            "cook_minutes": cook_minutes,
            "servings": servings,
            "instructions": instructions,
        },
    ).scalar_one()


def update_recipe(recipe_id, name, cuisine_id, prep_minutes, cook_minutes, servings):
    db.session.execute(
        text(
            """
            UPDATE recipe
            SET name = :name,
                cuisine_id = :cuisine_id,
                prep_minutes = :prep_minutes,
                cook_minutes = :cook_minutes,
                servings = :servings
            WHERE recipe_id = :recipe_id
            """
        ),
        {
            "name": name,
            "cuisine_id": cuisine_id,
            "prep_minutes": prep_minutes,
            "cook_minutes": cook_minutes,
            "servings": servings,
            "recipe_id": recipe_id,
        },
    )


def set_recipe_meal_type(recipe_id, meal_type_id):
    """Replace the recipe's meal type link."""
    db.session.execute(
        text("DELETE FROM recipe_meal_type WHERE recipe_id = :recipe_id"),
        {"recipe_id": recipe_id},
    )
    db.session.execute(
        text("INSERT INTO recipe_meal_type (recipe_id, meal_type_id) VALUES (:recipe_id, :meal_type_id)"),
        {"recipe_id": recipe_id, "meal_type_id": meal_type_id},
    )


def set_recipe_ingredients(recipe_id, ingredient_rows):
    """Replace the recipe's ingredients with [(ingredient_id, quantity), ...]."""
    db.session.execute(
        text("DELETE FROM recipe_ingredient WHERE recipe_id = :recipe_id"),
        {"recipe_id": recipe_id},
    )
    for ingredient_id, quantity in ingredient_rows:
        db.session.execute(
            text(
                """
                INSERT INTO recipe_ingredient (recipe_id, ingredient_id, quantity)
                VALUES (:recipe_id, :ingredient_id, :quantity)
                """
            ),
            {"recipe_id": recipe_id, "ingredient_id": ingredient_id, "quantity": quantity},
        )


def delete_recipe(recipe_id):
    # ON DELETE CASCADE removes recipe_ingredient, recipe_meal_type and meal_plan rows.
    db.session.execute(text("DELETE FROM recipe WHERE recipe_id = :recipe_id"), {"recipe_id": recipe_id})
