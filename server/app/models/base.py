from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Declarative base for all KinLoop models. Models are added from M1 onward."""
