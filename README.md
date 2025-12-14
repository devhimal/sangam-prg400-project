# Sangam Warehouse Management System

This is a complete Warehouse Management System (WMS) built with Flask.

## Features

- Dashboard with summary of total products, stock alerts, and recent activity.
- Product management (CRUD)
- Stock in/out operations
- Low-stock alert system
- Search and filtering of inventory items
- Supplier management
- Basic warehouse location mapping
- REST API for programmatic access
- User authentication with role-based access
- Barcode generation for product labeling

## Technical Stack

- **Backend:** Flask, Python
- **Database:** SQLAlchemy, Flask-Migrate
- **Authentication:** Flask-Login
- **Frontend:** Jinja2, Bootstrap, jQuery
- **API:** Flask-RESTful (conceptual, implemented with Blueprints)

## Project Structure

```
sangam-wms/
├── app/
│   ├── api/
│   │   ├── __init__.py
│   │   ├── decorators.py
│   │   ├── errors.py
│   │   └── routes.py
│   ├── auth/
│   │   ├── __init__.py
│   │   ├── forms.py
│   │   └── routes.py
│   ├── main/
│   │   ├── __init__.py
│   │   ├── forms.py
│   │   └── routes.py
│   ├── static/
│   │   ├── css/
│   │   │   └── style.css
│   │   └── js/
│   │       └── search.js
│   ├── templates/
│   │   ├── auth/
│   │   │   ├── login.html
│   │   │   └── register.html
│   │   ├── main/
│   │   │   ├── ...
│   │   ├── base.html
│   │   └── index.html
│   ├── __init__.py
│   ├── models.py
│   └── seed.py
├── migrations/
├── tests/
├── .env.example
├── config.py
├── requirements.txt
└── run.py
```

## Setup and Installation

1.  **Clone the repository:**

    ```bash
    git clone https://github.com/your-username/sangam-wms.git
    cd sangam-wms
    ```

2.  **Create a virtual environment and activate it:**

    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```

3.  **Install the dependencies:**

    ```bash
    pip install -r requirements.txt
    ```

4.  **Create a `.env` file** by copying the `.env.example` file and fill in the required environment variables:

    ```bash
    cp .env.example .env
    ```

    **Example `.env` file:**

    ```
    FLASK_APP=run.py
    FLASK_CONFIG=development
    SECRET_KEY='a-very-secret-key'
    DATABASE_URL='sqlite:///app.db'
    # Add other variables like API keys for external services
    BARCODE_API_KEY='your-barcode-api-key'
    ```

5.  **Initialize the database and run migrations:**

    ```bash
    flask db init
    flask db migrate -m "Initial migration."
    flask db upgrade
    ```

6.  **Seed the database with initial data:**

    ```bash
    flask seed
    ```

7.  **Run the application:**

    ```bash
    flask run
    ```

## Quick Start (for new devices, assuming repository is cloned)

To set up and run the project with a single command:

```bash
python3 -m venv venv && \
source venv/bin/activate && \
pip install -r requirements.txt && \
cp .env.example .env && \
export FLASK_APP=run.py && \
export FLASK_CONFIG=development && \
flask db init && \
flask db migrate -m "Initial migration." && \
flask db upgrade && \
flask seed && \
flask run
```

The application will be available at `http://127.0.0.1:5000`.

## API Endpoints


The API is available under the `/api` prefix.

-   `POST /api/auth/register`: Register a new user.
-   `POST /api/auth/login`: Log in and get an auth token.
-   `GET /api/auth/logout`: Log out.
-   `GET, POST /api/products`: Get a list of products or create a new one.
-   `GET, PUT, DELETE /api/products/<id>`: Get, update, or delete a product.
-   `POST /api/stock/in`: Add stock for a product.
-   `POST /api/stock/out`: Remove stock for a product.
-   `GET /api/suppliers`: Get a list of suppliers.

## Running Tests

To run the tests, execute the following command:

```bash
pytest
```
# sangam-prg400-project
