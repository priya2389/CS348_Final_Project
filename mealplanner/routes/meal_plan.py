from datetime import date

from flask import Blueprint, abort, redirect, render_template, request, url_for

from sqlalchemy.exc import DBAPIError

from ..db import begin_serializable, db, is_conflict
from ..queries import lookups
from ..queries import meal_plan as plan_queries
from ..queries.recipes import recipe_exists
from ..validation import require_non_negative_int

bp = Blueprint("meal_plan", __name__)


@bp.route("/meal-plan")
def show_schedule():
    meal_rows = plan_queries.get_meal_plan_rows()
    schedule_days, schedule_map = plan_queries.get_weekly_schedule(meal_rows)

    return render_template(
        'meal_plan.html',
        meal_types=lookups.get_meal_type_names(),
        meal_rows=meal_rows,
        schedule_days=schedule_days,
        schedule_map=schedule_map,
    )


@bp.route("/meal-plan/add", methods=["GET", "POST"])
def add_entry():
    if request.method == "POST":
        try:
            begin_serializable()
            selected_day = request.form.get("meal_day")
            if not selected_day:
                raise ValueError("A day of week is required.")
            if selected_day not in plan_queries.WEEKDAYS:
                raise ValueError("Day of week is invalid.")

            meal_type_id = lookups.lookup_meal_type_id(request.form.get("meal_type", "Dinner"))

            recipe_id_value = request.form.get("recipe_id")
            if not recipe_id_value:
                raise ValueError("Please select a recipe.")
            recipe_id = require_non_negative_int(recipe_id_value, "Recipe", minimum=1)
            servings = require_non_negative_int(request.form.get("servings_planned", 1), "Servings planned", minimum=1)
            if not recipe_exists(recipe_id):
                raise ValueError("Selected recipe does not exist.")

            plan_queries.set_weekly_slot(selected_day, meal_type_id, recipe_id, servings)
            db.session.commit()
        except ValueError as exc:
            db.session.rollback()
            return str(exc), 400
        except DBAPIError as exc:
            db.session.rollback()
            if is_conflict(exc):
                return "Someone else changed this at the same time. Please try again.", 409
            raise

        return redirect(url_for('meal_plan.show_schedule'))

    return render_template(
        'add_meal_plan.html',
        meal_types=lookups.get_meal_type_names(),
        recipe_rows=lookups.get_recipe_choices(),
        selected_day=request.args.get("meal_day") or "Monday",
        selected_meal_type=request.args.get("meal_type") or "Dinner",
    )


@bp.route("/meal-plan/edit/<int:plan_id>", methods=["GET", "POST"])
def edit_entry(plan_id):
    entry = plan_queries.get_meal_plan_entry(plan_id)
    if entry is None:
        abort(404)

    if request.method == "POST":
        try:
            begin_serializable()
            meal_date = request.form.get("meal_date")
            if not meal_date:
                raise ValueError("Meal date is required.")
            date.fromisoformat(meal_date)

            meal_type_id = lookups.lookup_meal_type_id(request.form.get("meal_type", entry['meal_type']))
            recipe_id = require_non_negative_int(request.form.get("recipe_id", entry['recipe_id']), "Recipe", minimum=1)
            servings = require_non_negative_int(request.form.get("servings_planned", entry['servings']), "Servings planned", minimum=1)

            plan_queries.update_meal_plan_entry(plan_id, meal_date, meal_type_id, recipe_id, servings)
            db.session.commit()
        except ValueError as exc:
            db.session.rollback()
            return str(exc), 400
        except DBAPIError as exc:
            db.session.rollback()
            if is_conflict(exc):
                return "Someone else changed this at the same time. Please try again.", 409
            raise

        return redirect(url_for('meal_plan.show_schedule'))

    return render_template(
        'edit_meal_plan.html',
        entry=entry,
        meal_types=lookups.get_meal_type_names(),
        recipe_rows=lookups.get_recipe_choices(),
    )


@bp.post("/meal-plan/delete/<int:plan_id>")
def delete_entry(plan_id):
    plan_queries.delete_meal_plan_entry(plan_id)
    db.session.commit()
    return redirect(url_for('meal_plan.show_schedule'))
