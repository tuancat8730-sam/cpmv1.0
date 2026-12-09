# Generated from CPM 1.0 schema (admindocs). Table names match Django 1.4 defaults.
from django.db import models


class ApiKey(models.Model):
    id = models.AutoField(primary_key=True)
    user = models.ForeignKey('auth.User', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    key = models.CharField(max_length=256, null=True, blank=True)
    created = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'tastypie_apikey'


class ApiAccess(models.Model):
    id = models.AutoField(primary_key=True)
    identifier = models.CharField(max_length=255, null=True, blank=True)
    url = models.CharField(max_length=255, null=True, blank=True)
    request_method = models.CharField(max_length=10, null=True, blank=True)
    accessed = models.PositiveIntegerField(null=True, blank=True)

    class Meta:
        db_table = 'tastypie_apiaccess'

