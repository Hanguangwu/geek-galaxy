# -*- coding: utf-8 -*-
import io, re, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

path = r'C:\Users\tianh\AppData\Local\Temp\toc_bad.js'
data = io.open(path, encoding='utf-8').read()
lines = data.split('\n')
line = lines[10]

marker = "innerHTML = '"
start = line.index(marker) + len(marker)
content = line[start:]

print('total single quotes:', content.count("'"))
print('escaped single quotes:', content.count("\\'"))
print()
for m in re.finditer("'", content):
    i = m.start()
    print('offset', i, '-> context:', repr(content[max(0, i-200):i+200]))
    print()