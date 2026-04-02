# 🔥 TaskForge-AI

TaskForge-AI is an intelligent task management system that leverages Artificial Intelligence to make task creation and organization effortless. Built with **Django 6.0**, **spaCy 3.8**, and **Hugging Face Transformers 5.4**, it transforms how you manage your daily tasks.

---
## 🚀 Quick Setup
### Prerequisites
- Python 3.8+
- pip package manager

### Installation Commands

```bash
# 1. Clone repository
git clone https://github.com/s-panchal77/TaskForge-AI.git
cd TaskForge-AI

# 2. Create virtual environment
python -m venv venv

# 3. Activate virtual environment
venv\Scripts\activate

# 4. Install all dependencies
pip install -r requirements.txt

# 5. Download spaCy model
python -m spacy download en_core_web_sm

# 6. Run database migrations
python manage.py migrate

# 7. Create superuser (optional)
python manage.py createsuperuser

# 8. Run development server
python manage.py runserver

# 9. Open browser and visit:
http://127.0.0.1:8000/

```

---

### 📦 Requirements

* Django
* spaCy
* transformers
* torch
* numpy
* requests
* python-dateutil
* pillow

---

### ⚙️ Features

* NLP Input → auto title, date, priority
* Smart Priority → AI suggestion + confidence
* Task Breakdown → auto subtasks

---

### 🎯 Feature Demo

Input:
"Submit report by Friday 5pm urgent"

Output:

* Title → Submit report
* Date → Friday 5pm
* Priority → High

---

### 🧪 Testing Checklist

* NLP parsing works
* Priority suggestion updates
* Subtasks generate correctly
* CRUD operations working
* Login/Register works
* Mobile responsive
* No console errors

---

### 🛠️ Tech Stack

* Backend → Django
* AI/NLP → spaCy, Transformers
* ML → PyTorch
* DB → SQLite / PostgreSQL
* Frontend → Bootstrap

---

## 📄 License & 👨‍💻 Author

### License

MIT License

---

### Author

Sarthak Panchal
GitHub: @s-panchal77