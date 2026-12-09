# Generated from CPM 1.0 schema (admindocs). Table names match Django 1.4 defaults.
from django.db import models


class SUBD_History(models.Model):
    id = models.AutoField(primary_key=True)
    subdNum = models.ForeignKey('work_orders.SUBD_Tracker', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    actionDate = models.DateField(null=True, blank=True)
    action = models.TextField(null=True, blank=True)
    usr = models.CharField(max_length=100, null=True, blank=True)

    class Meta:
        db_table = 'work_orders_subd_history'


class SUBD_Location(models.Model):
    id = models.AutoField(primary_key=True)
    location = models.CharField(max_length=50, null=True, blank=True)
    isSULocation = models.BooleanField(default=False)
    isBDLocation = models.BooleanField(default=False)

    class Meta:
        db_table = 'work_orders_subd_location'


class SUBD_Tracker(models.Model):
    id = models.AutoField(primary_key=True)
    sys = models.ForeignKey('systems.System', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    subd = models.CharField(max_length=1, null=True, blank=True)
    ssn = models.CharField(max_length=5, null=True, blank=True)
    leaveStaging = models.BooleanField(default=False)
    approved = models.BooleanField(default=False)
    declined = models.BooleanField(default=False)
    cancelled = models.BooleanField(default=False)
    prev_loc = models.ForeignKey('work_orders.SUBD_Location', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    curr_loc = models.ForeignKey('work_orders.SUBD_Location', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    next_loc = models.ForeignKey('work_orders.SUBD_Location', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    firstNoticeSent = models.BooleanField(default=False)
    secondNoticeSent = models.BooleanField(default=False)
    snailNoticeSent = models.BooleanField(default=False)
    firstNoticeFailed = models.BooleanField(default=False)
    secondNoticeFailed = models.BooleanField(default=False)
    noticesSkipped = models.BooleanField(default=False)
    ready_for_wo = models.BooleanField(default=False)
    wo_generated = models.BooleanField(default=False)
    wo_complete = models.BooleanField(default=False)
    wo = models.ForeignKey('work_orders.Work_Order', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    currYearInstrField = models.TextField(null=True, blank=True)
    currYearInstrOffice = models.TextField(null=True, blank=True)
    estTimeForService = models.DecimalField(max_digits=20, decimal_places=2, null=True, blank=True)
    postOct1 = models.BooleanField(default=False)
    ms8 = models.BooleanField(default=False)
    ignoreErrors = models.BooleanField(default=False)

    class Meta:
        db_table = 'work_orders_subd_tracker'


class WO_Labour(models.Model):
    id = models.AutoField(primary_key=True)
    woID = models.ForeignKey('work_orders.Work_Order', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    dateOfWork = models.DateField(null=True, blank=True)
    numWorkers = models.DecimalField(max_digits=20, decimal_places=0, null=True, blank=True)
    numHours = models.DecimalField(max_digits=20, decimal_places=2, null=True, blank=True)
    leadWorker = models.ForeignKey('staff.Employee', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    labType = models.ForeignKey('labour.Labour_Costs', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    isWarranty = models.CharField(max_length=3, null=True, blank=True)
    taskCompleted = models.TextField(null=True, blank=True)

    class Meta:
        db_table = 'work_orders_wo_labour'


class WO_Product_Used(models.Model):
    id = models.AutoField(primary_key=True)
    woID = models.ForeignKey('work_orders.Work_Order', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    cid = models.ForeignKey('products.Product', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    qty = models.DecimalField(max_digits=20, decimal_places=0, null=True, blank=True)
    isWarranty = models.CharField(max_length=3, null=True, blank=True)

    class Meta:
        db_table = 'work_orders_wo_product_used'


class WOPic(models.Model):
    id = models.AutoField(primary_key=True)
    docfile = models.FileField(max_length=255, null=True, blank=True)

    class Meta:
        db_table = 'work_orders_wopic'


class WOPictures(models.Model):
    id = models.AutoField(primary_key=True)
    wo = models.ForeignKey('work_orders.Work_Order', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    pic = models.ForeignKey('work_orders.WOPic', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')

    class Meta:
        db_table = 'work_orders_wopictures'


class Work_Order(models.Model):
    woID = models.CharField(max_length=25, primary_key=True)
    woType = models.CharField(max_length=2, null=True, blank=True)
    systemID = models.ForeignKey('systems.System', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    notesToCrew = models.TextField(null=True, blank=True)
    notesToOffice = models.TextField(null=True, blank=True)
    dateWOCreated = models.DateField(null=True, blank=True)
    dateWORequired = models.DateField(null=True, blank=True)
    dateCompleted = models.DateField(null=True, blank=True)
    dateTimeCompleted = models.DateTimeField(null=True, blank=True)
    numDays = models.DecimalField(max_digits=20, decimal_places=0, null=True, blank=True)
    numHours = models.DecimalField(max_digits=20, decimal_places=0, null=True, blank=True)
    isComplete = models.BooleanField(default=False)
    isScheduled = models.BooleanField(default=False)
    hasAppointment = models.BooleanField(default=False)
    schedulingConsiderations = models.CharField(max_length=1000, null=True, blank=True)
    fieldSchedulingConsiderations = models.CharField(max_length=1000, null=True, blank=True)
    problemDescription = models.TextField(null=True, blank=True)
    resolution = models.TextField(null=True, blank=True)
    serviceFromBD = models.TextField(null=True, blank=True)
    serviceFromBDEstTime = models.DecimalField(max_digits=20, decimal_places=2, null=True, blank=True)
    createdBy = models.CharField(max_length=20, null=True, blank=True)
    completedBy = models.CharField(max_length=20, null=True, blank=True)
    numWorkers = models.DecimalField(max_digits=20, decimal_places=0, null=True, blank=True)
    finishLead = models.ForeignKey('staff.Employee', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    invoiceCreated = models.CharField(max_length=3, null=True, blank=True)
    placeInvoiceOnHold = models.BooleanField(default=False)
    invoiceHoldReason = models.TextField(null=True, blank=True)
    notesForInvoice = models.TextField(null=True, blank=True)
    colorCode = models.CharField(max_length=8, null=True, blank=True)
    ms8 = models.BooleanField(default=False)
    postSeptBD = models.BooleanField(default=False)
    postOctBD = models.BooleanField(default=False)
    poNumber = models.CharField(max_length=25, null=True, blank=True)
    archived = models.BooleanField(default=False)
    callDayAhead = models.BooleanField(default=False)

    class Meta:
        db_table = 'work_orders_work_order'


class WO_Groups(models.Model):
    id = models.AutoField(primary_key=True)
    originalWO = models.ForeignKey('work_orders.Work_Order', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    additionalWO = models.ForeignKey('work_orders.Work_Order', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')

    class Meta:
        db_table = 'work_orders_wo_groups'

