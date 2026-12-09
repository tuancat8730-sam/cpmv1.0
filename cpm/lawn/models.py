# Generated from CPM 1.0 schema (admindocs). Table names match Django 1.4 defaults.
from django.db import models


class Lawn_Job(models.Model):
    id = models.AutoField(primary_key=True)
    year = models.DecimalField(max_digits=20, decimal_places=0, null=True, blank=True)
    billingContact = models.ForeignKey('contacts.Contact', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    address = models.CharField(max_length=150, null=True, blank=True)
    city = models.CharField(max_length=150, null=True, blank=True)
    postalCode = models.CharField(max_length=7, null=True, blank=True)
    province = models.CharField(max_length=2, null=True, blank=True)
    addyIsBilling = models.BooleanField(default=False)
    fieldInstructions = models.TextField(null=True, blank=True)
    officeInstructions = models.TextField(null=True, blank=True)
    price = models.DecimalField(max_digits=20, decimal_places=2, null=True, blank=True)
    isQuickPay = models.BooleanField(default=False)
    routeNum = models.IntegerField(null=True, blank=True)
    isActive = models.BooleanField(default=False)
    colorCode = models.CharField(max_length=10, null=True, blank=True)

    class Meta:
        db_table = 'lawn_lawn_job'

