import streamlit as st
from google import genai

def generate_listing(product, features, marketplace, tone):
    """Generate a product listing using Gemini. API key is stored in Streamlit secrets or local .env."""
    try:
        api_key = st.secrets.get("GEMINI_API_KEY", None)
    except Exception:
        api_key = None

    if not api_key:
        st.error("Missing GEMINI_API_KEY. Add it to .streamlit/secrets.toml locally or Streamlit Cloud app secrets.")
        return None, "AI API key is not configured."

    prompt = f"""
You are an ecommerce listing copywriter. Write accurate, clear marketplace content.
Marketplace: {marketplace}
Product: {product}
Verified product features: {features}
Tone: {tone}

Output:
1. SEO-friendly title
2. Product description
3. Five concise customer benefits
4. Relevant search keywords

Do not invent specifications, certifications, guarantees, or claims.
Make the result readable and suitable for the selected marketplace.
"""
    try:
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model="gemini-3.8-flash",
            contents=prompt
        )
        return response.text, None
    except Exception as exc:
        return None, f"AI generation failed. Check your API key, model access, and internet connection. Details: {exc}"
