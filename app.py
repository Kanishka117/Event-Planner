import streamlit as st
from crew_setup import run_event_crew
import datetime

st.set_page_config(page_title="AI Event Planner", page_icon="📅", layout="wide")

# Custom CSS
st.markdown("""
    <style>
    .stApp { background: linear-gradient(135deg, #fdfbfb 0%, #ebedee 100%); color: #333; }
    h1, h2, h3 { color: #2c3e50; font-family: 'Helvetica Neue', sans-serif; }
    .stButton > button { background: linear-gradient(90deg, #FF416C 0%, #FF4B2B 100%); color: white; border-radius: 20px; }
    </style>
""", unsafe_allow_html=True)

st.title("🎉 AI Event Planner Agent")
st.markdown("Planner • Budgeter • Vendor Scout • Scheduler")

# Sidebar Inputs
with st.sidebar:
    st.header("Event Details")
    event_type = st.selectbox("Event Type", ["Wedding", "Conference", "Birthday", "Hackathon", "Gala"])
    budget = st.text_input("Total Budget ($)", "5000")
    guests = st.number_input("Guests", 10, 5000, 50)
    date = st.date_input("Date", datetime.date.today())
    notes = st.text_area("Extra Notes", "Modern and energetic vibe.")
    
    if st.button("🚀 Generate Plan"):
        st.session_state.running = True

# Main Area
if "running" in st.session_state and st.session_state.running:
    inputs = {
        "event_type": event_type,
        "budget": budget,
        "guests": guests,
        "date": str(date),
        "notes": notes
    }
    
    with st.spinner("🤖 The 4 Agents are working... (This takes about 40-60 seconds)"):
        try:
            results = run_event_crew(inputs)
            
            tab1, tab2, tab3, tab4 = st.tabs(["1. Concept", "2. Budget", "3. Vendors", "4. Schedule"])
            
            with tab1:
                st.subheader("🎨 Event Concept")
                st.markdown(results['plan'])
            with tab2:
                st.subheader("💰 Budget Breakdown")
                st.markdown(results['budget'])
            with tab3:
                st.subheader("🔍 Vendor Guide")
                st.markdown(results['vendors'])
            with tab4:
                st.subheader("⏳ Run of Show")
                st.markdown(results['schedule'])
                
            st.success("✅ Planning Complete!")
            st.session_state.running = False
            
        except Exception as e:
            st.error(f"Error: {str(e)}")
