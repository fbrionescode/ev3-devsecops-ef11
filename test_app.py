from app import app

def test_hello_endpoint():
    client = app.test_client()
    response = client.get('/hello?name=DevSecOps')
    assert response.status_code == 200
    assert b"Hello, DevSecOps!" in response.data