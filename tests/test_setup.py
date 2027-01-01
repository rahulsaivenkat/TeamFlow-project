from sqlalchemy import text

def test_database_isolation(test_engine):

    with test_engine.connect() as connection:

        database_name = connection.execute(
            text("SELECT current_database()")
        ).scalar_one()

    assert database_name == "teamflow_test_db"

def test_protected_endpoint(client):

    response = client.get("/users/me")

    assert response.status_code == 401

    assert response.json()["code"] == "unauthorized"