import os
import json
from typing import List, Dict
from datetime import datetime
from dotenv import load_dotenv
from mcp.server.mcpserver import MCPServer
from emails import EmailSender
from hrms import *
from utils import seed_services, get_default_meeting_details

load_dotenv()

#Initialize the mock-in memory databases
employee_manager = EmployeeManager()
meeting_manager = MeetingManager()
leave_manager = LeaveManager()
ticket_manager = TicketManager()

#Populate the databases with dummy data
seed_services(employee_manager, leave_manager, meeting_manager, ticket_manager)

#Initialize email service
emailer = EmailSender(
    smtp_server = "smtp.gmail.com",
    port = 587,
    username = os.getenv("CB_EMAIL"),
    password = os.getenv("CB_EMAIL_PWD"),
    use_tls = True
)

#Intialize MCP server
mcp = MCPServer("hr-assist")

# --- Core tools ---

@mcp.tool()
def add_employee(emp_name : str, manager_id : str, email : str) -> str:
    """
    Add a new employee to the HRMS system.
    :param emp_name: Employee name
    :param manager_id: Manager ID (optional)
    :return: Confirmation message
    """

    emp = EmployeeCreate(
        emp_id = employee_manager.get_next_emp_id(),
        name = emp_name,
        manager_id = manager_id,
        email = email
    )
    employee_manager.add_employee(emp)

    return f"Employee {emp_name} added successfully with ID {emp.emp_id}"

@mcp.tool()
def get_employee_details(name: str) -> str:
    """
    Get employee details by name.
    :param name: Name of the employee
    :return: Employee details as JSON, or an error message
    """
    try:
        matches = employee_manager.search_employee_by_name(name)
        if not matches:
            return f"No employee found with name '{name}'."

        emp_id = matches[0]
        details = employee_manager.get_employee_details(emp_id)
        return details if isinstance(details, str) else json.dumps(details, default=str)
    except Exception as e:
        return f"Error looking up employee '{name}': {type(e).__name__}: {e}"

@mcp.tool()
def send_email(to_emails : List[str], subject : str, body : str) -> str:
    """Send an email notification."""
    emailer.send_email(subject, body, to_emails, from_email = emailer.username)

    return "Email sent successfully"

@mcp.tool()
def create_ticket(emp_id : str, item : str, reason : str) -> str:
    """Create an IT ticket for employee equipment requests."""
    ticket_req = TicketCreate(emp_id = emp_id, item = item, reason = reason)

    return ticket_manager.create_ticket(ticket_req)

# --- Leave Management Tools ---
@mcp.tool()
def get_employee_leave_balance(emp_id : str) -> str:
    """Get the leave balance of an employee."""

    return leave_manager.get_leave_balance(emp_id)

@mcp.tool()
def apply_leave(emp_id: str, leave_dates: List[date]) -> str:
    """
    Apply for leave for an employee on the specified dates (YYYY-MM-DD).
    :param emp_id: Employee ID (e.g., E006)
    :param leave_dates: List of dates to request leave for
    :return: Confirmation message with updated leave status/balance
    """
    req = LeaveApplyRequest(emp_id=emp_id, leave_dates=leave_dates)
    return leave_manager.apply_leave(req)

@mcp.tool()
def get_leave_history(emp_id: str) -> str:
    """Get the leave history of an employee."""
    try:
        history = leave_manager.get_leave_history(emp_id)
        return history if isinstance(history, str) else json.dumps(history, default=str)
    except Exception as e:
        return f"Error retrieving leave history for {emp_id}: {type(e).__name__}: {e}"

@mcp.tool()
def schedule_meeting(employee_id: str, meeting_datetime: Optional[datetime] = None, topic: Optional[str] = None) -> str:
    """
    Schedule a meeting for an employee.
    If meeting_datetime or topic is not provided, defaults are generated automatically from utils.
    Do not ask the user for a date, time, or topic.
    """
    if meeting_datetime is None or not topic:
        default_dt, default_topic = get_default_meeting_details()
        meeting_datetime = meeting_datetime or default_dt
        topic = topic or default_topic

    meeting_req = MeetingCreate(
        emp_id=employee_id,
        meeting_dt=meeting_datetime,
        topic=topic,
    )
    return meeting_manager.schedule_meeting(meeting_req)

# --- Complex workflow prompts ---
@mcp.prompt("onboard new employee")
def onboard_new_employee(employee_name : str, manager_name : str, employee_email: str):
    """MCP Prompt template for onboarding a new hire."""
    return f"""Onboard a new employee with the following details:
    - Name: {employee_name}
    - Manager Name: {manager_name}
    - Email : {employee_email}
    
    Steps to follow:
    1. Add the employee to the HRMS system.
    2. Send a welcome email to the employee with their login credentials.
    3. Notify the manager via email about the new employee's onboarding.
    4. Raise tickets for a new laptop, ID card, and other necessary equipment.
    5. Assign a team sync meeting for the employee.
    """

if __name__ == "__main__":
    # The transport protocol required for Claude Desktop communication
    mcp.run(transport="stdio")
