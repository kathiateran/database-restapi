"""Tests for the database-restapi endpoints, run against an in-memory MongoDB (mongomock)."""
import importlib
import os
import sys

import mongomock
import pymongo
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "web"))


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr(pymongo, "MongoClient", mongomock.MongoClient)
    import app as app_module
    app_module = importlib.reload(app_module)
    return app_module.app.test_client()


def post(client, path, body):
    return client.post(path, json=body).get_json()


def register(client, username="kathia", password="123xyz"):
    return post(client, "/register", {"username": username, "password": password})


def test_register_then_store_and_get(client):
    assert register(client)["status"] == 200
    assert post(client, "/store", {"username": "kathia", "password": "123xyz", "sentence": "Hello"})["status"] == 200
    res = post(client, "/get", {"username": "kathia", "password": "123xyz"})
    assert res == {"status": 200, "sentence": "Hello"}


def test_duplicate_username_is_rejected(client):
    register(client)
    assert register(client)["status"] == 303


def test_unknown_user_gets_302_instead_of_crashing(client):
    res = post(client, "/get", {"username": "nobody", "password": "x"})
    assert res["status"] == 302


def test_wrong_password_gets_302(client):
    register(client)
    res = post(client, "/store", {"username": "kathia", "password": "wrong", "sentence": "Hi"})
    assert res["status"] == 302


def test_tokens_run_out_after_six_calls(client):
    register(client)
    body = {"username": "kathia", "password": "123xyz", "sentence": "Hi"}
    for _ in range(6):
        assert post(client, "/store", body)["status"] == 200
    assert post(client, "/store", body)["status"] == 301
    assert post(client, "/get", {"username": "kathia", "password": "123xyz"})["status"] == 301


def test_missing_fields_get_305(client):
    assert post(client, "/register", {"username": "kathia"})["status"] == 305
    assert client.post("/store", data="not json").get_json()["status"] == 305
