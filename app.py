import streamlit as st
from generator import generate_roadmap

st.set_page_config(page_title="Learning Path Generator", page_icon="🗺️")
st.title("🗺️ Personalized Learning Path Generator")

goal = st.text_input("What do you want to learn?", placeholder="e.g. Become a data analyst")
level = st.selectbox("Your current level", ["Beginner", "Intermediate", "Advanced"])
col1, col2 = st.columns(2)
weeks = col1.slider("Number of weeks", 2, 16, 8)
hours = col2.slider("Hours per week", 2, 30, 6)

if st.button("Generate roadmap", type="primary"):
    if not goal.strip():
        st.warning("Please enter a goal.")
    else:
        with st.spinner("Building your roadmap..."):
            try:
                st.session_state["plan"] = generate_roadmap(goal, level, weeks, hours)
            except Exception as e:
                st.error(f"Something went wrong: {e}")

plan = st.session_state.get("plan")
if plan:
    st.header(plan["goal"])
    for w in plan["weeks"]:
        with st.expander(f"Week {w['week']}: {w['title']}", expanded=(w["week"] == 1)):
            st.markdown("**Topics**")
            for t in w["topics"]:
                st.write(f"- {t}")
            st.markdown("**Resources**")
            for r in w["resources"]:
                st.write(f"- {r}")
            st.markdown(f"**Practice task:** {w['practice_task']}")
            st.success(f"Milestone: {w['milestone']}")