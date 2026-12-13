from typing import Dict, List, Optional
from collections import defaultdict
from datetime import date, timedelta, datetime
import random
from hrms import EmployeeManager, LeaveManager, MeetingManager, TicketManager

meeting_types = ["Team Sync", "Project Review", "Client Meeting", "1:1", "Planning"]

def get_default_meeting_details() -> tuple[datetime, str]:
    """Return a random meeting datetime (1–10 days ahead, 9 AM–4 PM) and topic."""
    days_ahead = random.randint(1, 10)
    meeting_hour = random.randint(9, 16)
    meeting_dt = (datetime.now() + timedelta(days=days_ahead)).replace(
        hour=meeting_hour, minute=0, second=0, microsecond=0
    )
    return meeting_dt, random.choice(meeting_types)

def seed_services(employee_manager, leave_manager, meeting_manager, ticket_manager):
    """
     Seeds all service classes with coherent dummy data.

    Args:
        employee_manager: Instance of EmployeeManager
        leave_manager: Instance of LeaveManager
        meeting_manager: Instance of MeetingManager
        ticket_manager: Instance of TicketManager

    Returns:
        dict: A summary of the seeded data counts
    """
    employees_data = [
          # Leadership
        {"emp_id": "E001", "name": "Sarah Johnson", "manager_id": None, "email": "sarah.johnson@atliq.com"},
        {"emp_id": "E002", "name": "Michael Chen", "manager_id": None, "email": "michael.chen@atliq.com"},

        # Engineering team under Sarah
        {"emp_id": "E003", "name": "David Wilson", "manager_id": "E001", "email": "david.wilson@atliq.com"},
        {"emp_id": "E004", "name": "Tony Sharma", "manager_id": "E003", "email": "tony.sharma@atliq.com"},
        {"emp_id": "E005", "name": "James Rodriguez", "manager_id": "E003", "email": "james.rodriguez@atliq.com"},

        # Product team under Michael
        {"emp_id": "E006", "name": "Emily Kim", "manager_id": "E002", "email": "emily.kim@atliq.com"},
        {"emp_id": "E007", "name": "Carlos Mendez", "manager_id": "E006", "email": "carlos.mendez@atliq.com"},
        {"emp_id": "E008", "name": "Lisa Wong", "manager_id": "E006", "email": "lisa.wong@atliq.com"},
        {"emp_id": "E009", "name": "Sagar", "manager_id": "E007", "email": "saaggar100@gmail.com"}
    ]

    #Populate the employee manager
    for employee in employees_data:
        emp_id = employee["emp_id"]
        employee_manager.employees[emp_id] = employee
        employee_manager.manager_map[emp_id] = employee["manager_id"]

    #Create leave data
    current_date = date.today()
    request_id_counter = 1

    for employee in employees_data:
        emp_id = employee["emp_id"]

        #set random leave balance between 5 and 20 days
        leave_manager.employee_leaves[emp_id]["balance"] = random.randint(5, 20)

        #create some leave history entries
        num_leaves = random.randint(1, 5)

    for i in range(num_leaves):
        #generate a leave date in the past (1 - 90 days ago)
        days_ago = random.randint(1, 90)
        leave_date = current_date - timedelta(days = days_ago)

        #add to leave history
        history_entry = {
            "history_id": len(leave_manager.employee_leaves[emp_id]["history"]) + 1,
            "emp_id" : emp_id,
            "leave_date" : leave_date,
            "request_id" : request_id_counter
        }
        leave_manager.employee_leaves[emp_id]["history"].append(history_entry)

        #30% chance of consecutive multi-day leave
        if random.random() > 0.7:
            for j in range(1, random.randint(2, 5)):
                consecutive_leave_date = leave_date + timedelta(days = j)
                consecutive_entry = {
                    "history_id" : len(leave_manager.employee_leaves[emp_id]["history"]) + 1,
                    "emp_id" : emp_id,
                    "leave_date" : consecutive_leave_date,
                    "request_id" : request_id_counter
                }
                leave_manager.employee_leaves[emp_id]["history"].append(consecutive_entry)
            request_id_counter += 1

    #Create meeting data
    meeting_types = ["Team Sync", "Project Review", "Client Meeting", "1:1", "Planning"]
    meeting_locations = ["Conference Room A", "Conference Room B", "Zoom", "MS Teams", "Cafeteria"]

    for employee in employees_data:
        emp_id = employee["emp_id"]
        num_meetings = random.randint(2, 6)

    for i in range(num_meetings):
        meeting_date = current_date + timedelta(days = random.randint(0, 10))
        meeting_hour = random.randint(9, 16)

        meeting = {
            "title" : random.choice(meeting_types),
            "date" : meeting_date.strftime("%Y-%m-%d"),
            "time" : f"{meeting_hour:02d}:00",
            "location" : random.choice(meeting_locations),
            "attendees" : []
        }

        #add random attendees
        potential_attendees = [e["emp_id"] for e in employees_data if e["emp_id"] != emp_id]
        num_attendees = min(random.randint(1, 3), len(potential_attendees))
        attendees = random.sample(potential_attendees, num_attendees)

        meeting["attendees"] = attendees
        meeting_manager.meetings[emp_id].append(meeting)

    #Create IT ticket
    ticket_items = ["Laptop", "Monitor", "Keyboard", "Mouse", "Headset", "Office Chair", "Software License"]
    ticket_reasons = ["New hire setup", "Replacement for broken item", "Upgrade request", "Project requirement", "Ergonomic needs"]

    num_tickets = random.randint(8, 15)
    for _ in range(num_tickets):
        employee = random.choice(employees_data)

        ticket = {
            "ticket_id" : str(ticket_manager._next_id),
            "emp_id" : employee["emp_id"],
            "item" : random.choice(ticket_items),
            "reason" : random.choice(ticket_reasons),
            "status" : random.choice(["Open", "In Progress", "Closed"])
        }

        ticket_manager.tickets.append(ticket)
        ticket_manager._next_id += 1

        return {
            "employees" : len(employee_manager.employees),
            "leave_records" : sum(len(data["history"]) for data in leave_manager.employee_leaves.values()),
            "meetings" : sum(len(meetings) for meetings in meeting_manager.meetings.values()),
            "tickets" : len(ticket_manager.tickets)
        }

if __name__ == "__main__":
    # Initialize the in-memory services
    employee_manager = EmployeeManager()
    leave_manager = LeaveManager()
    meeting_manager = MeetingManager()
    ticket_manager = TicketManager()

    # Seed the services
    result = seed_services(employee_manager, leave_manager, meeting_manager, ticket_manager)

    print(f"✅ Seeded {result['employees']} employees")
    print(f"✅ Seeded {result['leave_records']} leave records")
    print(f"✅ Seeded {result['meetings']} upcoming meetings")
    print(f"✅ Seeded {result['tickets']} IT tickets")
