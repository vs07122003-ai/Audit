import json

def test_manage_parties_get(client):
    client.post('/login', data={'username': 'Signages Maker', 'password': '09022017'})
    response = client.get('/parties')
    assert response.status_code == 200
    assert b"Manage Parties" in response.data

def test_add_party(client, mock_parties):
    client.post('/login', data={'username': 'Signages Maker', 'password': '09022017'})
    response = client.post('/parties', data={
        'action': 'add',
        'party_name': 'New Party Test',
        'party_gst': 'NEWGST123456789'
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b"New Party Test" in response.data
    # Verify in the JSON file (mocked)
    from main import load_parties
    parties = load_parties()
    assert "New Party Test" in parties
    assert parties["New Party Test"] == "NEWGST123456789"

def test_delete_party(client, mock_parties):
    client.post('/login', data={'username': 'Signages Maker', 'password': '09022017'})
    response = client.post('/parties', data={
        'action': 'delete',
        'party_name': 'Hindustan Enterprises'
    }, follow_redirects=True)
    assert b"Hindustan Enterprises" not in response.data
    # Verify in the JSON file
    from main import load_parties
    parties = load_parties()
    assert "Hindustan Enterprises" not in parties

def test_api_parties(client, mock_parties):
    client.post('/login', data={'username': 'Signages Maker', 'password': '09022017'})
    response = client.get('/api/parties')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert "Hindustan Enterprises" in data
