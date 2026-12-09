# Generated from CPM 1.0 schema (admindocs). Table names match Django 1.4 defaults.
from django.db import models


class Product(models.Model):
    CID = models.CharField(max_length=5, primary_key=True)
    commonName = models.CharField(max_length=40, null=True, blank=True)
    estimatePrice = models.DecimalField(max_digits=20, decimal_places=2, null=True, blank=True)
    servicePrice = models.DecimalField(max_digits=20, decimal_places=2, null=True, blank=True)
    capitalCost = models.DecimalField(max_digits=20, decimal_places=2, null=True, blank=True)
    estimateOnly = models.BooleanField(default=False)
    notes = models.TextField(null=True, blank=True)
    appOrder = models.DecimalField(max_digits=20, decimal_places=0, null=True, blank=True)

    class Meta:
        db_table = 'products_product'

