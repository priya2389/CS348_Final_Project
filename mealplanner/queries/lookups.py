"""Queries that populate dropdowns and pickers.

Every list shown in the UI is built from these queries, never hard-coded.
"""
from sqlalchemy import text

from ..db import db

#FIRST
#SHOW QUERY "SELECT name FROM cuisine ORDER BY name"
def get_cuisine_names():
    rows = db.session.execute(text("SELECT name FROM cuisine ORDER BY name")).fetchall()
    return [row[0] for row in rows]

#SHOW QUERY "SELECT name FROM meal_type ORDER BY meal_type_id"
def get_meal_type_names():
    rows = db.session.execute(text("SELECT name FROM meal_type ORDER BY meal_type_id")).fetchall()
    return [row[0] for row in rows]


def get_ingredient_rows():
    rows = db.session.execute(
        text("SELECT ingredient_id, name, base_unit FROM ingredient ORDER BY name")
    ).mappings().all()
    return [
        {
            'ingredient_id': row['ingredient_id'],
            'name': row['name'],
            'base_unit': row['base_unit'],
        }
        for row in rows
    ]

#FOURTH
#refreshing the list of recipes each time to populate dropdown
#Query: "SELECT recipe_id, name FROM recipe ORDER BY name"%
def get_recipe_choices():
    return db.session.execute(
        text("SELECT recipe_id, name FROM recipe ORDER BY name")
    ).mappings().all()


def lookup_cuisine_id(name):
    cuisine_id = db.session.execute(
        text("SELECT cuisine_id FROM cuisine WHERE name = :name"),
        {"name": name},
    ).scalar_one_or_none()
    if cuisine_id is None:
        raise ValueError("Cuisine selection is invalid.")
    return cuisine_id


def lookup_meal_type_id(name):
    meal_type_id = db.session.execute(
        text("SELECT meal_type_id FROM meal_type WHERE name = :name"),
        {"name": name},
    ).scalar_one_or_none()
    if meal_type_id is None:
        raise ValueError("Meal type selection is invalid.")
    return meal_type_id


def ingredient_exists(ingredient_id):
    return db.session.execute(
        text("SELECT 1 FROM ingredient WHERE ingredient_id = :ingredient_id"),
        {"ingredient_id": ingredient_id},
    ).scalar_one_or_none() is not None
