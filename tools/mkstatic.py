"""Make a Django template from a captured CPM 1.0 page: keeps its subnav rows and content block verbatim.
Usage: mkstatic.py <captured.html> <out_template.html>"""
import re, sys
h = open(sys.argv[1], errors='replace').read()
a = h.find('<ul id="main_nav">'); a = h.find('</tr>', a) + 5
b = h.find('</table>', a)
sub = h[a:b].strip('\n')
c = h.find('<div class="container_16">     \n      <div class="grid_16">\n        <br>')
c = h.find('<br>', c) + 4
d = h.rfind('      </div>\n    </div>\n  \t<br />')
body = h[c:d]
body = re.sub(r"<input type='hidden' name='csrfmiddlewaretoken' value='[^']*' />", '{% csrf_token %}', body)
body = body.replace('{%', '{% templatetag openblock %}') if False else body
out = '{% extends "web/base.html" %}\n{% block subnav %}' + sub + '\n{% endblock %}\n{% block content %}' + body + '{% endblock %}\n'
open(sys.argv[2], 'w').write(out)
print(len(sub), len(body))
