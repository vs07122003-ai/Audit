def test_login_page_loads(client):
    response = client.get('/login')
    assert response.status_code == 200
    assert b"Login - Signages Maker Audit" in response.data

def test_login_success(client):
    response = client.post('/login', data={'username': 'Signages Maker', 'password': '09022017'}, follow_redirects=True)
    assert response.status_code == 200
    assert b"Signages Maker Audit" in response.data
    # Check if session is set (indirectly by accessing a protected route)
    home_response = client.get('/')
    assert home_response.status_code == 200

def test_login_failure(client):
    response = client.post('/login', data={'username': 'Wrong', 'password': 'User'}, follow_redirects=True)
    assert response.status_code == 200
    assert b"Invalid credentials" in response.data

def test_logout(client):
    # Log in first
    client.post('/login', data={'username': 'Signages Maker', 'password': '09022017'})
    response = client.get('/logout', follow_redirects=True)
    assert response.status_code == 200
    assert b"Login - Signages Maker Audit" in response.data
    # Verify redirected after logout when accessing home
    home_response = client.get('/', follow_redirects=True)
    assert b"Login - Signages Maker Audit" in home_response.data

def test_protected_routes(client):
    routes = ['/', '/input_audit', '/output_audit', '/parties']
    for route in routes:
        response = client.get(route)
        assert response.status_code == 302
        assert '/login' in response.headers['Location']
