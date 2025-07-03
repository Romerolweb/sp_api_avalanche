# Amazon SP-API Django Microservice

This project is a Django application designed to act as a microservice for interacting with the Amazon Selling Partner API (SP-API). It provides a basic framework for fetching data from the SP-API, starting with an endpoint to retrieve orders.

## Project Structure

- `sp_api_avalanche/`: Main Django project configuration.
  - `settings.py`: Django settings, including SP-API credential placeholders.
- `spapi/`: Django app for SP-API interactions.
  - `services.py`: Contains `SPAPIService` class for low-level SP-API calls.
  - `views.py`: Contains Django views that expose API endpoints.
  - `urls.py`: URL routing for the `spapi` app.
  - `tests.py`: Unit tests for the views.
- `requirements`: Contains the `pip` requirements file.
- `manage.py`: Django's command-line utility.

## Setup and Configuration

1.  **Clone the Repository:**
    ```bash
    git clone <repository_url>
    cd <repository_directory>
    ```

2.  **Create and Activate a Virtual Environment (Recommended):**
    ```bash
    python -m venv venv
    source venv/bin/activate  # On Windows use `venv\Scripts\activate`
    ```

3.  **Install Dependencies:**
    ```bash
    pip install -r requirements
    ```

4.  **Configure SP-API Credentials:**
    The necessary SP-API credentials need to be configured in `sp_api_avalanche/settings.py`. The following variables must be set:
    - `SPAPI_REFRESH_TOKEN`
    - `SPAPI_LWA_APP_ID` (Your LWA Client ID)
    - `SPAPI_LWA_CLIENT_SECRET` (Your LWA Client Secret)
    - `SPAPI_AWS_SECRET_KEY` (Your AWS IAM User Secret Key)
    - `SPAPI_AWS_ACCESS_KEY` (Your AWS IAM User Access Key)
    - `SPAPI_ROLE_ARN` (The ARN of the IAM Role authorized for SP-API)
    - `SPAPI_ENDPOINT_REGION` (e.g., 'NA', 'EU', 'FE' for North America, Europe, Far East)
    - `SPAPI_MARKETPLACE_ID` (e.g., 'ATVPDKIKX0DER' for US marketplace)

    **IMPORTANT SECURITY NOTE:**
    It is strongly recommended **NOT** to hardcode your actual credentials directly into `settings.py`, especially if this code is version controlled.
    The application includes basic rate limiting (default: 100 requests/day for anonymous users) and input validation for query parameters.
    Instead, use environment variables or a local, unversioned file (like the provided `credentials.init.yml` which is gitignored, though you'd need to adapt `settings.py` to read from it if you choose that pattern over environment variables).

    Example using environment variables (preferred method):
    ```python
    # In settings.py
    import os
    SPAPI_REFRESH_TOKEN = os.environ.get('SPAPI_REFRESH_TOKEN')
    SPAPI_LWA_APP_ID = os.environ.get('SPAPI_LWA_APP_ID')
    # ... and so on for all credentials
    ```
    You would then set these environment variables in your shell or deployment environment.

5.  **Run Database Migrations (Initial Setup):**
    Although this service doesn't heavily use the database yet, it's good practice for Django projects.
    ```bash
    python manage.py migrate
    ```

## Running the Development Server

Once configured, you can run the Django development server:
```bash
python manage.py runserver
```
The service will typically be available at `http://127.0.0.1:8000/`.

## API Documentation (OpenAPI/Swagger)

This project uses `drf-spectacular` to generate OpenAPI 3 schema and provides Swagger UI and ReDoc interfaces for exploring the API. Once the development server is running, you can access them at:

-   **Swagger UI:** `http://127.0.0.1:8000/api/schema/swagger-ui/`
-   **ReDoc:** `http://127.0.0.1:8000/api/schema/redoc/`
-   **Schema Download:** `http://127.0.0.1:8000/api/schema/` (YAML/JSON format)

## Available API Endpoints

### Get Orders

-   **Endpoint:** `GET /orders/`
-   **Description:** Fetches a list of orders from the SP-API.
-   **Query Parameters:**
    -   `created_after` (optional): An ISO 8601 date-time string (e.g., `2023-01-01T00:00:00Z`). Filters orders created after this timestamp.
    -   `next_token` (optional): A token provided by a previous `get_orders` response to fetch the next page of results.
-   **Example:**
    ```
    GET http://127.0.0.1:8000/orders/?created_after=2024-01-01T00:00:00Z
    ```
-   **Success Response (200 OK):**
    A JSON object containing the orders payload from SP-API. Example:
    ```json
    {
        "Orders": [
            {
                "AmazonOrderId": "123-1234567-1234567",
                "PurchaseDate": "2024-01-15T10:00:00Z",
                // ... other order details
            }
        ],
        "NextToken": "someNextTokenValue"
        // Note: The actual structure depends on the SP-API response.
        // The 'NextToken' might be part of the main payload or a separate field
        // depending on the specific SP-API client library version and call.
    }
    ```
-   **Error Responses:**
    -   `400 Bad Request`: If query parameters are invalid (e.g., `created_after` has an incorrect date format).
        ```json
        {
            "created_after": [
                "Datetime has wrong format. Use one of these formats instead: YYYY-MM-DDThh:mm[:ss[.uuuuuu]][+HH:MM|-HH:MM|Z]."
            ]
        }
        ```
    -   `429 Too Many Requests`: If rate limits are exceeded.
    -   `503 Service Unavailable`: If SP-API credentials are not configured correctly.
    -   `502 Bad Gateway`: If the service fails to fetch data from the SP-API (e.g., due to throttling or upstream errors).
    -   `500 Internal Server Error`: For other unexpected server-side errors.

## Running Tests

To run the unit tests for the `spapi` app:
```bash
python manage.py test spapi
```

This will execute the tests defined in `spapi/tests.py`, which mock the SP-API service to ensure no actual API calls are made during testing.
