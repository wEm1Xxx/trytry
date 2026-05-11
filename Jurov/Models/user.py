from peewee import *
from Connection.db_connection import db
from datetime import datetime
import bcrypt


class Role(Model):
    id = AutoField()
    name = CharField(max_length=30, unique=True)

    class Meta:
        database = db
        table_name = 'roles'


class User(Model):
    id = AutoField()
    username = CharField(max_length=50, unique=True)
    email = CharField(max_length=100, unique=True)
    password_hash = CharField(max_length=255)
    role = ForeignKeyField(Role, default=3)
    first_name = CharField(max_length=50, null=True)
    last_name = CharField(max_length=50, null=True)
    phone = CharField(max_length=20, null=True)
    birth_date = DateField(null=True)
    created_at = DateTimeField(default=datetime.now)

    class Meta:
        database = db
        table_name = 'users'

    @classmethod
    def create_user(cls, username, email, password, role_id=3, **kwargs):
        password_hash = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
        return cls.create(
            username=username,
            email=email,
            password_hash=password_hash,
            role_id=role_id,
            **kwargs
        )

    def check_password(self, password):
        return bcrypt.checkpw(password.encode(), self.password_hash.encode())

    @classmethod
    def find_by_username(cls, username):
        try:
            return cls.get(cls.username == username)
        except:
            return None

    @classmethod
    def find_by_email(cls, email):
        try:
            return cls.get(cls.email == email)
        except:
            return None

    @classmethod
    def find_by_id(cls, uid):
        try:
            return cls.get_by_id(uid)
        except:
            return None

    def get_role_name(self):
        if self.role_id == 1:
            return 'admin'
        elif self.role_id == 2:
            return 'coach'
        elif self.role_id == 3:
            return 'athlete'
        return 'viewer'

    def get_full_name(self):
        if self.first_name and self.last_name:
            return f"{self.first_name} {self.last_name}"
        return self.first_name or self.last_name or self.username

    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'role_id': self.role_id,
            'role_name': self.get_role_name(),
            'first_name': self.first_name,
            'last_name': self.last_name,
            'phone': self.phone,
            'birth_date': str(self.birth_date) if self.birth_date else None
        }