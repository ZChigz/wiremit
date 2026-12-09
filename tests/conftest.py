import pytest

from app.app import create_app
from app.models import Customer, Recipient, db

@pytest.fixture
def client():
    app = create_app({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite://",
    })

    with app.app_context():
        db.create_all()
        db.session.add(Customer(
            id=1,
            name="Test Customer",
            email="customer@example.com",
        ))
        db.session.add(Recipient(
            id=1,
            customer_id=1,
            name="Test Recipient",
        ))
        db.session.commit()

        with app.test_client() as client:
            yield client

        db.session.remove()
        db.drop_all()