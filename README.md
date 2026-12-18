# Employee Management System

A full-stack web application developed using Python, Flask and MySQL to efficiently manage employee records through a responsive and authenticated admin dashboard.

## Features

- Admin login and logout authentication
- Secure password hashing
- Session-based access control
- Employee CRUD operations
- Employee search functionality
- Department-based filtering
- Dashboard with real-time database statistics
- Total and average salary calculations
- CSV export functionality
- Duplicate email handling
- Server-side form validation
- Success and error notifications
- CSRF protection using Flask-WTF
- Responsive user interface

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web application framework |
| MySQL | Relational database |
| HTML5 | Web page structure |
| CSS3 | Styling and responsive design |
| JavaScript | Client-side functionality |
| Bootstrap 5 | User interface components |
| Jinja2 | Dynamic HTML rendering |
| Flask-WTF | CSRF protection |
| Werkzeug | Password hashing |
| python-dotenv | Environment variable management |

## Project Structure

```text
employee-management-system/
├── static/
│   ├── style.css
│   └── script.js
├── templates/
│   ├── index.html
│   ├── add.html
│   ├── edit.html
│   └── login.html
├── app.py
├── create_admin.py
├── database.sql
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/employee-management-system.git
cd employee-management-system
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate the virtual environment on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

On Linux or macOS:

```bash
source venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure the database

Install MySQL Server and open MySQL Workbench.

Execute the SQL statements provided in `database.sql` to create the database and required tables.

### 5. Configure environment variables

Create a `.env` file using `.env.example` as a reference.

```env
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=employee_db
SECRET_KEY=your_random_secret_key
```

Generate a secure secret key using:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Copy the generated value into the `SECRET_KEY` environment variable.

### 6. Create an admin account

```bash
python create_admin.py
```

Enter a username and a strong password when prompted.

### 7. Run the application

```bash
python app.py
```

Open the following address in your browser:

```text
http://127.0.0.1:5000
```

Log in using the admin credentials created earlier.

## Database Design

The application uses two relational database tables:

### Employees

Stores employee ID, name, email address, department and salary.

### Admins

Stores administrator ID, username and securely hashed password.

## Security Features

- Password hashing using Werkzeug
- Parameterized SQL queries
- Session-based authentication
- Protected employee management routes
- CSRF protection for POST forms
- Server-side input validation
- Environment-based credential management
- HTTP-only session cookies
- Session expiration

The application is intended for local development and educational purposes. Production deployment requires additional security hardening.

## Future Enhancements

- Role-based access control
- Employee attendance management
- Leave management
- Pagination
- Advanced reporting and data visualization
- Cloud deployment

## Screenshots

### Admin Login

![Admin Login](screenshots/admin login.png)

### Employee Dashboard

![Dashboard](screenshots/dashboard.png)

### Add Employee

![Add Employee](screenshots/add employee.png)

### Edit Employee

![Edit Employee](screenshots/edit employee.png)
## Author

**Varshith Susarla**

Developed as a full-stack portfolio project to demonstrate practical knowledge of Python, Flask, MySQL, frontend development, database management and web application security.