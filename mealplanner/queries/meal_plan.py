"""Meal plan reads and writes.

There is a single recurring weekly schedule: every entry is shown on its weekday,
regardless of which calendar week its stored date falls in.
"""
from datetime import date, timedelta

from sqlalchemy import text

from ..db import db

WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


# ---------- reads ----------

def get_meal_plan_rows(start_date=None, end_date=None):
    sql = """
        SELECT
            mp.plan_id,
            mp.meal_date AS date,
            mt.name AS meal_type,
            r.recipe_id,
            r.name AS recipe,
            mp.servings_planned AS servings
        FROM meal_plan mp
        JOIN meal_type mt ON mt.meal_type_id = mp.meal_type_id
        JOIN recipe r ON r.recipe_id = mp.recipe_id
    """
    params = {}
    clauses = []

    if start_date:
        clauses.append("mp.meal_date >= :start_date")
        params["start_date"] = start_date
    if end_date:
        clauses.append("mp.meal_date <= :end_date")
        params["end_date"] = end_date

    if clauses:
        sql += " WHERE " + " AND ".join(clauses)

    sql += " ORDER BY EXTRACT(ISODOW FROM mp.meal_date), mt.meal_type_id, mp.plan_id"

    rows = db.session.execute(text(sql), params).mappings().all()
    return [
        {
            'plan_id': row['plan_id'],
            'date': str(row['date']),
            'day': row['date'].strftime('%A'),
            'meal_type': row['meal_type'],
            'recipe_id': row['recipe_id'],
            'recipe': row['recipe'],
            'servings': row['servings']
        }
        for row in rows
    ]


def get_meal_plan_entry(plan_id):
    row = db.session.execute(
        text(
            """
            SELECT mp.plan_id, mp.meal_date AS date, mt.name AS meal_type, mp.recipe_id, mp.servings_planned AS servings
            FROM meal_plan mp
            JOIN meal_type mt ON mt.meal_type_id = mp.meal_type_id
            WHERE mp.plan_id = :plan_id
            """
        ),
        {"plan_id": plan_id},
    ).mappings().one_or_none()

    if row is None:
        return None

    return {
        'plan_id': row['plan_id'],
        'date': str(row['date']),
        'meal_type': row['meal_type'],
        'recipe_id': row['recipe_id'],
        'servings': row['servings'],
    }


def get_weekly_schedule(meal_rows):
    """Group rows into {weekday: {meal_type: slot}} for the schedule grid."""
    schedule_map = {day: {} for day in WEEKDAYS}

    for row in meal_rows:
        try:
            weekday_name = date.fromisoformat(row['date']).strftime('%A')
        except (TypeError, ValueError):
            continue
        schedule_map.setdefault(weekday_name, {})[row['meal_type']] = {
            'recipe': row['recipe'],
            'plan_id': row['plan_id'],
            'servings': row['servings'],
        }

    return WEEKDAYS, schedule_map


def get_current_week_range(anchor_date=None):
    anchor = date.fromisoformat(anchor_date) if anchor_date else date.today()
    start_of_week = anchor - timedelta(days=anchor.weekday())
    end_of_week = start_of_week + timedelta(days=6)
    return start_of_week.isoformat(), end_of_week.isoformat()


# ---------- writes (caller commits) ----------

def set_weekly_slot(weekday, meal_type_id, recipe_id, servings):
    """Put a recipe in a weekday + meal slot, replacing whatever is already there."""
    day_index = WEEKDAYS.index(weekday)

    # Store the entry on the chosen weekday of the *current* week (Mon-Sun).
    week_start, _ = get_current_week_range()
    meal_date = (date.fromisoformat(week_start) + timedelta(days=day_index)).isoformat()

    db.session.execute(
        text(
            """
            DELETE FROM meal_plan
            WHERE EXTRACT(ISODOW FROM meal_date) = :dow
              AND meal_type_id = :meal_type_id
            """
        ),
        {"dow": day_index + 1, "meal_type_id": meal_type_id},
    )
    db.session.execute(
        text(
            """
            INSERT INTO meal_plan (meal_date, meal_type_id, recipe_id, servings_planned)
            VALUES (:meal_date, :meal_type_id, :recipe_id, :servings)
            """
        ),
        {
            "meal_date": meal_date,
            "meal_type_id": meal_type_id,
            "recipe_id": recipe_id,
            "servings": servings,
        },
    )


def update_meal_plan_entry(plan_id, meal_date, meal_type_id, recipe_id, servings):
    db.session.execute(
        text(
            """
            UPDATE meal_plan
            SET meal_date = :meal_date,
                meal_type_id = :meal_type_id,
                recipe_id = :recipe_id,
                servings_planned = :servings
            WHERE plan_id = :plan_id
            """
        ),
        {
            "meal_date": meal_date,
            "meal_type_id": meal_type_id,
            "recipe_id": recipe_id,
            "servings": servings,
            "plan_id": plan_id,
        },
    )

#SECOND
#Query: ""
def delete_meal_plan_entry(plan_id):
    db.session.execute(text("DELETE FROM meal_plan WHERE plan_id = :plan_id"), {"plan_id": plan_id})
