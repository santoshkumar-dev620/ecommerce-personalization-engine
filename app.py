import os
import json
import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

st.set_page_config(
    page_title="Ecommerce Personalization Rules Engine",
    page_icon="🛒",
    layout="wide"
)

SHOPPER_STATES = {
    "browser": {
        "label": "Browser",
        "action": "Show best sellers, social proof, and product discovery sections.",
        "nudge": "Recommend trending products and highlight customer reviews."
    },
    "comparer": {
        "label": "Comparer",
        "action": "Show comparison table, product benefits, reviews, and FAQs.",
        "nudge": "Help the shopper compare options with clear product differences."
    },
    "discount_seeker": {
        "label": "Discount Seeker",
        "action": "Show limited-time discount, free shipping, or bundle offer.",
        "nudge": "Offer a small incentive to reduce price hesitation."
    },
    "cart_abandoner": {
        "label": "Cart Abandoner",
        "action": "Show cart reminder, urgency message, and checkout incentive.",
        "nudge": "Bring the shopper back with urgency and trust signals."
    },
    "loyal_customer": {
        "label": "Loyal Customer",
        "action": "Show loyalty rewards, bundles, and early access offers.",
        "nudge": "Reward loyalty and encourage repeat purchase."
    }
}

SAMPLE_EVENTS = [
    {"event": "product_view", "product": "Running Shoes", "price": 3999},
    {"event": "product_view", "product": "Running Shoes", "price": 3999},
    {"event": "compare_product", "product": "Training Shoes", "price": 3499},
    {"event": "discount_code_attempt", "code": "WELCOME10"},
    {"event": "add_to_cart", "product": "Running Shoes", "price": 3999},
    {"event": "cart_abandon", "minutes_ago": 25}
]


def classify_shopper(events):
    scores = {
        "browser": 0,
        "comparer": 0,
        "discount_seeker": 0,
        "cart_abandoner": 0,
        "loyal_customer": 0
    }

    evidence = []
    names = [event.get("event", "") for event in events]

    product_views = names.count("product_view")
    compare_events = names.count("compare_product")
    discount_attempts = names.count("discount_code_attempt")
    add_to_cart = names.count("add_to_cart")
    cart_abandon = names.count("cart_abandon")
    purchases = names.count("purchase")

    if product_views >= 1:
        scores["browser"] += 30
        evidence.append(f"Viewed {product_views} product(s), showing browsing intent.")

    if product_views >= 4:
        scores["comparer"] += 35
        evidence.append("Viewed many products, suggesting comparison behavior.")

    if compare_events >= 1:
        scores["comparer"] += 50
        evidence.append("Used product comparison behavior.")

    if discount_attempts >= 1:
        scores["discount_seeker"] += 70
        evidence.append("Attempted to use a discount code.")

    if add_to_cart >= 1:
        scores["cart_abandoner"] += 35
        evidence.append("Added item(s) to cart.")

    if add_to_cart >= 1 and cart_abandon >= 1:
        scores["cart_abandoner"] += 55
        evidence.append("Abandoned cart after adding item(s).")

    if purchases >= 1:
        scores["loyal_customer"] += 40
        evidence.append("Has purchase history.")

    if purchases >= 2:
        scores["loyal_customer"] += 60
        evidence.append("Has multiple purchases, suggesting loyalty.")

    if max(scores.values()) == 0:
        scores["browser"] = 35
        evidence.append("Limited activity available, defaulting to browser state.")

    state = max(scores, key=scores.get)
    confidence = min(scores[state] + 10, 95)

    return {
        "state": state,
        "state_label": SHOPPER_STATES[state]["label"],
        "confidence": confidence,
        "scores": scores,
        "evidence": evidence,
        "recommended_action": SHOPPER_STATES[state]["action"],
        "recommended_nudge": SHOPPER_STATES[state]["nudge"]
    }


def llm_explanation(events, result):
    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        return "LLM explanation disabled. Add OPENAI_API_KEY in your .env file."

    client = OpenAI(api_key=api_key)

    prompt = f"""
You are an ecommerce CRO and personalization expert.

Analyze the shopper session below.

Events:
{json.dumps(events, indent=2)}

Rule engine output:
{json.dumps(result, indent=2)}

Return a concise explanation with:
1. Shopper state
2. Evidence
3. Confidence reasoning
4. Recommended personalization nudge
5. One A/B test idea

Keep it practical and product-focused.
"""

    try:
        response = client.responses.create(
            model="gpt-4.1-mini",
            input=prompt
        )
        return response.output_text
    except Exception as e:
        return f"LLM request failed: {e}"


def add_event(events, event_type, product, price, code):
    event = {"event": event_type}

    if product:
        event["product"] = product

    if price:
        try:
            event["price"] = int(price)
        except ValueError:
            pass

    if event_type == "discount_code_attempt" and code:
        event["code"] = code

    if event_type == "cart_abandon":
        event["minutes_ago"] = 20

    events.append(event)
    return events


st.title("🛒 Ecommerce Personalization Rules Engine")
st.write(
    "LLM-powered mini-tool that classifies ecommerce shoppers and recommends personalized site actions."
)

if "events" not in st.session_state:
    st.session_state.events = SAMPLE_EVENTS.copy()

left, right = st.columns([1, 1])

with left:
    st.subheader("🧪 Event Simulator")

    event_type = st.selectbox(
        "Select Event Type",
        [
            "product_view",
            "compare_product",
            "discount_code_attempt",
            "add_to_cart",
            "cart_abandon",
            "purchase"
        ]
    )

    product = st.text_input("Product Name", value="Running Shoes")
    price = st.text_input("Price", value="3999")
    code = st.text_input("Discount Code", value="WELCOME10")

    col1, col2 = st.columns(2)

    with col1:
        if st.button("Add Event"):
            st.session_state.events = add_event(
                st.session_state.events,
                event_type,
                product,
                price,
                code
            )
            st.success("Event added.")

    with col2:
        if st.button("Reset Events"):
            st.session_state.events = SAMPLE_EVENTS.copy()
            st.info("Events reset.")

    st.subheader("📥 Event Stream JSON")
    events_json = st.text_area(
        "Edit events manually",
        value=json.dumps(st.session_state.events, indent=2),
        height=350
    )

    if st.button("Update From JSON"):
        try:
            st.session_state.events = json.loads(events_json)
            st.success("JSON updated.")
        except json.JSONDecodeError:
            st.error("Invalid JSON.")

with right:
    st.subheader("📊 Classification Result")

    result = classify_shopper(st.session_state.events)

    m1, m2 = st.columns(2)

    with m1:
        st.metric("Shopper State", result["state_label"])

    with m2:
        st.metric("Confidence", f"{result['confidence']}%")

    st.subheader("✅ Evidence")
    for item in result["evidence"]:
        st.write(f"- {item}")

    st.subheader("🎯 Recommended Site Action")
    st.success(result["recommended_action"])

    st.subheader("💡 Recommended Nudge")
    st.info(result["recommended_nudge"])

    st.subheader("📈 Score Breakdown")
    score_df = pd.DataFrame(
        list(result["scores"].items()),
        columns=["Shopper State", "Score"]
    )
    st.bar_chart(score_df.set_index("Shopper State"))

st.divider()

st.subheader("🧠 LLM Explanation")
st.write(llm_explanation(st.session_state.events, result))

st.subheader("📋 Event Table")
st.dataframe(pd.DataFrame(st.session_state.events), use_container_width=True)