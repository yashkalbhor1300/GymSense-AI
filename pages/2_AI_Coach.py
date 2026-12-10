
import pandas as pd
import streamlit as st

from services.ai.coach import generate_coach_response
from services.ai.meal_planner import (
    generate_7_day_meal_plan,
    get_allowed_foods,
)
from services.ai.nutrition import (
    FOODS,
    MEALS,
    calculate_daily_totals,
)

st.set_page_config(
    page_title="AI Coach | GymSense AI",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 GymSense AI Coach")
st.write(
    "Your personal AI fitness assistant. "
    "Get workout plans, exercise recommendations and nutrition guidance."
)

# ---------------------------------------------------------
# SESSION STATE
# ---------------------------------------------------------

if "coach_messages" not in st.session_state:
    st.session_state.coach_messages = []

if "meal_plan" not in st.session_state:
    st.session_state.meal_plan = None

if "meal_plan_version" not in st.session_state:
    st.session_state.meal_plan_version = 0

# ---------------------------------------------------------
# FITNESS PROFILE
# ---------------------------------------------------------

st.sidebar.header("🏋️ Your Fitness Profile")

goal = st.sidebar.selectbox(
    "Fitness Goal",
    [
        "Build Muscle",
        "Lose Weight",
        "Improve Strength",
        "Improve Fitness",
        "General Fitness"
    ]
)

experience = st.sidebar.selectbox(
    "Experience Level",
    ["Beginner", "Intermediate", "Advanced"]
)

age = st.sidebar.number_input(
    "Age",
    min_value=13,
    max_value=100,
    value=22
)

weight = st.sidebar.number_input(
    "Body Weight (kg) — Optional",
    min_value=0.0,
    max_value=300.0,
    value=60.0,
    step=0.5,
    help="Enter your current weight, or 0 if unknown."
)

days = st.sidebar.selectbox(
    "Workout Days Per Week",
    [2, 3, 4, 5, 6, 7],
    index=0
)

equipment = st.sidebar.selectbox(
    "Available Equipment",
    [
        "No Equipment",
        "Dumbbells",
        "Resistance Bands",
        "Full Gym"
    ]
)

st.sidebar.divider()
st.sidebar.subheader("🥗 Nutrition Preferences")

diet = st.sidebar.selectbox(
    "Dietary Preference",
    [
        "Vegetarian + Eggs",
        "Vegetarian (No Eggs)",
        "Vegan",
        "Non-Vegetarian"
    ]
)

food_budget = st.sidebar.number_input(
    "Daily Food Budget (₹)",
    min_value=30,
    max_value=2000,
    value=150,
    step=10,
    help="Your approximate daily budget for food."
)

profile = {
    "goal": goal,
    "experience": experience,
    "age": age,
    "weight": weight if weight > 0 else None,
    "days": days,
    "equipment": equipment,
    "diet": diet,
    "food_budget": food_budget
}

st.sidebar.caption(
    "Your current profile is used to personalize AI Coach responses."
)

st.sidebar.divider()

if st.sidebar.button("🗑️ Clear Chat", use_container_width=True):
    st.session_state.coach_messages = []
    st.rerun()

# ---------------------------------------------------------
# TABS
# ---------------------------------------------------------

chat_tab, planner_tab = st.tabs([
    "💬 AI Fitness Chat",
    "🥗 7-Day Budget Meal Planner"
])

# =========================================================
# TAB 1 — AI CHAT
# =========================================================

with chat_tab:

    st.subheader("What can I help you with?")

    col1, col2, col3 = st.columns(3)

    with col1:
        if st.button("💪 Create Workout Plan", use_container_width=True):
            st.session_state.coach_prompt = (
                "Create a complete beginner-friendly weekly workout plan "
                "based on my profile. Include exercises, sets, reps, rest, "
                "warm-up, cool-down, recovery and safe progression. "
                "Respect my available equipment."
            )

    with col2:
        if st.button("🏃 Exercise Suggestions", use_container_width=True):
            st.session_state.coach_prompt = (
                "Recommend safe exercises based on my fitness goal, "
                "experience and available equipment. Explain any training "
                "limitations caused by my equipment."
            )

    with col3:
        if st.button("🥗 Nutrition Guidance", use_container_width=True):
            st.session_state.coach_prompt = (
                "Give me general nutrition guidance based on my dietary "
                "preference and daily food budget. Explain how to build "
                "balanced meals. Do not invent food prices."
            )

    st.divider()

    for message in st.session_state.coach_messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    prompt = st.chat_input("Ask your AI fitness coach...")

    if "coach_prompt" in st.session_state:
        prompt = st.session_state.pop("coach_prompt")

    if prompt:
        previous_history = st.session_state.coach_messages.copy()

        st.session_state.coach_messages.append({
            "role": "user",
            "content": prompt
        })

        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Your AI Coach is thinking..."):
                try:
                    answer = generate_coach_response(
                        message=prompt,
                        profile=profile,
                        chat_history=previous_history
                    )

                    st.markdown(answer)

                    st.session_state.coach_messages.append({
                        "role": "assistant",
                        "content": answer
                    })

                except Exception as error:
                    st.error(f"Unable to generate a response: {error}")

# =========================================================
# TAB 2 — 7-DAY AI BUDGET MEAL PLANNER
# =========================================================

with planner_tab:

    st.subheader("🥗 Your 7-Day Indian Meal Plan")

    st.write(
        "Generate a weekly meal plan using your fitness profile. "
        "Edit food portions and enter actual food prices to calculate "
        "protein and check your budget."
    )

    st.info(
        "Protein is calculated by Python from the food reference database. "
        "Costs are calculated only from prices you enter."
    )

    if profile["weight"] is None:
        st.warning(
            "Enter your body weight in the sidebar to generate a meal plan "
            "with a weight-based protein target."
        )

    if st.button(
        "✨ Generate 7-Day Meal Plan",
        type="primary",
        use_container_width=True,
        disabled=profile["weight"] is None
    ):
        with st.spinner("Creating your personalized 7-day meal plan..."):
            try:
                generated_plan = generate_7_day_meal_plan(profile)

                st.session_state.meal_plan = generated_plan
                st.session_state.meal_plan_version += 1

                st.success("Your 7-day meal plan is ready!")
                st.rerun()

            except Exception as error:
                st.error(f"Unable to generate your meal plan: {error}")

    # -----------------------------------------------------
    # FOOD PRICE INPUTS
    # -----------------------------------------------------

    if st.session_state.meal_plan is not None:

        st.divider()
        st.subheader("💰 Enter Your Actual Food Prices")

        st.caption(
            "Enter the price for each reference quantity shown. "
            "Leave unknown prices blank. Budget verification will remain "
            "incomplete if any food price is missing."
        )

        prices = {}

        with st.expander("Edit food prices", expanded=True):

            food_names = list(FOODS.keys())
            price_columns = st.columns(2)

            for index, food_name in enumerate(food_names):

                food_data = FOODS[food_name]

                price_label = (
                    f"{food_name} — ₹ per "
                    f"{food_data['basis']} {food_data['unit']}"
                )

                with price_columns[index % 2]:

                    price_text = st.text_input(
                        price_label,
                        key=f"meal_price_{food_name}",
                        placeholder="Enter actual price"
                    )

                    if price_text.strip():
                        try:
                            price_value = float(price_text)

                            if price_value < 0:
                                st.error(
                                    f"Price cannot be negative: {food_name}"
                                )
                            else:
                                prices[food_name] = price_value

                        except ValueError:
                            st.error(
                                f"Enter a valid price for {food_name}."
                            )

        st.divider()
        st.subheader("📅 Edit Your Daily Meals")

        plan = st.session_state.meal_plan
        version = st.session_state.meal_plan_version

        weekly_protein = []
        days_within_budget = 0
        days_with_incomplete_prices = 0

        for day_index, day_data in enumerate(plan["days"]):

            day_name = day_data["day"]
            initial_rows = []

            for meal_data in day_data["meals"]:
                for item in meal_data["items"]:
                    initial_rows.append({
                        "Meal": meal_data["meal"],
                        "Food": item["food"],
                        "Quantity": float(item["quantity"])
                    })

            with st.expander(
                f"📆 {day_name}",
                expanded=(day_index == 0)
            ):

                original_df = pd.DataFrame(
                    initial_rows,
                    columns=["Meal", "Food", "Quantity"]
                )

                edited_df = st.data_editor(
                    original_df,
                    key=f"meal_editor_{version}_{day_index}",
                    use_container_width=True,
                    hide_index=True,
                    num_rows="dynamic",
                    column_config={
                        "Meal": st.column_config.SelectboxColumn(
                            "Meal",
                            options=MEALS,
                            required=True
                        ),
                        "Food": st.column_config.SelectboxColumn(
                            "Food",
                            options=get_allowed_foods(diet),
                            required=True
                        ),
                        "Quantity": st.column_config.NumberColumn(
                            "Quantity",
                            min_value=0.1,
                            max_value=5000.0,
                            step=1.0,
                            required=True
                        )
                    }
                )

                entries = []

                for _, row in edited_df.iterrows():

                    food_name = row["Food"]
                    meal_name = row["Meal"]
                    quantity = row["Quantity"]

                    if pd.isna(food_name) or pd.isna(meal_name):
                        continue

                    if pd.isna(quantity) or float(quantity) <= 0:
                        continue

                    entry = {
                        "food": food_name,
                        "meal": meal_name,
                        "quantity": float(quantity)
                    }

                    if food_name in prices:
                        entry["price_per_basis"] = prices[food_name]

                    entries.append(entry)

                try:
                    totals = calculate_daily_totals(
                        entries=entries,
                        body_weight_kg=profile["weight"],
                        daily_budget=food_budget
                    )

                    protein = totals["total_protein_g"]
                    cost = totals["known_cost"]

                    weekly_protein.append(protein)

                    metric1, metric2, metric3 = st.columns(3)

                    with metric1:
                        st.metric("Protein", f"{protein:.1f} g")

                    with metric2:
                        st.metric("Known priced items", f"₹{cost:.2f}")

                    with metric3:
                        st.metric(
                            "Protein status",
                            totals["protein_status"]
                        )

                    st.caption(
                        f"Reference protein range: "
                        f"{totals['lower_target_g']}–"
                        f"{totals['upper_target_g']} g/day"
                    )

                    if totals["budget_status"] == "Within entered budget":
                        st.success(
                            f"Within ₹{food_budget} based on all entered prices."
                        )
                        days_within_budget += 1

                    elif totals["budget_status"] == "Over entered budget":
                        st.warning(
                            f"Over the ₹{food_budget} daily budget."
                        )

                    elif totals["budget_status"].startswith("Incomplete"):
                        st.warning(
                            "Budget check incomplete. Enter prices for "
                            f"all foods used. Missing prices: "
                            f"{totals['missing_prices']}."
                        )
                        days_with_incomplete_prices += 1

                    elif totals["budget_status"] == "No foods entered":
                        st.info("Add foods to calculate daily totals.")

                    meal_summary = pd.DataFrame([
                        {
                            "Meal": meal_name,
                            "Protein (g)": round(protein_value, 1)
                        }
                        for meal_name, protein_value
                        in totals["meal_totals"].items()
                        if protein_value > 0
                    ])

                    if not meal_summary.empty:
                        st.write("**Protein by meal**")
                        st.dataframe(
                            meal_summary,
                            hide_index=True,
                            use_container_width=True
                        )

                except Exception as error:
                    st.error(
                        f"Could not calculate this day's totals: {error}"
                    )

        # -------------------------------------------------
        # WEEKLY SUMMARY
        # -------------------------------------------------

        st.divider()
        st.subheader("📊 Weekly Summary")

        if weekly_protein:

            average_protein = sum(weekly_protein) / len(weekly_protein)

            summary1, summary2, summary3 = st.columns(3)

            with summary1:
                st.metric(
                    "Average Daily Protein",
                    f"{average_protein:.1f} g"
                )

            with summary2:
                st.metric(
                    "Days Within Budget",
                    f"{days_within_budget}/7"
                )

            with summary3:
                st.metric(
                    "Days With Incomplete Prices",
                    f"{days_with_incomplete_prices}/7"
                )

        st.caption(
            "Protein values are approximate reference averages. "
            "Food composition varies by brand, recipe and preparation. "
            "This planner provides general nutrition guidance, not "
            "medical advice."
        )
