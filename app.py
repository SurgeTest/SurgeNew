
import streamlit as st
import pandas as pd
import datetime

st.set_page_config(page_title="StFx MBB Tagging Application", layout="wide")
st.title("StFx MBB Tagging Application")

# Initialize session state
if "buttons" not in st.session_state:
    st.session_state.buttons = []
if "events" not in st.session_state:
    st.session_state.events = []

# Opponent and Date inputs
opponent = st.text_input("Opponent")
game_date = st.date_input("Game Date", datetime.date.today())

st.markdown("---")

# Add new button form
with st.form("add_button_form", clear_on_submit=True):
    new_label = st.text_input("New Play Button Label")
    color = st.color_picker("Button Color", "#1f77b4")
    submitted = st.form_submit_button("Add Button")
    if submitted and new_label.strip():
        st.session_state.buttons.append({"label": new_label.strip(), "color": color})

# Event logging function
def log_event(play, attempt, points):
    st.session_state.events.append({
        "Play": play,
        "Opponent": opponent,
        "Date": str(game_date),
        "Timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "Attempt": attempt,
        "Points": points
    })

# Display buttons
st.subheader("Play Tagging")
cols = st.columns(4)
for i, btn in enumerate(st.session_state.buttons):
    if cols[i % 4].button(btn["label"], key=f"btn_{i}"):
        with st.form(f"form_{i}"):
            attempt = st.radio("Attempt?", ["Yes", "No"], index=0)
            points = st.selectbox("Points Scored", [0, 1, 2, 3], index=0)
            confirm = st.form_submit_button("Confirm")
            if confirm:
                log_event(btn["label"], attempt, points)
                st.success(f"Logged {btn['label']} (Attempt: {attempt}, Points: {points})")

st.markdown("---")

# Build analytics if events exist
if st.session_state.events:
    df = pd.DataFrame(st.session_state.events)

    # Calculate analytics per play
    analytics = (
        df.groupby("Play")
        .apply(lambda g: pd.Series({
            "Attempts": (g["Attempt"] == "Yes").sum(),
            "Points": g["Points"].astype(int).sum()
        }))
        .reset_index()
    )
    analytics["PPP"] = analytics.apply(lambda r: r["Points"] / r["Attempts"] if r["Attempts"] > 0 else 0, axis=1)
    total_attempts = analytics["Attempts"].sum()
    analytics["Frequency %"] = analytics["Attempts"] / total_attempts * 100 if total_attempts > 0 else 0

    st.subheader("Analytics Table")
    st.dataframe(analytics, use_container_width=True)

    # Chart
    st.subheader("Play Frequency %")
    st.bar_chart(analytics.set_index("Play")["Frequency %"])

    # Export buttons
    st.download_button(
        "Export Raw Events CSV",
        df.to_csv(index=False).encode("utf-8"),
        file_name=f"raw_events_{game_date}.csv",
        mime="text/csv"
    )

    st.download_button(
        "Export Analytics Table CSV",
        analytics.to_csv(index=False).encode("utf-8"),
        file_name=f"analytics_{game_date}.csv",
        mime="text/csv"
    )
