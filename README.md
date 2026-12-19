# database-restapi

A "database as a service" REST API built with Python, Flask and MongoDB, and run as two Docker containers. Users register, then spend tokens to store a sentence and to read it back. Passwords are hashed with Bcrypt.

Built in July 2020.

## Tech stack

- **Python 3** with **Flask** and **Flask-RESTful**
- **MongoDB 4.2** through **PyMongo**
- **Bcrypt** for password hashing
- **Docker** and **Docker Compose**: one container for the API (`web`) and one for the database (`db`)

## How it works

- A new user registers with a username and password. The password is hashed with Bcrypt before it's stored, and the account starts with 6 tokens.
- Each call to store or read a sentence checks the password against the stored hash, then checks the token balance.
- Storing a sentence and reading it back each cost 1 token. With no tokens left, the API refuses the request.

## Endpoints

All endpoints take a JSON body with a `POST` request.

| Endpoint | Body | What it does |
|---|---|---|
| `/register` | `username`, `password` | Creates the user with 6 tokens |
| `/store` | `username`, `password`, `sentence` | Saves the sentence and takes 1 token |
| `/get` | `username`, `password` | Returns the saved sentence and takes 1 token |

Each response includes a `status` field:

| Status | Meaning |
|---|---|
| `200` | Success |
| `301` | Out of tokens |
| `302` | Wrong password |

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

Note: the project was built in 2020 with PyMongo 3.x, and `web/requirements.txt` doesn't pin versions. PyMongo 4 removed the `insert` and `update` methods the app uses, so to run it today, change the `pymongo` line to `pymongo<4`.

## Deployment

In 2020 the API was deployed on an AWS EC2 instance (`ec2-54-87-152-203.compute-1.amazonaws.com`, port 5000) and tested with Postman in JSON format. That instance is no longer running, so use the Docker setup above to try it.

## Project structure

```
database-restapi/
├── docker-compose.yml   # runs the web and db services
├── db/
│   └── Dockerfile       # MongoDB 4.2.8
└── web/
    ├── Dockerfile       # Python 3 image for the API
    ├── requirements.txt
    └── app.py           # Flask-RESTful resources: Register, Store, Get
```
