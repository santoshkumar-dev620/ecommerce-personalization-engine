# Ecommerce Personalization Rules Engine

A small LLM-powered mini-tool that classifies ecommerce shoppers into behavioral states and recommends personalized site actions.

## Features

- Mock ecommerce event stream input
- Real-time event simulator
- Shopper state classification
- Evidence-based reasoning
- Confidence scoring
- Recommended site action
- Personalized nudge recommendation
- LLM-powered explanation
- A/B test suggestion
- Score breakdown chart

## Shopper States

- Browser
- Comparer
- Discount Seeker
- Cart Abandoner
- Loyal Customer

## Tech Stack

- Python
- Streamlit
- Pandas
- OpenAI API
- Rule-based classification engine

## Run Locally

```bash
git clone https://github.com/YOUR_USERNAME/ecommerce-personalization-engine.git
cd ecommerce-personalization-engine

python3 -m venv venv
source venv/bin/activate

pip install -r requirements.txt
cp .env.example .env
streamlit run app.py# ecommerce-personalization-engine
