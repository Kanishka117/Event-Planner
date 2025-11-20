import os  # <--- This was missing!

# Define the file structure with 4 Agents
project_files = {
    "requirements.txt": """crewai[google-genai]
streamlit
python-dotenv
""",
    ".env": """GEMINI_API_KEY=PASTE_YOUR_KEY_HERE
""",
    # --- AGENTS ---
    "agents/__init__.py": "",
    
    "agents/planner_agent.py": """from crewai import Agent

def get_planner_agent(llm):
    return Agent(
        role="Senior Event Strategist",
        goal="Understand user needs and create a comprehensive event concept and timeline",
        backstory=\"\"\"You are a world-class event planner. You specialize in taking a client's vague idea and turning it into a concrete concept. 
        You set the theme, the vibe, and the high-level structure of the event.\"\"\",
        llm=llm,
        verbose=True,
        allow_delegation=False
    )
""",
    "agents/budget_agent.py": """from crewai import Agent

def get_budget_agent(llm):
    return Agent(
        role="Financial Manager",
        goal="Allocate the budget effectively across venue, food, decor, and entertainment",
        backstory=\"\"\"You are a strict financial planner. Your job is to ensure the event is realistic. 
        You break down the total budget into categories (e.g., 'Venue: 40%', 'Catering: 30%') and flag any financial risks.\"\"\",
        llm=llm,
        verbose=True,
        allow_delegation=False
    )
""",
    "agents/vendor_agent.py": """from crewai import Agent

def get_vendor_agent(llm):
    return Agent(
        role="Vendor Scout",
        goal="Find suitable vendors (venues, caterers) matching the theme and budget",
        backstory=\"\"\"You have a massive network of contacts. Based on the Planner's theme and the Budgeter's limits, 
        you suggest specific types of vendors and generate search links for the user to find them.\"\"\",
        llm=llm,
        verbose=True,
        allow_delegation=False
    )
""",
    "agents/scheduler_agent.py": """from crewai import Agent

def get_scheduler_agent(llm):
    return Agent(
        role="Logistics Coordinator",
        goal="Create a minute-by-minute run sheet for the event day",
        backstory=\"\"\"You are obsessed with time management. You take the approved concept and turn it into a rigid schedule: 
        setup times, guest arrival, speeches, food service, and tear-down.\"\"\",
        llm=llm,
        verbose=True,
        allow_delegation=False
    )
""",

    # --- TASKS ---
    "tasks/__init__.py": "",

    "tasks/planning_task.py": """from crewai import Task

def planning_task(agent, user_inputs):
    return Task(
        description=f\"\"\"
        Plan an event based on these details:
        {user_inputs}

        1. Define the Event Theme & Name.
        2. Describe the Atmosphere/Vibe.
        3. Outline the Key Highlights (what makes it special?).
        \"\"\",
        expected_output="A creative Event Concept document.",
        agent=agent
    )
""",
    "tasks/budget_task.py": """from crewai import Task

def budget_task(agent, user_inputs):
    return Task(
        description=f\"\"\"
        The total budget is {user_inputs['budget']}.
        
        1. Create a percentage breakdown (e.g., Venue 30%, Food 40%).
        2. Estimate specific dollar amounts for each category.
        3. Add a 'Contingency Fund' for emergencies.
        \"\"\",
        expected_output="A detailed Budget Allocation Table.",
        agent=agent
    )
""",
    "tasks/vendor_task.py": """from crewai import Task

def vendor_task(agent, user_inputs):
    return Task(
        description=f\"\"\"
        Based on the event type '{user_inputs['event_type']}', recommend:
        1. 3 Types of Venues to look for.
        2. 3 Catering Styles (e.g., Buffet vs Plated).
        3. Generate Google Search Links for each recommendation.
           Format: [Search for Industrial Venues](https://www.google.com/search?q=industrial+wedding+venues)
        \"\"\",
        expected_output="A Vendor Guide with clickable search links.",
        agent=agent
    )
""",
    "tasks/schedule_task.py": """from crewai import Task

def schedule_task(agent, user_inputs):
    return Task(
        description=f\"\"\"
        Create a Run-of-Show schedule for the date: {user_inputs['date']}.
        Include:
        - Vendor Setup
        - Guest Arrival
        - Key Activities
        - Food Service
        - Cleanup
        \"\"\",
        expected_output="A formatted timeline/schedule from start to finish.",
        agent=agent
    )
""",

    # --- CREW SETUP ---
    "crew_setup.py": """from crewai import Crew, LLM
from agents.planner_agent import get_planner_agent
from agents.budget_agent import get_budget_agent
from agents.vendor_agent import get_vendor_agent
from agents.scheduler_agent import get_scheduler_agent

from tasks.planning_task import planning_task
from tasks.budget_task import budget_task
from tasks.vendor_task import vendor_task
from tasks.schedule_task import schedule_task

from dotenv import load_dotenv
import os

load_dotenv()

llm = LLM(
    model="gemini/gemini-2.0-flash",
    api_key=os.getenv("GEMINI_API_KEY"),
    temperature=0.7
)

def run_event_crew(user_inputs):
    # Agents
    planner = get_planner_agent(llm)
    budgeter = get_budget_agent(llm)
    vendor = get_vendor_agent(llm)
    scheduler = get_scheduler_agent(llm)

    # Tasks
    task1 = planning_task(planner, user_inputs)
    task2 = budget_task(budgeter, user_inputs)
    task3 = vendor_task(vendor, user_inputs)
    task4 = schedule_task(scheduler, user_inputs)

    # Run Sequentially (kicking off one by one to separate outputs)
    results = {}
    
    # 1. Plan
    crew1 = Crew(agents=[planner], tasks=[task1], verbose=True)
    results['plan'] = str(crew1.kickoff())

    # 2. Budget
    crew2 = Crew(agents=[budgeter], tasks=[task2], verbose=True)
    results['budget'] = str(crew2.kickoff())

    # 3. Vendor
    crew3 = Crew(agents=[vendor], tasks=[task3], verbose=True)
    results['vendors'] = str(crew3.kickoff())

    # 4. Schedule
    crew4 = Crew(agents=[scheduler], tasks=[task4], verbose=True)
    results['schedule'] = str(crew4.kickoff())

    return results
""",

    # --- APP ---
    "app.py": """import streamlit as st
from crew_setup import run_event_crew
import datetime

st.set_page_config(page_title="AI Event Planner", page_icon="📅", layout="wide")

# Custom CSS
st.markdown(\"\"\"
    <style>
    .stApp { background: linear-gradient(135deg, #fdfbfb 0%, #ebedee 100%); color: #333; }
    h1, h2, h3 { color: #2c3e50; font-family: 'Helvetica Neue', sans-serif; }
    .stButton > button { background: linear-gradient(90deg, #FF416C 0%, #FF4B2B 100%); color: white; border-radius: 20px; }
    </style>
\"\"\", unsafe_allow_html=True)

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
"""
}

def create_project():
    for path, content in project_files.items():
        os.makedirs(os.path.dirname(path), exist_ok=True) if "/" in path else None
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"✅ Created {path}")

if __name__ == "__main__":
    create_project()