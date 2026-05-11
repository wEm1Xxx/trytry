from peewee import *
from Connection.db_connection import db
from Models.athlete import Athlete
from datetime import datetime, date, timedelta


class SubscriptionType(Model):
    id = AutoField()
    name = CharField(max_length=100)
    trainings_count = IntegerField(null=True)
    days_valid = IntegerField()
    price = DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        database = db
        table_name = 'subscription_types'


class Subscription(Model):
    id = AutoField()
    athlete = ForeignKeyField(Athlete, on_delete='CASCADE')
    subscription_type = ForeignKeyField(SubscriptionType, on_delete='CASCADE')
    trainings_remaining = IntegerField(null=True)
    start_date = DateField()
    end_date = DateField()
    is_active = BooleanField(default=True)
    purchased_at = DateTimeField(default=datetime.now)

    class Meta:
        database = db
        table_name = 'subscriptions'