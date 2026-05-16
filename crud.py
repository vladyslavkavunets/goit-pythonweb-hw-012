from sqlalchemy.orm import Session
import models, schemas, auth


def get_user_by_email(db: Session, email: str):
    """
    Отримує користувача з бази даних за його електронною поштою.

    :param db: Сесія бази даних.
    :type db: Session
    :param email: Електронна пошта користувача.
    :type email: str
    :return: Об'єкт користувача або None.
    :rtype: models.User | None
    """
    return db.query(models.User).filter(models.User.email == email).first()


def create_user(db: Session, user: schemas.UserCreate):
    """
    Створює нового користувача з хешованим паролем.

    :param db: Сесія бази даних.
    :type db: Session
    :param user: Дані для створення користувача.
    :type user: schemas.UserCreate
    :return: Створений користувач.
    :rtype: models.User
    """
    hashed_password = auth.get_password_hash(user.password)
    db_user = models.User(email=user.email, password=hashed_password)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def update_avatar(db: Session, email: str, url: str):
    """
    Оновлює URL аватарки користувача.

    :param db: Сесія бази даних.
    :type db: Session
    :param email: Електронна пошта користувача.
    :type email: str
    :param url: Нове посилання на аватарку.
    :type url: str
    :return: Оновлений користувач.
    :rtype: models.User
    """
    user = get_user_by_email(db, email)
    user.avatar_url = url
    db.commit()
    return user


def confirm_email(db: Session, email: str):
    """
    Встановлює статус підтвердження електронної пошти користувача.

    :param db: Сесія бази даних.
    :type db: Session
    :param email: Електронна пошта користувача.
    :type email: str
    """
    user = get_user_by_email(db, email)
    user.confirmed = True
    db.commit()


def update_password(db: Session, email: str, new_password: str):
    """
    Оновлює пароль користувача на новий.

    :param db: Сесія бази даних.
    :type db: Session
    :param email: Електронна пошта користувача.
    :type email: str
    :param new_password: Новий пароль.
    :type new_password: str
    :return: Оновлений користувач.
    :rtype: models.User
    """
    user = get_user_by_email(db, email)
    user.password = auth.get_password_hash(new_password)
    db.commit()
    return user


def get_contacts(db: Session, user_id: int, skip: int = 0, limit: int = 100):
    """
    Отримує список контактів для конкретного користувача.

    :param db: Сесія бази даних.
    :type db: Session
    :param user_id: Ідентифікатор власника (користувача).
    :type user_id: int
    :param skip: Скільки записів пропустити (для пагінації).
    :type skip: int
    :param limit: Максимальна кількість записів.
    :type limit: int
    :return: Список об'єктів контактів.
    :rtype: List[models.Contact]
    """
    return (
        db.query(models.Contact)
        .filter(models.Contact.owner_id == user_id)
        .offset(skip)
        .limit(limit)
        .all()
    )


def create_contact(db: Session, contact: schemas.ContactCreate, user_id: int):
    """
    Створює новий контакт і прив'язує його до користувача.

    :param db: Сесія бази даних.
    :type db: Session
    :param contact: Дані нового контакту.
    :type contact: schemas.ContactCreate
    :param user_id: Ідентифікатор власника.
    :type user_id: int
    :return: Створений контакт.
    :rtype: models.Contact
    """
    db_contact = models.Contact(**contact.model_dump(), owner_id=user_id)
    db.add(db_contact)
    db.commit()
    db.refresh(db_contact)
    return db_contact
