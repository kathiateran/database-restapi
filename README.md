# database-restapi

A "database as a service" REST API built with Python, Flask and MongoDB, and run as two Docker containers. Users register, then spend tokens to store a sentence and to read it back. Passwords are hashed with Bcrypt.

Built in July 2020 and updated in December 2026 (see [2026 update](#2026-update)).

## Tech stack

- **Python 3.12** with **Flask** and **Flask-RESTful**
- **MongoDB 4.2** through **PyMongo 4**
- **Bcrypt** for password hashing
- **Docker** and **Docker Compose**: one container for the API (`web`) and one for the database (`db`)
- **pytest** and **mongomock** for tests

## How it works

- A new user registers with a unique username and a password. The password is hashed with Bcrypt before it's stored, and the account starts with 6 tokens.
- Each call to store or read a sentence checks the password against the stored hash, then checks the token balance.
- Storing a sentence and reading it back each cost 1 token. With no tokens left, the API refuses the request.

## Endpoints

All endpoints take a JSON body with a `POST` request.

| Endpoint | Body | What it does |
|---|---|---|
| `/register` | `username`, `password` | Creates the user with 6 tokens |
| `/store` | `username`, `password`, `sentence` | Saves the sentence and takes 1 token |
| `/get` | `username`, `password` | Returns the saved sentence and takes 1 token |

Each response includes a `status` field, and errors include a `msg`:

| Status | Meaning |
|---|---|
| `200` | Success |
| `301` | Out of tokens |
| `302` | Invalid username or password |
| `303` | Username already exists |
| `305` | Missing required fields, or the body isn't JSON |

Example:

```bash
curl -X POST http://localhost:5000/register \
  -H "Content-Type: application/json" \
  -d '{"username": "kathia", "password": "123xyz"}'

curl -X POST http://localhost:5000/store \
  -H "Content-Type: application/json" \
  -d '{"username": "kathia", "password": "123xyz", "sentence": "Hello from MongoDB"}'
```

## Run it locally

With Docker installed, from the repository folder:

```bash
docker compose up --build
```

The API then runs at `http://localhost:5000`. You can test it with Postman or `curl`, as in the example above.

## Run the tests

The tests use mongomock, an in-memory MongoDB, so they don't need Docker or a database:

```bash
pip install -r requirements-dev.txt
pytest
```

They cover registration, storing and reading a sentence, duplicate usernames, unknown users, wrong passwords, running out of tokens and missing fields.

## Deployment

In 2020 the API was deployed on an AWS EC2 instance (`ec2-54-87-152-203.compute-1.amazonaws.com`, port 5000) and tested with Postman in JSON format. That instance is no longer running, so use the Docker setup above to try it.

## 2026 update

- **Fixed:** registering a username that already exists now returns `303` instead of creating a second account.
- **Fixed:** an unknown username now returns `302` instead of crashing the server.
- **Added:** checks for missing fields and non-JSON bodies (`305`).
- **Updated:** pinned all library versions, moved to Python 3.12 and PyMongo 4 (`insert_one`, `update_one`, `find_one`), and use Bcrypt's `checkpw` for password checks.
- **Changed:** token updates use MongoDB's `$inc`, debug mode is off unless `FLASK_DEBUG=1`, and the MongoDB address can be set with `MONGO_URI`.
- **Added:** automated tests.

## Project structure

```
database-restapi/
├── docker-compose.yml     # runs the web and db services
├── requirements-dev.txt   # test dependencies
├── db/
│   └── Dockerfile         # MongoDB 4.2.8
├── tests/
│   └── test_app.py
└── web/
    ├── Dockerfile         # Python 3.12 image for the API
    ├── requirements.txt
    └── app.py             # Flask-RESTful resources: Register, Store, Get
```
