"""
Database as a service REST API.

- A user registers with a username and password and starts with 6 tokens.
- Storing a sentence costs 1 token.
- Retrieving the stored sentence costs 1 token.
"""
import os

import bcrypt
from flask import Flask, jsonify, request
from flask_restful import Api, Resource
from pymongo import MongoClient

app = Flask(__name__)
api = Api(app)

client = MongoClient(os.environ.get("MONGO_URI", "mongodb://db:27017"))
db = client.SentencesDatabase
users = db["Users"]

STARTING_TOKENS = 6


def missing_fields(posted_data, fields):
    """Return the required fields that are missing or empty in the request body."""
    return [field for field in fields if not posted_data.get(field)]


def missing_response(fields):
    return jsonify({
        "status": 305,
        "msg": "Missing required fields: " + ", ".join(fields),
    })


def user_exists(username):
    return users.count_documents({"Username": username}, limit=1) > 0


def verify_pw(username, password):
    """Check the password against the stored Bcrypt hash. Unknown users fail the check."""
    user = users.find_one({"Username": username})
    if user is None:
        return False
    hashed_pw = user["Password"]
    return bcrypt.checkpw(password.encode("utf8"), hashed_pw)


def count_tokens(username):
    return users.find_one({"Username": username})["Tokens"]


def check_user(posted_data):
    """Verify credentials and token balance. Returns an error response, or None if the user can continue."""
    username = posted_data["username"]
    password = posted_data["password"]

    if not verify_pw(username, password):
        return jsonify({"status": 302, "msg": "Invalid username or password"})

    if count_tokens(username) <= 0:
        return jsonify({"status": 301, "msg": "You're out of tokens"})

    return None


class Register(Resource):
    def post(self):
        posted_data = request.get_json(silent=True) or {}

        missing = missing_fields(posted_data, ["username", "password"])
        if missing:
            return missing_response(missing)

        username = posted_data["username"]
        password = posted_data["password"]

        if user_exists(username):
            return jsonify({"status": 303, "msg": "Username already exists"})

        hashed_pw = bcrypt.hashpw(password.encode("utf8"), bcrypt.gensalt())

        users.insert_one({
            "Username": username,
            "Password": hashed_pw,
            "Sentence": "",
            "Tokens": STARTING_TOKENS,
        })

        return jsonify({"status": 200, "msg": "You successfully signed up for the API"})


class Store(Resource):
    def post(self):
        posted_data = request.get_json(silent=True) or {}

        missing = missing_fields(posted_data, ["username", "password", "sentence"])
        if missing:
            return missing_response(missing)

        error = check_user(posted_data)
        if error:
            return error

        # Store the sentence and take one token away
        users.update_one(
            {"Username": posted_data["username"]},
            {"$set": {"Sentence": posted_data["sentence"]}, "$inc": {"Tokens": -1}},
        )

        return jsonify({"status": 200, "msg": "Sentence saved successfully"})


class Get(Resource):
    def post(self):
        posted_data = request.get_json(silent=True) or {}

        missing = missing_fields(posted_data, ["username", "password"])
        if missing:
            return missing_response(missing)

        error = check_user(posted_data)
        if error:
            return error

        # Reading the sentence costs one token
        user = users.find_one_and_update(
            {"Username": posted_data["username"]},
            {"$inc": {"Tokens": -1}},
        )

        return jsonify({"status": 200, "sentence": str(user["Sentence"])})


api.add_resource(Register, "/register")
api.add_resource(Store, "/store")
api.add_resource(Get, "/get")


if __name__ == "__main__":
    app.run(host="0.0.0.0", debug=os.environ.get("FLASK_DEBUG") == "1", use_reloader=False)
