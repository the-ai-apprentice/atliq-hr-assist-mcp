# AtliQ HR Assist 🤖

An **Agentic AI HR Assistant** built with Python and the **Model Context Protocol (MCP)**. It connects directly to **Claude Desktop** to automate everyday HR operations and multi-step workflows—such as employee onboarding, email notifications, IT equipment ticketing, leave management, and meeting scheduling—using natural language.

---

## 📸 Preview

Below is **AtliQ HR Assist** (`hr-assist`) running inside Claude Desktop, requesting tool approval to fetch employee details in response to a natural language query:

![AtliQ HR Assist in Claude Desktop](UI.png)

---

## 🎯 Problem Statement

HR teams spend significant time juggling repetitive, multi-step processes like onboarding new hires, emailing welcome credentials, notifying managers, raising IT tickets for laptops/ID cards, and tracking leave balances. Rigid automation scripts struggle when steps require dynamic reasoning, dependency handling, or conversational context.

**AtliQ HR Assist** solves this by exposing modular HR Management System (HRMS) and email tools to an LLM over MCP, enabling:

- **Goal-Oriented Planning:** Breaking high-level requests (e.g., onboarding a new hire) into ordered actions.
- **Multi-Step Reasoning:** Handling dependencies such as creating an employee record before raising IT tickets with their generated ID.
- **Autonomous Tool Routing:** Selecting the right backend Python function based on user intent.
- **Context Passing:** Carrying outputs (like a newly generated `emp_id`) across consecutive tool calls.
- **Standardized SOP Execution:** Using reusable MCP prompt templates for consistent workflows.

---

## 🏗️ Architecture

```text
User (HR Manager)
       │
       ▼
Claude Desktop (MCP Client & LLM Reasoning Engine)
       │  (stdio transport)
       ▼
server.py — Fast/Local MCP Server ("hr-assist")
       ├── hrms/ (In-Memory Mock HRMS Managers)
       │     ├── EmployeeManager
       │     ├── LeaveManager
       │     ├── MeetingManager
       │     └── TicketManager
       ├── utils.py (Dummy Data Seeder & Default Meeting Generator)
       └── emails.py (Gmail SMTP EmailSender over TLS/SSL)
```

---

## 📂 Project Structure

```text
atliq-hr-assist/
├── hrms/
│   ├── __init__.py
│   ├── employee_manager.py   # Employee records, lookup, and ID generation
│   ├── leave_manager.py      # Leave balances, history, and leave applications
│   ├── meeting_manager.py    # Meeting scheduling logic
│   ├── schemas.py            # Data models / request schemas
│   └── ticket_manager.py     # IT equipment ticket creation and tracking
├── .env                      # Environment variables for Gmail SMTP (do not commit)
├── emails.py                 # Reusable SMTP email utility with TLS/SSL & attachment support
├── requirements.txt          # Python dependencies
├── server.py                 # MCP server defining tools, onboarding prompt, and stdio runner
├── utils.py                  # Seeds in-memory HRMS services with realistic sample data
├── UI.png                    # Screenshot of Claude Desktop interacting with the MCP server
└── README.md                 # Project documentation
```

---

## 🛠️ Available MCP Tools

The MCP server (`hr-assist`) exposes the following tools to Claude Desktop:

| Tool | Parameters | Description |
| :--- | :--- | :--- |
| `add_employee` | `emp_name: str`, `manager_id: str`, `email: str` | Adds a new employee to the HRMS and returns their generated Employee ID. |
| `get_employee_details` | `name: str` | Searches for an employee by name and returns their details in JSON format. |
| `send_email` | `to_emails: List[str]`, `subject: str`, `body: str` | Sends an email notification via Gmail SMTP. |
| `create_ticket` | `emp_id: str`, `item: str`, `reason: str` | Raises an IT ticket for employee hardware or equipment requests. |
| `get_employee_leave_balance` | `emp_id: str` | Retrieves the remaining leave balance for an employee. |
| `apply_leave` | `emp_id: str`, `leave_dates: List[date]` | Submits a leave request for the specified dates (`YYYY-MM-DD`). |
| `get_leave_history` | `emp_id: str` | Fetches the historical leave records for an employee in JSON format. |
| `schedule_meeting` | `employee_id: str`, `meeting_datetime: Optional[datetime]`, `topic: Optional[str]` | Schedules a meeting. If date/time or topic is omitted, defaults are auto-generated. |

---

## 📋 Available MCP Prompts

| Prompt | Arguments | Description |
| :--- | :--- | :--- |
| `onboard new employee` | `employee_name`, `manager_name`, `employee_email` | Executes a 5-step onboarding SOP:<br>1. Add the employee to the HRMS.<br>2. Send a welcome email with login credentials.<br>3. Notify the reporting manager via email.<br>4. Raise IT tickets for a laptop, ID card, and equipment.<br>5. Schedule a team sync meeting. |

