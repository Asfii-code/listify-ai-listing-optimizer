import streamlit as st
from database import init_db, create_user, verify_user, save_listing, get_user_listings
from ai_service import generate_listing
from auth import logout

st.set_page_config(page_title="Listify AI | Listing Optimizer", page_icon="🚀", layout="wide")
init_db()

# ---------- Session defaults ----------
for key, value in {
    "logged_in": False,
    "user_id": None,
    "user_email": None,
    "page": "Dashboard",
}.items():
    if key not in st.session_state:
        st.session_state[key] = value

def show_auth():
    st.markdown("""
    <div style="text-align:center;padding:20px 0 10px">
      <h1>🚀 Listify AI</h1>
      <p style="color:#64748b">Write better product listings. Sell smarter.</p>
    </div>
    """, unsafe_allow_html=True)
    left, center, right = st.columns([1, 1.4, 1])
    with center:
        tab_login, tab_signup = st.tabs(["Log in", "Create account"])
        with tab_login:
            with st.form("login_form"):
                email = st.text_input("Email", placeholder="you@example.com")
                password = st.text_input("Password", type="password")
                submitted = st.form_submit_button("Log in", use_container_width=True)
            if submitted:
                user = verify_user(email.strip().lower(), password)
                if user:
                    st.session_state.logged_in = True
                    st.session_state.user_id = user["id"]
                    st.session_state.user_email = user["email"]
                    st.rerun()
                else:
                    st.error("Email or password is incorrect.")
        with tab_signup:
            with st.form("signup_form"):
                new_email = st.text_input("Email address", key="signup_email")
                new_password = st.text_input("Password (at least 8 characters)", type="password", key="signup_password")
                confirm = st.text_input("Confirm password", type="password")
                submitted = st.form_submit_button("Create free account", use_container_width=True)
            if submitted:
                if not new_email or "@" not in new_email:
                    st.error("Enter a valid email address.")
                elif len(new_password) < 8:
                    st.error("Password must be at least 8 characters.")
                elif new_password != confirm:
                    st.error("Passwords do not match.")
                else:
                    ok, message = create_user(new_email.strip().lower(), new_password)
                    if ok:
                        st.success(message + " You can now log in.")
                    else:
                        st.error(message)
    st.info("Free plan: 10 AI listing generations per month. Paid plans are shown in the Pricing section.")

if not st.session_state.logged_in:
    show_auth()
    st.stop()

# ---------- Sidebar / navigation ----------
with st.sidebar:
    st.markdown("## 🚀 Listify AI")
    st.caption("AI Listing Optimizer")
    st.write(f"Signed in as **{st.session_state.user_email}**")
    page = st.radio("Navigation", ["Dashboard", "Create Listing", "My Listings", "Pricing", "Account"], label_visibility="collapsed")
    st.session_state.page = page
    st.divider()
    st.caption("Make every product listing work harder.")
    if st.button("Log out", use_container_width=True):
        logout()
        st.rerun()

# ---------- Header ----------
st.markdown("""
<style>
.main .block-container {padding-top: 1.8rem; max-width: 1200px;}
[data-testid="stMetric"] {background:#f8fafc; border:1px solid #e2e8f0; padding:16px; border-radius:14px;}
div.stButton > button {border-radius:10px;}
</style>
""", unsafe_allow_html=True)

if page == "Dashboard":
    st.title("Dashboard")
    st.write("Welcome back. Create optimized product content in a few clicks.")
    listings = get_user_listings(st.session_state.user_id)
    c1, c2, c3 = st.columns(3)
    c1.metric("Saved listings", len(listings))
    c2.metric("Current plan", "Free")
    c3.metric("AI generations", "Prototype usage")
    st.markdown("### Quick start")
    st.write("Enter a product and its verified features to generate a marketplace-ready draft.")
    if st.button("＋ Create a listing", type="primary"):
        st.session_state.page = "Create Listing"
        st.rerun()
    st.markdown("### Recent listings")
    if listings:
        for item in listings[:5]:
            with st.container(border=True):
                st.markdown(f"**{item['product_name']}** · {item['marketplace']}")
                st.caption(item["created_at"])
                st.text(item["result"][:260] + ("..." if len(item["result"]) > 260 else ""))
    else:
        st.info("Your saved listings will appear here after your first generation.")

