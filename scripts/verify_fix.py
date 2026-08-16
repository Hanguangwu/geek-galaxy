import io, os, re, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

root = r'D:\documents\Hanguangwu\geek-galaxy\src'
summary = io.open(os.path.join(root, 'SUMMARY.md'), encoding='utf-8').read()

line = [l for l in summary.split('\n') if 'new Function' in l][0]
link_text = line[line.index('[')+1:line.index(']')]
path = re.search(r'<([^>]+)>', line).group(1)
print('link text has ASCII quotes:', "'" in link_text)
print('path has ASCII quotes:', "'" in path)
print('path has U+2019:', '\u2019' in path)
resolved = os.path.join(root, path.replace('./', '').replace('/', os.sep))
print('file exists:', os.path.exists(resolved))

bad = []
for dirpath, _, files in os.walk(root):
    for f in files:
        if "'" in f:
            bad.append(os.path.join(dirpath, f))
print('files with ASCII quote in name:', len(bad))