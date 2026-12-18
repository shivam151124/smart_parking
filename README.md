<<<<<<< HEAD
# Smart Parking Management System

A local Flask and SQLite web app. Python 3.9 or newer is required.

## Run on Windows PowerShell

Extract the ZIP, open PowerShell inside the smart_parking folder, and run:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

On macOS/Linux use `python3 -m venv .venv`, then use `.venv/bin/python` for the install and run commands.

Open http://127.0.0.1:5000/ in a browser. The admin dashboard is at http://127.0.0.1:5000/admin. The local demo password is `parking-demo`. Set the environment variable `PARKING_ADMIN_PASSWORD` before launch to use a different password.

## Try it

1. On the home page, choose a slot, enter a name and vehicle registration, and book it.
2. Save the confirmation reference. The slot now shows as Occupied.
3. Sign into Admin and view the booking. Add a slot, rename one or close it for new bookings.
4. Return home and cancel using the reference. The slot becomes Available again if it is open for booking.
5. In Admin, the cancelled booking remains visible in the booking history.

`app.py` creates `parking.db` beside itself on first launch and seeds 80 default spaces across three levels: A01–A40 (Level 1), B01–B20 (Level 2), and C01–C20 (Level 3). Existing databases are upgraded in place: existing spaces and bookings are preserved, missing default spaces are added, and existing spaces default to Level 1. Filter the live map by level or spot number, and add or move spaces from the admin dashboard. SQLite enforces one active booking per space, even if two users submit requests for the same space. A closed space with no active booking shows as Unavailable. Treat booking references as private because they allow cancellation.
=======
# smart_parking
A lightweight Flask and SQLite smart parking management system with live slot availability, secure booking and cancellation references, three-level filtering, and an admin dashboard to manage parking spaces and view booking history.
>>>>>>> e2cc6feed13d3be12c3831e816f4f620267724d7
