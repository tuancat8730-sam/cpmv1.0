# Generated from CPM 1.0 schema (admindocs). Table names match Django 1.4 defaults.
from django.db import models


class Account_Transaction(models.Model):
    id = models.AutoField(primary_key=True)
    PO = models.ForeignKey('accounting.PO_Budget_Item', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    inv = models.ForeignKey('invoices.Invoice', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    lineItem = models.ForeignKey('invoices.Invoice_Line_Item', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    debitCredit = models.CharField(max_length=2, null=True, blank=True)
    amt = models.DecimalField(max_digits=20, decimal_places=2, null=True, blank=True)
    transDate = models.DateField(null=True, blank=True)
    pmtType = models.CharField(max_length=2, null=True, blank=True)
    chqNum = models.CharField(max_length=10, null=True, blank=True)
    account = models.ForeignKey('accounting.Account', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    jeNum = models.CharField(max_length=10, null=True, blank=True)
    poSplitName = models.CharField(max_length=256, null=True, blank=True)
    fiscalYear = models.CharField(max_length=4, null=True, blank=True)
    transNotes = models.TextField(null=True, blank=True)
    createdBy = models.CharField(max_length=20, null=True, blank=True)
    clearedBank = models.BooleanField(default=False)
    clearedBy = models.CharField(max_length=30, null=True, blank=True)
    dateCleared = models.DateField(null=True, blank=True)
    statement_group = models.ForeignKey('accounting.Statement', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    statement_locked = models.BooleanField(default=False)

    class Meta:
        db_table = 'accounting_account_transaction'


class Account_Type(models.Model):
    id = models.AutoField(primary_key=True)
    acctType = models.CharField(max_length=25, null=True, blank=True)

    class Meta:
        db_table = 'accounting_account_type'


class Account(models.Model):
    id = models.AutoField(primary_key=True)
    aType = models.ForeignKey('accounting.Account_Type', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    acctName = models.CharField(max_length=40, null=True, blank=True)

    class Meta:
        db_table = 'accounting_account'


class Expense_Sub_Category(models.Model):
    id = models.AutoField(primary_key=True)
    subCategory = models.CharField(max_length=40, null=True, blank=True)
    hasGST = models.BooleanField(default=False)

    class Meta:
        db_table = 'accounting_expense_sub_category'


class Expense_Sub_Sub_Category(models.Model):
    id = models.AutoField(primary_key=True)
    subSubCategory = models.CharField(max_length=40, null=True, blank=True)
    hasGST = models.BooleanField(default=False)

    class Meta:
        db_table = 'accounting_expense_sub_sub_category'


class Expense_Type(models.Model):
    id = models.AutoField(primary_key=True)
    expenseType = models.CharField(max_length=40, null=True, blank=True)
    hasGST = models.BooleanField(default=False)

    class Meta:
        db_table = 'accounting_expense_type'


class PO_Budget_Item(models.Model):
    id = models.AutoField(primary_key=True)
    division = models.CharField(max_length=2, null=True, blank=True)
    eType = models.ForeignKey('accounting.Expense_Type', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    eSubType = models.ForeignKey('accounting.Expense_Sub_Category', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    eSubSubType = models.ForeignKey('accounting.Expense_Sub_Sub_Category', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    budgetAmount = models.DecimalField(max_digits=20, decimal_places=2, null=True, blank=True)
    isUsed = models.BooleanField(default=False)
    isSplitEntry = models.BooleanField(default=False)
    splitEntryName = models.CharField(max_length=256, null=True, blank=True)
    gst = models.CharField(max_length=2, null=True, blank=True)
    budgetYear = models.DecimalField(max_digits=20, decimal_places=0, null=True, blank=True)
    creationDate = models.DateField(null=True, blank=True)
    transDate = models.DateField(null=True, blank=True)
    purchasedBy = models.ForeignKey('staff.Employee', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    businessName = models.CharField(max_length=50, null=True, blank=True)
    poNumber = models.CharField(max_length=10, null=True, blank=True)
    paidWith = models.CharField(max_length=2, null=True, blank=True)
    chqNum = models.CharField(max_length=10, null=True, blank=True)
    gstAmount = models.DecimalField(max_digits=20, decimal_places=2, null=True, blank=True)
    amt = models.DecimalField(max_digits=20, decimal_places=2, null=True, blank=True)
    amtOS = models.DecimalField(max_digits=20, decimal_places=2, null=True, blank=True)
    commitTrans = models.CharField(max_length=2, null=True, blank=True)
    usageNotes = models.TextField(null=True, blank=True)
    notes = models.TextField(null=True, blank=True)
    colorCode = models.CharField(max_length=7, null=True, blank=True)

    class Meta:
        db_table = 'accounting_po_budget_item'


class Statement(models.Model):
    id = models.AutoField(primary_key=True)
    title = models.CharField(max_length=200, null=True, blank=True)
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    is_locked = models.BooleanField(default=False)
    locked_by = models.CharField(max_length=60, null=True, blank=True)
    statement_type = models.ForeignKey('accounting.Account', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    is_archived = models.BooleanField(default=False)

    class Meta:
        db_table = 'accounting_statement'

