import zlib, re, base64

with open("file.pdf", "rb") as f:
    data = f.read()

stream_start = data.index(b'stream\n') + len(b'stream\n')
endstream_idx = data.index(b'endstream')
raw = data[stream_start:endstream_idx].rstrip(b'\n')

decoded = base64.a85decode(raw, adobe=True)
content = zlib.decompress(decoded).decode('latin-1')

current_color = (0, 0, 0)
result = []

for line in content.split('\n'):
    line = line.strip()
    if line.endswith('rg'):
        p = line.split()
        current_color = (float(p[0]), float(p[1]), float(p[2]))
    elif 'Tm' in line and 'Tj' in line:
        m = re.search(r'1 0 0 1 ([\d.]+) ([\d.]+) Tm \((.+?)\) Tj', line)
        if m:
            char = m.group(3).replace('\\(','(').replace('\\)',')')
            result.append((float(m.group(1)), float(m.group(2)), char, current_color))

result.sort(key=lambda t: (-t[1], t[0]))

binary = ''.join(
    '1' if col[2] > 0 else '0'
    for x, y, c, col in result if c != ' '
)

flag = ''
for i in range(0, len(binary) - 7, 8):
    ch = chr(int(binary[i:i+8], 2))
    if ch == '\x00':
        break
    flag += ch

print("FLAG:", flag)


