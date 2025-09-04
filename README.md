# 🤖 Python Developer Interview Assistant

This is an AI-powered assistant that automates the interview scheduling process for a Python Developer position. The system uses OpenAI's GPT-based models and modular agents to handle user queries, suggest interview slots, answer job-related questions, and determine when to gracefully end the conversation.

---

## 📁 Project Structure

├── .env # Environment variables (ignored by git)
├── .gitignore # Files and folders to ignore in version control
├── README.md # Project documentation
├── requirements.txt # Python dependencies

├── app/ # Main application logic
│ ├── init.py
│ ├── main.py # Conversation orchestrator
│ ├── config.py # Configuration settings
│ ├── project_main_prompt.txt # Prompt template for agents
│ ├── modules/ # Modular agents
│ │ ├── init.py
│ │ ├── main_agent.py # Determines intent and routes conversation
│ │ ├── schedual_agent.py # Suggests interview slots
│ │ ├── info_agent.py # Answers job-related questions from a PDF
│ │ ├── exit_agent.py # Determines if it's time to end conversation
| | ├──chat_store.py #saving memory for main and exit.

├── streamlit_app/ # Streamlit-based UI
│ ├── init.py
│ ├── streamlit_main.py # Main Streamlit entry point
│ └── utils.py # Helper functions for UI




---

## 🧠 Agents Overview

### 1. Main Agent
- Determines the user's intent:
  - Schedule an interview
  - Ask for job info
  - *End the conversation - contorl agent
- Routes to the appropriate sub-agent



### 2. Schedule Agent
- Parses user's preferred date
- Queries a SQL Server database
- Returns the 3 closest available interview slots for Python Developer
- Uses `sqlalchemy`, `dateparser`, and `dateutil`

### 3. Info Agent
- Answers questions based on the uploaded **PDF job description**
- Uses OpenAI’s `gpt-4o` model with `file_id` context input

### 4. Exit Agent
- Fine-tuned GPT-3.5 model trained to decide when to end a conversation
- Receives **full conversation history** and control when its the time to end conversation.
- Returns `[EXIT_INTENT]` if needed

---

---
<br></br>


## Features


- [] Fine Tune model
- [] Parser
- [] Streamlit
- [] LangChain
- [] OpenAI API
- [] Agents 
- [] pdf Reading



---
<br></br>




## 💻 How to Run Locally

### 1. Install dependencies:
```bash
pip install -r requirements.txt
streamlit run streamlit_main.py

examples
🧑 USER: I want to schedule
🤖 ASSISTANT: Great! Here are 3 available slots...
🧑 USER: None of these work 
🤖 ASSISTANT: Please suggest another date
🧑 USER: How about 12/11?
🤖 ASSISTANT: Here are the available slots on November 12th...
🧑 USER: 11:00 works for me
🤖 ASSISTANT: Perfect, your meeting is scheduled.      
🚪 Conversation ended.



👩‍💻 Created By
  Adi Zinger and Omri Maymon
  AI Diploma – Technion
  contact: adizinger@gmail.com
           maymonomri@gmail.com

Project Link: [https://github.com/yourusername/python-project](https://github.com/yourusername/python-project)



---
