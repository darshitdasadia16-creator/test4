import streamlit as st
import numpy as np
import pandas as pd
from math import log, sqrt, exp, pi

# ----------------------------------------------------
# PAGE CONFIG + CSS
# ----------------------------------------------------
st.set_page_config(page_title="USD/INR Option Suite", page_icon="💱", layout="wide")

st.markdown("""
<style>
body {
    background: linear-gradient(135deg, #d6eaff, #edf6ff);
}
h1 {
    text-align: center;
    font-weight: 900;
    color: #0a3d62;
}
.card {
    background: white;
    padding: 25px;
    border-radius: 18px;
    box-shadow: 0 8px 25px rgba(0,0,0,0.07);
}
.table-card {
    background: #ffffff;
    padding: 20px;
    border-radius: 15px;
    box-shadow: 0 8px 25px rgba(0,0,0,0.05);
}
.sidebar-title {
    font-size: 22px;
    font-weight: 700;
}
</style>
""", unsafe_allow_html=True)


# ----------------------------------------------------
# NORMAL CDF (REPLACES SCIPY)
# ----------------------------------------------------
def normal_cdf(x):
    return (1.0 + np.math.erf(x / np.sqrt(2.0))) / 2.0


def normal_pdf(x):
    return (1.0 / np.sqrt(2 * np.pi)) * np.exp(-0.5 * x * x)


# ----------------------------------------------------
# BLACK-SCHOLES (FOREX GARMAN–KOHLHAGEN MODEL)
# ----------------------------------------------------
def fx_black_scholes(spot, strike, rd, rf, vol, time, option_type="call"):

    d1 = (log(spot/strike) + (rd - rf + 0.5*vol*vol)*time) / (vol*sqrt(time))
    d2 = d1 - vol * sqrt(time)

    if option_type.lower() == "call":
        premium = spot * exp(-rf*time) * normal_cdf(d1) - strike * exp(-rd*time) * normal_cdf(d2)
    else:
        premium = strike * exp(-rd*time) * normal_cdf(-d2) - spot * exp(-rf*time) * normal_cdf(-d1)

    delta = exp(-rf*time) * normal_cdf(d1) if option_type == "call" else -exp(-rf*time) * normal_cdf(-d1)
    gamma = exp(-rf*time) * normal_pdf(d1) / (spot * vol * sqrt(time))
    vega = spot * exp(-rf*time) * normal_pdf(d1) * sqrt(time)
    theta = (-spot * normal_pdf(d1) * vol * exp(-rf*time) / (2*sqrt(time))
             - rd * strike * exp(-rd*time) * normal_cdf(d2)
             + rf * spot * exp(-rf*time) * normal_cdf(d1))
    rho = strike * time * exp(-rd*time) * normal_cdf(d2)

    return premium, delta, gamma, vega, theta, rho


# ----------------------------------------------------
# SIDEBAR NAVIGATION
# ----------------------------------------------------
st.sidebar.markdown("<div class='sidebar-title'>📌 Navigation</div>", unsafe_allow_html=True)
page = st.sidebar.radio("", ["Option Chain (USD/INR)", "Option Calculator"])


# ----------------------------------------------------
# 1️⃣ OPTION CHAIN (USD/INR)
# ----------------------------------------------------
if page == "Option Chain (USD/INR)":
    st.markdown("<h1>📈 USD/INR Forex Option Chain</h1>", unsafe_allow_html=True)
    st.write("Sample dynamic option-chain format (can be replaced with API).")

    strikes = np.arange(82.0, 86.5, 0.5)
    data = {
        "Strike": strikes,
        "CALL OI": np.random.randint(1000, 8000, len(strikes)),
        "CALL LTP": np.round(np.random.uniform(0.10, 2.00, len(strikes)), 2),
        "PUT LTP": np.round(np.random.uniform(0.10, 2.00, len(strikes)), 2),
        "PUT OI": np.random.randint(1000, 8000, len(strikes)),
    }

    df = pd.DataFrame(data)

    st.markdown("<div class='table-card'>", unsafe_allow_html=True)
    st.dataframe(df.style.highlight_max(color='#d0ebff'))
    st.markdown("</div>", unsafe_allow_html=True)

    st.info("🔧 To use real data, plug your API output into this table.")


# ----------------------------------------------------
# 2️⃣ OPTION CALCULATOR
# ----------------------------------------------------
else:
    st.markdown("<h1>🧮 USD/INR Option Calculator</h1>", unsafe_allow_html=True)
    st.write("Calculate premium + Greeks using Forex Black-Scholes Model.")

    col1, col2 = st.columns(2)

    with col1:
        spot = st.number_input("Spot (USD/INR)", value=83.20)
        strike = st.number_input("Strike Price", value=83.50)
        vol = st.number_input("Volatility (%)", value=6.0) / 100

    with col2:
        rd = st.number_input("Domestic Interest Rate (%)", value=6.50) / 100
        rf = st.number_input("Foreign Interest Rate (%)", value=5.50) / 100
        time = st.number_input("Time to Expiry (Years)", value=0.0833)

    option_type = st.selectbox("Option Type", ["call", "put"])

    if st.button("Calculate"):
        premium, delta, gamma, vega, theta, rho = fx_black_scholes(
            spot, strike, rd, rf, vol, time, option_type
        )

        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.subheader("📊 Results")
        st.write(f"**Option Premium:** {premium:.4f}")
        st.write(f"**Delta:** {delta:.4f}")
        st.write(f"**Gamma:** {gamma:.6f}")
        st.write(f"**Vega:** {vega:.4f}")
        st.write(f"**Theta:** {theta:.4f}")
        st.write(f"**Rho:** {rho:.4f}")
        st.markdown("</div>", unsafe_allow_html=True)

st.write("---")
st.caption("💱 USD/INR Options Suite | Clean UI/UX | 100% Streamlit Cloud Compatible")
