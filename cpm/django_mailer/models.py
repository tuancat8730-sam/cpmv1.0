# Generated from CPM 1.0 schema (admindocs). Table names match Django 1.4 defaults.
from django.db import models


class Log(models.Model):
    id = models.AutoField(primary_key=True)
    message = models.ForeignKey('django_mailer.Message', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    result = models.PositiveSmallIntegerField(null=True, blank=True)
    date = models.DateTimeField(null=True, blank=True)
    log_message = models.TextField(null=True, blank=True)

    class Meta:
        db_table = 'django_mailer_log'


class Message(models.Model):
    id = models.AutoField(primary_key=True)
    to_address = models.CharField(max_length=200, null=True, blank=True)
    from_address = models.CharField(max_length=200, null=True, blank=True)
    subject = models.CharField(max_length=255, null=True, blank=True)
    encoded_message = models.TextField(null=True, blank=True)
    date_created = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'django_mailer_message'


class QueuedMessage(models.Model):
    id = models.AutoField(primary_key=True)
    message = models.ForeignKey('django_mailer.Message', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    priority = models.PositiveSmallIntegerField(null=True, blank=True)
    deferred = models.DateTimeField(null=True, blank=True)
    retries = models.PositiveIntegerField(null=True, blank=True)
    date_queued = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'django_mailer_queuedmessage'


class Blacklist(models.Model):
    id = models.AutoField(primary_key=True)
    email = models.EmailField(max_length=75, null=True, blank=True)
    date_added = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'django_mailer_blacklist'