elif page == "Create Listing":
    st.title("Create an optimized listing")
    st.write("Add accurate product information. Listify AI will draft a title, description, benefits, and keywords.")
    with st.form("listing_form"):
        product = st.text_input("Product name", placeholder="Stainless steel oil sprayer")
        marketplace = st.selectbox("Marketplace", ["eBay", "Shopify", "Amazon"])
        features = st.text_area("Product features and specifications", height=150,
            placeholder="Material, size, capacity, use cases, what's included...")
        tone = st.selectbox("Writing style", ["Professional and clear", "Friendly and persuasive", "Premium brand"])
        submitted = st.form_submit_button("Generate listing with AI", type="primary", use_container_width=True)
    if submitted:
        if not product.strip() or not features.strip():
            st.warning("Please enter a product name and its features.")
        else:
            with st.spinner("Generating your listing..."):
                result, error = generate_listing(product.strip(), features.strip(), marketplace, tone)
            if error:
                st.error(error)
            else:
                st.success("Listing generated.")
                st.markdown("### AI-generated draft")
                st.markdown(result)
                st.download_button("Download listing as TXT", result, file_name="optimized_listing.txt")
                if st.button("Save to My Listings"):
                    save_listing(st.session_state.user_id, product.strip(), marketplace, features.strip(), result)
                    st.success("Saved to your account.")
                    st.rerun()

elif page == "My Listings":
    st.title("My Listings")
    listings = get_user_listings(st.session_state.user_id)
    if not listings:
        st.info("No saved listings yet. Go to Create Listing to generate one.")
    else:
        for item in listings:
            with st.expander(f"{item['product_name']} · {item['marketplace']} · {item['created_at']}"):
                st.markdown(item["result"])
                st.download_button("Download TXT", item["result"], file_name="listing.txt", key=f"download_{item['id']}")

elif page == "Pricing":
    st.title("Simple, transparent pricing")
    st.write("Start free. Upgrade when you need more listing content.")
    free, starter, pro = st.columns(3)
    with free:
        with st.container(border=True):
            st.subheader("Free")
            st.markdown("## $0")
            st.caption("For trying Listify AI")
            st.markdown("- 10 generations/month\n- eBay, Shopify, Amazon\n- Title, description, benefits, keywords\n- Save and download")
            st.button("Current starter plan", disabled=True, use_container_width=True, key="free_plan")
    with starter:
        with st.container(border=True):
            st.subheader("Starter")
            st.markdown("## $9 **/ month**")
            st.caption("For growing sellers")
            st.markdown("- 300 generations/month\n- All Free features\n- Faster listing workflow\n- Early feature access")
            st.button("Coming soon", disabled=True, use_container_width=True, key="starter_plan")
    with pro:
        with st.container(border=True):
            st.subheader("Pro")
            st.markdown("## $19 **/ month**")
            st.caption("For active sellers")
            st.markdown("- Higher monthly usage\n- All Starter features\n- Bulk listing tools (planned)\n- Priority support (planned)")
            st.button("Coming soon", disabled=True, use_container_width=True, key="pro_plan")
    st.info("Paid subscriptions and billing are not connected in this starter project. Before charging customers, integrate a supported payment provider, verify payments server-side, and enforce plan limits.")

elif page == "Account":
    st.title("Account")
    st.write("Signed in email")
    st.code(st.session_state.user_email)
    st.caption("This beginner project stores account credentials as salted password hashes, not plain text.")
    st.warning("For a public production launch, add email verification, password reset, rate limiting, privacy policy, and stronger hosting/database controls.")
