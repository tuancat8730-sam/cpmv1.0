# Generated from CPM 1.0 schema (admindocs). Table names match Django 1.4 defaults.
from django.db import models


class Action_Tracker(models.Model):
    id = models.AutoField(primary_key=True)
    dateOfAction = models.DateField(null=True, blank=True)
    user = models.CharField(max_length=30, null=True, blank=True)
    sys = models.ForeignKey('systems.System', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    wo = models.ForeignKey('work_orders.Work_Order', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    inv = models.ForeignKey('invoices.Invoice', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    subdT = models.ForeignKey('work_orders.SUBD_Tracker', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    notes = models.TextField(null=True, blank=True)

    class Meta:
        db_table = 'systems_action_tracker'


class Asbuilt(models.Model):
    id = models.AutoField(primary_key=True)
    docfile = models.FileField(max_length=255, null=True, blank=True)

    class Meta:
        db_table = 'systems_asbuilt'


class bd_note(models.Model):
    noteID = models.CharField(max_length=10, primary_key=True)
    noteYear = models.CharField(max_length=4, null=True, blank=True)
    systemID = models.ForeignKey('systems.System', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    noteType = models.CharField(max_length=2, null=True, blank=True)
    note = models.TextField(null=True, blank=True)

    class Meta:
        db_table = 'systems_bd_note'


class Contact_List(models.Model):
    id = models.AutoField(primary_key=True)
    systemID = models.ForeignKey('systems.System', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    contact = models.ForeignKey('contacts.Contact', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    contactFor = models.CharField(max_length=130, null=True, blank=True)

    class Meta:
        db_table = 'systems_contact_list'


class Controller_Type(models.Model):
    id = models.AutoField(primary_key=True)
    controllerType = models.CharField(max_length=150, null=True, blank=True)
    onInstructions = models.TextField(null=True, blank=True)
    offInstructions = models.TextField(null=True, blank=True)

    class Meta:
        db_table = 'systems_controller_type'


class FirstCall(models.Model):
    id = models.AutoField(primary_key=True)
    docfile = models.FileField(max_length=255, null=True, blank=True)

    class Meta:
        db_table = 'systems_firstcall'


class OS_Service(models.Model):
    id = models.AutoField(primary_key=True)
    sys = models.ForeignKey('systems.System', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    osService = models.TextField(null=True, blank=True)
    dateAdded = models.DateField(null=True, blank=True)
    estTime = models.DecimalField(max_digits=20, decimal_places=0, null=True, blank=True)
    isArchived = models.BooleanField(default=False)

    class Meta:
        db_table = 'systems_os_service'


class su_note(models.Model):
    noteID = models.CharField(max_length=10, primary_key=True)
    noteYear = models.CharField(max_length=4, null=True, blank=True)
    systemID = models.ForeignKey('systems.System', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    noteType = models.CharField(max_length=2, null=True, blank=True)
    note = models.TextField(null=True, blank=True)

    class Meta:
        db_table = 'systems_su_note'


class SUBD_Tier(models.Model):
    tierNumber = models.CharField(max_length=2, primary_key=True)
    description = models.CharField(max_length=150, null=True, blank=True)
    suPrice = models.DecimalField(max_digits=20, decimal_places=2, null=True, blank=True)
    bdPrice = models.DecimalField(max_digits=20, decimal_places=2, null=True, blank=True)
    estSUTime = models.DecimalField(max_digits=20, decimal_places=0, null=True, blank=True)
    estBDTime = models.DecimalField(max_digits=20, decimal_places=0, null=True, blank=True)

    class Meta:
        db_table = 'systems_subd_tier'


class System(models.Model):
    billingContact = models.ForeignKey('contacts.Contact', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    installContact = models.ForeignKey('contacts.Contact', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    primaryContact = models.ForeignKey('contacts.Contact', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    secondaryContact = models.ForeignKey('contacts.Contact', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    noticesContact = models.ForeignKey('contacts.Contact', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    whoGetsNotice = models.CharField(max_length=2, null=True, blank=True)
    whoGetsInvoice = models.CharField(max_length=2, null=True, blank=True)
    systemID = models.CharField(max_length=20, primary_key=True)
    proposalNumber = models.CharField(max_length=20, null=True, blank=True)
    isRessy = models.BooleanField(default=False)
    installDate = models.DateField(null=True, blank=True)
    landDescription = models.CharField(max_length=100, null=True, blank=True)
    systemAddress = models.CharField(max_length=150, null=True, blank=True)
    systemCity = models.CharField(max_length=50, null=True, blank=True)
    systemProvince = models.CharField(max_length=60, null=True, blank=True)
    systemPostalCode = models.CharField(max_length=10, null=True, blank=True)
    sysLat = models.DecimalField(max_digits=20, decimal_places=7, null=True, blank=True)
    sysLong = models.DecimalField(max_digits=20, decimal_places=7, null=True, blank=True)
    flowRate = models.DecimalField(max_digits=20, decimal_places=0, null=True, blank=True)
    lowFlowNotes = models.CharField(max_length=255, null=True, blank=True)
    isHoseBibb = models.BooleanField(default=False)
    hasChargedHosebibb = models.BooleanField(default=False)
    hasChargedFeature = models.BooleanField(default=False)
    numZones = models.DecimalField(max_digits=20, decimal_places=0, null=True, blank=True)
    numHeads = models.DecimalField(max_digits=20, decimal_places=0, null=True, blank=True)
    controllerType = models.ForeignKey('systems.Controller_Type', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    routeNum = models.CharField(max_length=5, null=True, blank=True)
    asbuiltFile = models.ForeignKey('systems.Asbuilt', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    mapFile = models.ForeignKey('systems.Map', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    sketch = models.ForeignKey('estimates.Sketch', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    firstCall = models.ForeignKey('systems.FirstCall', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    controllerLocation = models.TextField(null=True, blank=True)
    shutoffLocation = models.TextField(null=True, blank=True)
    mapRequired = models.BooleanField(default=False)
    drivingInstr = models.TextField(null=True, blank=True)
    subdTier = models.ForeignKey('systems.SUBD_Tier', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    customSUPrice = models.DecimalField(max_digits=20, decimal_places=2, null=True, blank=True)
    customBDPrice = models.DecimalField(max_digits=20, decimal_places=2, null=True, blank=True)
    customSUTime = models.DecimalField(max_digits=20, decimal_places=0, null=True, blank=True)
    customBDTime = models.DecimalField(max_digits=20, decimal_places=0, null=True, blank=True)
    customTierExplaination = models.TextField(null=True, blank=True)
    noWorkRequired = models.BooleanField(default=False)
    SUAuthorized = models.BooleanField(default=False)
    BDAuthorized = models.BooleanField(default=False)
    postSeptBD = models.BooleanField(default=False)
    postOctBD = models.BooleanField(default=False)
    canHaveMS8 = models.BooleanField(default=False)
    canHaveSnow = models.BooleanField(default=False)
    needsKey = models.BooleanField(default=False)
    needsPO = models.BooleanField(default=False)
    SUInstrPermOffice = models.TextField(null=True, blank=True)
    SUInstrPermClient = models.TextField(null=True, blank=True)
    SUInstrField = models.TextField(null=True, blank=True)
    moreSUInstrField = models.TextField(null=True, blank=True)
    BDInstrPermOffice = models.TextField(null=True, blank=True)
    BDInstrPermClient = models.TextField(null=True, blank=True)
    BDInstrField = models.TextField(null=True, blank=True)
    moreBDInstrField = models.TextField(null=True, blank=True)
    leaveStaging = models.BooleanField(default=False)
    nwrSUauthBDauthClear = models.BooleanField(default=False)
    contactInfoClear = models.BooleanField(default=False)
    installComplete = models.BooleanField(default=False)
    notNewHomeOwner = models.BooleanField(default=False)
    hasSiteAddress = models.BooleanField(default=False)
    hasSitePostalCode = models.BooleanField(default=False)
    hasSiteCity = models.BooleanField(default=False)
    hasSiteProvince = models.BooleanField(default=False)
    hasRouteNumber = models.BooleanField(default=False)
    hasAsbuilt = models.BooleanField(default=False)
    hasInstallDate = models.BooleanField(default=False)
    numZonesKnown = models.BooleanField(default=False)
    hasControllerType = models.BooleanField(default=False)
    hasControllerLocation = models.BooleanField(default=False)
    hasShutOffLocation = models.BooleanField(default=False)
    hasSUTime = models.BooleanField(default=False)
    hasSUPrice = models.BooleanField(default=False)
    hasBDTime = models.BooleanField(default=False)
    hasBDPrice = models.BooleanField(default=False)
    hasLandDescription = models.BooleanField(default=False)
    hasBillingName = models.BooleanField(default=False)
    hasBillingAddy = models.BooleanField(default=False)
    hasBillingCity = models.BooleanField(default=False)
    hasBillingProvince = models.BooleanField(default=False)
    hasBillingPostalCode = models.BooleanField(default=False)

    class Meta:
        db_table = 'systems_system'


class Map(models.Model):
    id = models.AutoField(primary_key=True)
    docfile = models.FileField(max_length=255, null=True, blank=True)

    class Meta:
        db_table = 'systems_map'


class BD_Info(models.Model):
    id = models.AutoField(primary_key=True)
    systemID = models.ForeignKey('systems.System', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    season = models.DecimalField(max_digits=20, decimal_places=0, null=True, blank=True)
    currYearBDAuthorized = models.BooleanField(default=False)
    currYearBDInstrField = models.TextField(null=True, blank=True)
    currYearBDInstrOffice = models.TextField(null=True, blank=True)
    estTimeForService = models.DecimalField(max_digits=20, decimal_places=2, null=True, blank=True)
    isComplete = models.BooleanField(default=False)

    class Meta:
        db_table = 'systems_bd_info'


class SU_Info(models.Model):
    id = models.AutoField(primary_key=True)
    systemID = models.ForeignKey('systems.System', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    season = models.DecimalField(max_digits=20, decimal_places=0, null=True, blank=True)
    currYearSUAuthorized = models.BooleanField(default=False)
    currYearSUInstrField = models.TextField(null=True, blank=True)
    currYearSUInstrOffice = models.TextField(null=True, blank=True)
    isComplete = models.BooleanField(default=False)

    class Meta:
        db_table = 'systems_su_info'


class Sticky(models.Model):
    id = models.AutoField(primary_key=True)
    dateCreated = models.DateField(null=True, blank=True)
    createdBy = models.ForeignKey('auth.User', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    isTimeSensitive = models.BooleanField(default=False)
    highlight = models.BooleanField(default=False)
    sys = models.ForeignKey('systems.System', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    note = models.TextField(null=True, blank=True)

    class Meta:
        db_table = 'systems_sticky'

