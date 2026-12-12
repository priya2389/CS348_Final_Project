from flask import Blueprint, abort, redirect, render_template, request, url_for

from sqlalchemy.exc import DBAPIError

from ..db import begin_serializable, db, is_conflict
from ..queries import lookups
from ..queries import recipes as recipe_queries
from ..validation import require_non_negative_int, require_positive_number, require_text

bp = Blueprint("recipes", __name__)


# ---------- form parsing (shared by add + edit) ----------

def parse_ingredient_selection(form):
    """Return [(ingredient_id, grams), ...] from the ingredient picker."""
    selected_ids = form.getlist("ingredient_ids")
    selected_grams = form.getlist("ingredient_grams")
    if not selected_ids:
        raise ValueError("Select at least one ingredient.")
    if len(selected_ids) != len(selected_grams):
        raise ValueError("Each selected ingredient must include a grams value.")

    ingredient_rows = []
    seen = set()
    for id_value, grams_value in zip(selected_ids, selected_grams):
        ingredient_id = require_non_negative_int(id_value, "Ingredient", minimum=1)
        if ingredient_id in seen:
            continue
        seen.add(ingredient_id)
        if not lookups.ingredient_exists(ingredient_id):
            raise ValueError("Selected ingredient is invalid.")
        quantity = require_positive_number(grams_value, f"Grams for ingredient {ingredient_id}", minimum=0.01)
        ingredient_rows.append((ingredient_id, quantity))

    return ingredient_rows


def parse_recipe_form(form, current=None):
    """Validate the recipe form. `current` supplies defaults when editing."""
    current = current or {}
    return {
        "name": require_text(form.get("name", current.get("name")), "Recipe name", max_length=100),
        "cuisine_id": lookups.lookup_cuisine_id(form.get("cuisine", current.get("cuisine"))),
        "prep_minutes": require_non_negative_int(form.get("prep_minutes", current.get("prep_minutes", 0)), "Prep minutes"),
        "cook_minutes": require_non_negative_int(form.get("cook_minutes", current.get("cook_minutes", 0)), "Cook minutes"),
        "servings": require_non_negative_int(form.get("servings", current.get("servings", 1)), "Servings", minimum=1),
        "meal_type_id": lookups.lookup_meal_type_id(form.get("meal_type", current.get("meal_type"))),
        "ingredients": parse_ingredient_selection(form),
    }


# ---------- routes ----------

@bp.route("/recipes")
def list_recipes():
    cuisine_filter = request.args.get("cuisine", "All")
    meal_type_filter = request.args.get("meal_type", "All")

    # Dropdown options come from the database.
    cuisine_options = lookups.get_cuisine_names()
    meal_type_options = lookups.get_meal_type_names()

    return render_template(
        'recipes.html',
        cuisines=["All"] + cuisine_options,
        meal_types=["All"] + meal_type_options,
        cuisine_options=cuisine_options,
        meal_type_options=meal_type_options,
        recipes=recipe_queries.get_recipe_rows(cuisine_filter, meal_type_filter),
        ingredient_rows=lookups.get_ingredient_rows(),
        selected_cuisine=cuisine_filter,
        selected_meal_type=meal_type_filter,
    )


@bp.post("/recipes/add")
def add_recipe():
    try:
        begin_serializable()
        data = parse_recipe_form(request.form)
        instructions = (request.form.get("instructions") or "").strip() or None

        recipe_id = recipe_queries.insert_recipe(
            data["name"], data["cuisine_id"], data["prep_minutes"],
            data["cook_minutes"], data["servings"], instructions,
        )
        recipe_queries.set_recipe_meal_type(recipe_id, data["meal_type_id"])
        recipe_queries.set_recipe_ingredients(recipe_id, data["ingredients"])
        db.session.commit()
    except ValueError as exc:
        db.session.rollback()
        return str(exc), 400
    except DBAPIError as exc:
        db.session.rollback()
        if is_conflict(exc):
            return "Someone else changed this at the same time. Please try again.", 409
        raise

    return redirect(url_for('recipes.list_recipes'))


@bp.route("/recipes/edit/<int:recipe_id>", methods=["GET", "POST"])
def edit_recipe(recipe_id):
    recipe = recipe_queries.get_recipe_by_id(recipe_id)
    if recipe is None:
        abort(404)

    if request.method == "POST":
        try:
            begin_serializable()
            data = parse_recipe_form(request.form, current=recipe)

            recipe_queries.update_recipe(
                recipe_id, data["name"], data["cuisine_id"], data["prep_minutes"],
                data["cook_minutes"], data["servings"],
            )
            recipe_queries.set_recipe_meal_type(recipe_id, data["meal_type_id"])
            recipe_queries.set_recipe_ingredients(recipe_id, data["ingredients"])
            db.session.commit()
        except ValueError as exc:
            db.session.rollback()
            return str(exc), 400
        except DBAPIError as exc:
            db.session.rollback()
            if is_conflict(exc):
                return "Someone else changed this at the same time. Please try again.", 409
            raise

        return redirect(url_for('recipes.list_recipes'))

    return render_template(
        'edit_recipe.html',
        recipe=recipe,
        cuisines=lookups.get_cuisine_names(),
        meal_types=lookups.get_meal_type_names(),
        ingredient_rows=lookups.get_ingredient_rows(),
        ingredient_map={item['ingredient_id']: item['quantity'] for item in recipe['ingredients']},
    )


@bp.post("/recipes/delete/<int:recipe_id>")
def delete_recipe(recipe_id):
    recipe_queries.delete_recipe(recipe_id)
    db.session.commit()
    return redirect(url_for('recipes.list_recipes'))
