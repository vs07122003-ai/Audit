import pytest
import os
import json
from main import app as flask_app

@pytest.fixture
def app():
    flask_app.config.update({
        "TESTING": True,
        "SECRET_KEY": "test_secret_key"
    })
    return flask_app

@pytest.fixture
def client(app):
    return app.test_client()

@pytest.fixture
def runner(app):
    return app.test_cli_runner()

@pytest.fixture
def mock_parties(tmp_path):
    parties_file = tmp_path / "parties.json"
    data = {"Hindustan Enterprises": "29AFHPP0687G1Z2"}
    parties_file.write_text(json.dumps(data))
    
    # Patch the real PARTIES_FILE path in main.py
    import main
    original_path = main.PARTIES_FILE
    main.PARTIES_FILE = str(parties_file)
    
    yield data
    
    # Restore original path
    main.PARTIES_FILE = original_path
