import unittest
from sqlalchemy.orm import Session
import crud, schemas, models
from tests.conftest import TestingSessionLocal


class TestCRUD(unittest.TestCase):

    def setUp(self):
        self.session = TestingSessionLocal()

    def tearDown(self):
        self.session.query(models.Contact).delete()
        self.session.query(models.User).delete()
        self.session.commit()
        self.session.close()

    def test_create_user(self):
        user_data = schemas.UserCreate(email="crud@test.com", password="password")
        user = crud.create_user(self.session, user_data)
        self.assertEqual(user.email, "crud@test.com")
        self.assertIsNotNone(user.id)

    def test_get_user_by_email(self):
        user_data = schemas.UserCreate(email="get@test.com", password="password")
        crud.create_user(self.session, user_data)

        user = crud.get_user_by_email(self.session, "get@test.com")
        self.assertIsNotNone(user)
        self.assertEqual(user.email, "get@test.com")

    def test_create_contact(self):
        user_data = schemas.UserCreate(email="owner@test.com", password="pwd")
        owner = crud.create_user(self.session, user_data)

        contact_data = schemas.ContactCreate(
            first_name="Ivan",
            last_name="Franko",
            email="ivan@mail.com",
            phone="123",
            birthday="1856-08-27",
        )
        contact = crud.create_contact(self.session, contact_data, owner.id)
        self.assertEqual(contact.first_name, "Ivan")
        self.assertEqual(contact.owner_id, owner.id)
