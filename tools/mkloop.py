"""Turn a captured page into a template with one <tbody> replaced by a loop.
Usage: mkloop.py <captured.html> <out.html> <loop_file> [tbody_index]"""
import sys, subprocess, re
subprocess.run([sys.executable, __file__.replace('mkloop.py', 'mkstatic.py'), sys.argv[1], sys.argv[2]], check=True, capture_output=True)
t = open(sys.argv[2]).read()
k = int(sys.argv[4]) if len(sys.argv) > 4 else 0
pos = -1
for _ in range(k + 1):
    pos = t.find('<tbody>', pos + 1)
end = t.find('</tbody>', pos)
t = t[:pos + 7] + '\n' + open(sys.argv[3]).read() + t[end:]
open(sys.argv[2], 'w').write(t)
