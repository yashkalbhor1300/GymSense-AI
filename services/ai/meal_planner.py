"""
Structured 7-day meal plan generation for GymSense AI.

The AI suggests foods and portions only.
Python calculates protein and costs using the deterministic nutrition module.
Food prices are always supplied by the user.
"""

import json

from services.ai.coach import get_groq_client, MODEL_NAME
from services.ai.nutrition import FOODS, MEALS


DAYS = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday",
]

ANIMAL_PRODUCTS = {
    "Egg (large)",
    "Milk",
    "Paneer",
    "Plain curd",
    "Buttermilk",
}


def get_allowed_foods(diet):
    """Return foods compatible with the selected dietary preference."""

    allowed = list(FOODS.keys())

    if diet == "Vegetarian (No Eggs)":
        allowed = [
            food for food in allowed
            if food != "Egg (large)"
        ]

    elif diet == "Vegan":
        allowed = [
            food for food in allowed
            if food not in ANIMAL_PRODUCTS
        ]

    return allowed


def validate_meal_plan(plan, diet):
    """Validate the AI response before displaying it."""

    if not isinstance(plan, dict):
        raise ValueError("The AI response is not a valid JSON object.")

    days = plan.get("days")

    if not isinstance(days, list) or len(days) != 7:
        raise ValueError("The meal planner must return exactly 7 days.")

    allowed_foods = set(get_allowed_foods(diet))
    validated_days = []

    for index, day_data in enumerate(days):
        if not isinstance(day_data, dict):
            raise ValueError(f"Invalid data for {DAYS[index]}.")

        meals = day_data.get("meals")

        if not isinstance(meals, list) or len(meals) < 3:
            raise ValueError(
                f"{DAYS[index]} must contain at least 3 meals."
            )

        validated_meals = []

        for meal_data in meals:
            if not isinstance(meal_data, dict):
                raise ValueError("Invalid meal information in the plan.")

            meal_name = meal_data.get("meal")

            if meal_name not in MEALS:
                raise ValueError(
                    f"Unknown meal category: {meal_name}"
                )

            items = meal_data.get("items")

            if not isinstance(items, list) or not items:
                raise ValueError(
                    f"{meal_name} must contain at least one food."
                )

            validated_items = []

            for item in items:
                if not isinstance(item, dict):
                    raise ValueError("Invalid food item in the plan.")

                food_name = item.get("food")

                if food_name not in allowed_foods:
                    raise ValueError(
                        f"Food '{food_name}' is unknown or incompatible "
                        f"with the selected diet."
                    )

                try:
                    quantity = float(item.get("quantity"))
                except (TypeError, ValueError):
                    raise ValueError(
                        f"Invalid quantity for {food_name}."
                    )

                if quantity <= 0 or quantity > 5000:
                    raise ValueError(
                        f"Unreasonable quantity for {food_name}: "
                        f"{quantity}"
                    )

                validated_items.append({
                    "food": food_name,
                    "quantity": quantity,
                })

            validated_meals.append({
                "meal": meal_name,
                "items": validated_items,
            })

        validated_days.append({
            "day": DAYS[index],
            "meals": validated_meals,
        })

    return {"days": validated_days}


def generate_7_day_meal_plan(profile):
    """
    Generate a structured 7-day plan.

    No protein values or food prices are accepted from the AI.
    """

    if not isinstance(profile, dict):
        raise ValueError("A valid fitness profile is required.")

    diet = profile.get("diet", "Vegetarian + Eggs")
    allowed_foods = get_allowed_foods(diet)

    food_reference = {}

    for food_name in allowed_foods:
        food = FOODS[food_name]
        food_reference[food_name] = {
            "quantity_unit": food["unit"],
            "reference_quantity": food["basis"],
        }

    client = get_groq_client()

    system_prompt = """
You are an Indian nutrition meal-planning assistant.

Create practical, affordable Indian meals using ONLY the supplied
canonical food names.

STRICT RULES:
1. Return valid JSON only. Do not use Markdown.
2. Return exactly seven days in the requested order.
3. Each day must contain at least three meals.
4. Use only the exact food names supplied in the food reference.
5. Do not include foods that conflict with the user's diet.
6. Do not include soy chunks, tofu, meat, fish or other foods that
   are not in the supplied food reference.
7. Do not invent protein values, calorie values or food prices.
8. Do not include cost or protein fields in the JSON.
9. Quantities must be numeric and positive.
10. Use realistic quantities and familiar Indian meal combinations.
11. Spread food across breakfast, mid-morning, lunch,
    afternoon snack and dinner where practical.
12. Use the user's budget as a planning constraint, but do not claim
    that the plan meets the budget. Python will check costs later.
13. Do not recommend extreme calorie restriction or unsafe dieting.

QUANTITY UNITS:
- Egg (large): number of eggs
- Milk: millilitres
- Banana (medium): number of pieces
- Every other food: grams

OUTPUT FORMAT:
{
  "days": [
    {
      "day": "Monday",
      "meals": [
        {
          "meal": "Breakfast",
          "items": [
            {
              "food": "Milk",
              "quantity": 250
            }
          ]
        }
      ]
    }
  ]
}

Use these meal category names exactly:
Breakfast, Mid-morning, Lunch, Afternoon snack, Dinner, Other.
"""

    user_prompt = f"""
Create a 7-day Indian meal plan using this profile:

Fitness goal: {profile.get("goal")}
Experience: {profile.get("experience")}
Age: {profile.get("age")}
Body weight (kg): {profile.get("weight")}
Workout days per week: {profile.get("days")}
Dietary preference: {diet}
Daily food budget (INR): {profile.get("food_budget")}

Available canonical foods and their quantity units:
{json.dumps(food_reference, ensure_ascii=False, indent=2)}

Days in order:
{json.dumps(DAYS)}

Return only the JSON object. Do not calculate or include protein or prices.
"""

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.2,
        max_completion_tokens=6000,
        response_format={"type": "json_object"},
    )

    content = response.choices[0].message.content

    if not content:
        raise ValueError("The AI returned an empty meal plan.")

    try:
        plan = json.loads(content)
    except json.JSONDecodeError as error:
        raise ValueError(
            "The AI returned invalid JSON. Please try generating again."
        ) from error

    return validate_meal_plan(plan, diet)