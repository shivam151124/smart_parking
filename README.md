# Smart Parking Management System

A web-based Smart Parking Management System built using **Python, Flask, and SQLite**. The application provides real-time parking slot availability, secure booking and cancellation, multi-level parking management, and an admin dashboard.

## Live Demo

**Live Website:** [Smart Parking Management System](https://smart-parkinggunicorn-app-app-bind-0-0-0.onrender.com/)

**GitHub Repository:** [shivam151124/smart_parking](https://github.com/shivam151124/smart_parking)

## Features

- **Live Slot Availability:** View available and occupied parking spaces.
- **Online Booking:** Book parking slots using vehicle registration details.
- **Booking Cancellation:** Cancel reservations using unique confirmation references.
- **Three-Level Filtering:** Filter parking spaces across Level 1, Level 2, and Level 3.
- **Admin Dashboard:** Manage parking spaces, update slot details, and view booking history.
- **Secure Admin Login:** Password-protected administrative access.
- **SQLite Database:** Store parking spaces and booking information.
- **Automatic Database Setup:** Creates the database and initializes 80 default parking spaces.

## Tech Stack

- **Backend:** Python, Flask
- **Frontend:** HTML, CSS
- **Database:** SQLite
- **Deployment:** Gunicorn, Render

## Project Structure

```text
smart_parking/
├── app.py
├── requirements.txt
├── README.md
├── parking.db
├── static/
│   └── style.css
└── templates/
    ├── admin.html
    ├── base.html
    ├── index.html
    └── login.html
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/shivam151124/smart_parking.git
cd smart_parking
```

### 2. Create a Virtual Environment

**Windows:**
```bash
py -m venv .venv
.venv\Scripts\activate
```

**macOS/Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the Application

```bash
python app.py
```

Open your browser:

`http://127.0.0.1:5000/`

Admin Dashboard:

`http://127.0.0.1:5000/admin`

## Parking Management

The system initializes 80 parking spaces across three levels:

| Parking Level | Slot Numbers | Total Slots |
|---|---|---:|
| Level 1 | A01–A40 | 40 |
| Level 2 | B01–B20 | 20 |
| Level 3 | C01–C20 | 20 |
| **Total** | | **80** |

## Admin Access

The local demonstration password is `parking-demo`.

For better security, configure a custom password using the `PARKING_ADMIN_PASSWORD` environment variable before running the application.

## Deployment

The application is deployed on Render using Gunicorn.

**Build Command:**
```bash
pip install -r requirements.txt
```

**Start Command:**
```bash
gunicorn app:app --bind 0.0.0.0:$PORT
```

**Live URL:** https://smart-parkinggunicorn-app-app-bind-0-0-0.onrender.com/

Note: Configure persistent database storage before using the deployed application for permanent booking records.

## Future Enhancements

- Online payment integration
- QR-based parking entry and exit
- Interactive parking visualization
- Email and SMS booking notifications
- Advanced analytics and reports

## Author

**Shivam Behera**

GitHub: [shivam151124](https://github.com/shivam151124)

---

*A smarter approach to parking management through technology.*