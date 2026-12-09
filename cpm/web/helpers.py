"""Small helpers shared by the CPM page views."""
import re


def split_route(route_num):
    """'A96' -> ('A', '96'), as the old All Systems page shows Route Base / Route Index."""
    m = re.match(r'^([A-Za-z]*)(\d*)', route_num or '')
    return (m.group(1), m.group(2)) if m else ('', '')
