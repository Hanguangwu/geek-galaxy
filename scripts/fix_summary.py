import io, re

path = r'D:\documents\Hanguangwu\geek-galaxy\src\SUMMARY.md'
data = io.open(path, encoding='utf-8').read()

fixed = re.sub(r'<[^>]+>', lambda m: m.group(0).replace("'", '\u2019'), data)

count = 0
for old, new in zip(data.split('\n'), fixed.split('\n')):
    if old != new:
        count += 1
        print('changed line:', new[:80])

io.open(path, 'w', encoding='utf-8', newline='').write(fixed)
print('total changed lines:', count)