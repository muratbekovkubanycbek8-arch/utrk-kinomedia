# Movie Recommendation System

A full-stack Python web application with a content-based recommendation system.

## Features

- **Admin Panel**: Manage movies and categories.
- **User Panel**: View movies, filter by category, search by title.
- **Recommendation Engine**: Automatically suggests movies based on the currently viewed movie's category (content-based logic).
- **Responsive UI**: Modern, dark-themed, minimalist interface built with Bootstrap 5 and custom CSS.

## Tech Stack

- **Backend**: Python 3, Flask, Flask-SQLAlchemy, Flask-Login
- **Database**: SQLite
- **Frontend**: HTML5, CSS3, Bootstrap 5, Jinja2

## Setup Instructions

1. **Create a virtual environment (optional but recommended)**:
   ```bash
   python -m venv venv
   # On Windows use: venv\Scripts\activate
   # On Mac/Linux use: source venv/bin/activate
   ```

2. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the Application**:
   ```bash
   python app.py
   ```
   *The database `movies.db` will be initialized automatically, and a default admin account will be created.*

## Default Admin Credentials
- **Username**: `admin`
- **Password**: `admin123`

## Application Structure
- `app.py`: Main application entry point and initialization
- `config.py`: App configuration settings
- `models.py`: Database models (User, Category, Movie)
- `routes.py`: View functions and application routing logic
- `templates/`: Jinja2 HTML templates
- `static/`: CSS and uploaded images (posters)

## Usage
- Open `http://127.0.0.1:5000` in your browser.
- Log in via the "Login" link using the default admin credentials.
- In the Admin Panel, add some Categories first (e.g., Action, Comedy, Drama).
- Then, add Movies with posters and assign them to categories.
- Go to the homepage to see the user interface and recommendation features!
