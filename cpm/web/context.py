"""Template context shared by every CPM page (main nav, season warning)."""
import datetime
from django.conf import settings

MAIN_NAV = [
    ('/estimates/', 'Estimates', 'estimates'),
    ('/systems/', 'Irrigation', 'systems'),
    ('/snow/all/0/', 'Snow', 'snow'),
    ('/lawn/all/0/', 'Lawn', 'lawn'),
    ('/contacts/', 'Contacts', 'contacts'),
    ('/work-orders/service/', 'WOs  ', 'wos'),
    ('/schedule/service/', 'Schedule', 'schedule'),
    ('/stickies/', 'Stickies ', 'stickies'),
    ('/accounting/unpaid-invoices/', 'Acct', 'acct'),
    ('/management/', 'Mgmt', 'mgmt'),
]
PREFIX_NAV = [('/estimates/', 'estimates'), ('/systems/', 'systems'), ('/snow/', 'snow'), ('/lawn/', 'lawn'),
              ('/contacts/', 'contacts'), ('/work-orders/', 'wos'), ('/schedule/', 'schedule'), ('/stickies/', 'stickies'),
              ('/accounting/', 'acct'), ('/invoices/', 'acct'), ('/management/', 'mgmt'), ('/staff/', 'mgmt')]


def cpm(request):
    nav = ''
    for p, k in PREFIX_NAV:
        if request.path.startswith(p):
            nav = k
            break
    if request.path == '/':
        nav = 'systems'
    season_behind = False
    try:
        from cpm.misc.models import CPM_Settings
        s = CPM_Settings.objects.first()
        season = getattr(s, 'season', None)
        if season and int(season) < datetime.date.today().year:
            season_behind = True
    except Exception:
        pass
    return {'main_nav': MAIN_NAV, 'nav': nav, 'season_behind': season_behind,
            'read_only_banner': getattr(settings, 'CPM_READ_ONLY_BANNER', False)}
