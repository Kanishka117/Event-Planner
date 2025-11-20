from crewai import Crew, LLM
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