---

## ⚙️ Prerequisites

- **Python 3.10+**
- **Claude Desktop** installed on your machine
- A **Gmail account** with **2-Step Verification** enabled (to generate an App Password for SMTP)

---

## 🚀 Installation & Setup

### 1. Clone the Repository
```bash
git clone https://github.com/the-ai-apprentice/atliq-hr-assist-mcp.git
cd atliq-hr-assist-mcp
```

### 2. Create a Virtual Environment & Install Dependencies
Using `pip`:
```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
```

**Dependencies (`requirements.txt`):**
- `mcp==2.3.0`
- `python-dotenv==1.2.2`

### 3. Generate a Google App Password
Because Google blocks standard account passwords for third-party SMTP scripts:
1. Enable **2-Step Verification** at [myaccount.google.com/security](https://myaccount.google.com/security).
2. Navigate to [myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords).
3. Enter an app name (e.g., `AtliQ HR Assist`) and click **Create**.
4. Copy the generated 16-character password.

### 4. Configure Environment Variables
Create a `.env` file in the root directory and add your Gmail credentials:
```env
CB_EMAIL="your.email@gmail.com"
CB_EMAIL_PWD="your_16_char_app_password"
```

### 5. (Optional) Test the Seeder & Email Utility
```bash
# Verify mock data seeding
python utils.py

# Send a test email (update the recipient in emails.py first)
python emails.py
```

---

## 🔌 Connecting to Claude Desktop

1. Open **Claude Desktop**.
2. Go to **Settings → Developer → Edit Config** to open `claude_desktop_config.json`.
3. Register the `hr-assist` server using either your virtual environment's Python executable or `uv`:

**Option A: Using Python (Virtual Environment)**
```json
{
  "mcpServers": {
    "hr-assist": {
      "command": "C:\\path\\to\\atliq-hr-assist\\.venv\\Scripts\\python.exe",
      "args": [
        "C:\\path\\to\\atliq-hr-assist\\server.py"
      ],
      "env": {
        "CB_EMAIL": "your.email@gmail.com",
        "CB_EMAIL_PWD": "your_16_char_app_password"
      }
    }
  }
}
```

**Option B: Using `uv`**
```json
{
  "mcpServers": {
    "hr-assist": {
      "command": "C:\\Users\\<YourUsername>\\.local\\bin\\uv",
      "args": [
        "--directory",
        "C:\\path\\to\\atliq-hr-assist",
        "run",
        "server.py"
      ],
      "env": {
        "CB_EMAIL": "your.email@gmail.com",
        "CB_EMAIL_PWD": "your_16_char_app_password"
      }
    }
  }
}
```

4. Save the file and **completely restart Claude Desktop** so it detects the server.

---

## 💬 Usage Examples

### Natural Language Queries
- *"Check how many leaves David Wilson has left."*
- *"Get me the details of Tony Sharma."*
- *"Show me the leave history for Emily Kim."*
- *"Apply for leave for E006 on 2025-05-12 and 2025-05-13."*
- *"Raise an IT ticket for James Rodriguez for a replacement monitor."*
- *"Schedule a meeting for Carlos Mendez."*

### Guided Onboarding Workflow
1. Click the **`+`** icon in the Claude Desktop chat input.
2. Select **Add from hr-assist → `onboard new employee`**.
3. Fill in the employee's name, manager's name, and email address.
4. Submit and approve the tool calls as Claude executes the full 5-step onboarding process.

---

## 🌱 Mock Data

On every server startup, `utils.py` populates the in-memory HRMS managers with sample records, including:
- **Organizational Hierarchy:** Leadership (`Sarah Johnson`, `Michael Chen`), Engineering (`David Wilson`, `Tony Sharma`, `James Rodriguez`), and Product (`Emily Kim`, `Carlos Mendez`, `Lisa Wong`, `Sagar`).
- **Leave Data:** Randomized leave balances (5–20 days) and historical leave entries.
- **Meetings:** Upcoming sample meetings across rooms and video platforms.
- **IT Tickets:** Sample hardware and license requests with randomized statuses (`Open`, `In Progress`, `Closed`).

> **Note:** All HRMS data is stored **in memory** for safe testing and demonstration. Any changes made during a session reset when the MCP server restarts.

---

## 🔒 Security Notes

- **Never commit your `.env` file** or `claude_desktop_config.json` containing real credentials to version control. Add `.env` to your `.gitignore`.
- Always use a dedicated **Google App Password** instead of your primary Gmail password.