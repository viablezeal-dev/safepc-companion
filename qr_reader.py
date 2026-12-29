"""Strict reader for a single upright, tightly cropped QR screenshot (versions 1–6).

Only standard byte, numeric and alphanumeric data. Require intact format bits
and block parity. Never attempt to visit, launch or store decoded content.
"""
from urllib.parse import urlsplit
from scam_check import inspect_message

# (number of blocks, total data bytes), ordered by QR format level M,L,H,Q.
LAYOUT = (
    ((1, 16), (1, 19), (1, 9), (1, 13)),
    ((1, 28), (1, 34), (1, 16), (1, 22)),
    ((1, 44), (1, 55), (2, 26), (2, 34)),
    ((2, 64), (1, 80), (4, 36), (2, 48)),
    ((2, 86), (1, 108), (4, 46), (4, 62)),
    ((4, 108), (2, 136), (4, 60), (4, 76)),
)
ALPHABET = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ $%*+-./:'


def check(condition):
    if not condition:
        raise ValueError('Unreadable or unsupported QR code')


def format_info(grid):
    n = len(grid)
    a = [grid[i][8] for i in range(6)] + [grid[7][8], grid[8][8], grid[8][7]]
    a += [grid[8][i] for i in range(5, -1, -1)]
    b = [grid[8][n-1-i] for i in range(8)] + [grid[i][8] for i in range(n-7, n)]
    check(a == b)
    info = sum(bit << i for i, bit in enumerate(a)) ^ 0x5412
    rem = info
    for i in range(14, 9, -1):
        if rem & (1 << i):
            rem ^= 0x537 << (i-10)
    check(rem == 0)
    return info >> 13, (info >> 10) & 7


def data_bits(grid, mask):
    n = len(grid)
    upward = True
    right = n-1
    while right >= 1:
        if right == 6:
            right -= 1
        for y in (range(n-1, -1, -1) if upward else range(n)):
            for x in (right, right-1):
                if x == 6 or y == 6 or (x <= 8 and y <= 8) or (x >= n-8 and y <= 8) or (x <= 8 and y >= n-8):
                    continue
                if n > 21 and abs(x-(n-7)) <= 2 and abs(y-(n-7)) <= 2:
                    continue
                product = x*y
                tests = ((x+y)%2, y%2, x%3, (x+y)%3, (y//2+x//3)%2,
                         product%2+product%3, (product%2+product%3)%2, (product%3+(x+y)%2)%2)
                yield grid[y][x] ^ int(tests[mask] == 0)
        upward = not upward
        right -= 2


def valid_block(block, parity):
    # QR Reed-Solomon error detection only. Reject damaged blocks.
    exp = [1]
    for _ in range(254):
        v = exp[-1] << 1
        exp.append(v ^ 0x11d if v >= 256 else v)
    log = {v: i for i, v in enumerate(exp)}
    for i in range(parity):
        acc = 0
        for byte in block:
            acc = (exp[(log[acc]+i) % 255] if acc else 0) ^ byte
        if acc:
            return False
    return True


def payload(grid, version):
    level, mask = format_info(grid)
    count, size = LAYOUT[version-1][level]
    raw = ''.join(map(str, data_bits(grid, mask)))
    words = [int(raw[i:i+8], 2) for i in range(0, len(raw)-7, 8)]
    parity, extra = divmod(len(words)-size, count)
    check(not extra and parity > 0)
    blocks = [[] for _ in range(count)]
    for i in range(size):
        target = i % count if i < size-size%count else count-size+i
        blocks[target].append(words[i])
    for i, block in enumerate(blocks):
        check(valid_block(block + words[size+i::count], parity))
    bits = ''.join(f'{byte:08b}' for block in blocks for byte in block)

    def take(width):
        nonlocal bits
        check(len(bits) >= width)
        value = int(bits[:width], 2)
        bits = bits[width:]
        return value

    out = bytearray()
    while len(bits) >= 4:
        mode = take(4)
        if not mode:
            break
        if mode == 7:
            check(take(8) == 26)  # UTF-8
            continue
        check(mode in (1, 2, 4))
        length = take({1: 10, 2: 9, 4: 8}[mode])
        if mode == 4:
            out.extend(take(8) for _ in range(length))
        elif mode == 2:
            for _ in range(length//2):
                a, b = divmod(take(11), 45)
                check(a < 45)
                out.extend((ALPHABET[a]+ALPHABET[b]).encode())
            if length % 2:
                idx = take(6)
                check(idx < 45)
                out.extend(ALPHABET[idx].encode())
        else:
            while length:
                digits = min(3, length)
                v = take((0, 4, 7, 10)[digits])
                check(v < 10**digits)
                out.extend(str(v).zfill(digits).encode())
                length -= digits
    check(out)
    return out.decode('utf-8')


def decode(photo):
    w, h = photo.width(), photo.height()
    check(w*h <= 4000000)
    ppm = photo.tk.call(str(photo), 'data', '-format', 'ppm')
    if isinstance(ppm, str):
        ppm = ppm.encode('latin1')
    red = ppm[-3*w*h::3].translate(bytes(int(i < 128) for i in range(256)))
    check(1 in red)
    top = red.index(1)//w
    bottom = red.rindex(1)//w + 1
    rows = [red[i*w:(i+1)*w] for i in range(top, bottom)]
    left = min(row.find(1) for row in rows if 1 in row)
    right = max(row.rfind(1) for row in rows)+1
    check(abs((right-left)-(bottom-top)) <= 3)
    for version in range(1, 7):
        n = 17+4*version
        if n > min(right-left, bottom-top):
            continue
        grid = [[rows[int((y+.5)*len(rows)/n)][left+int((x+.5)*(right-left)/n)]
                 for x in range(n)] for y in range(n)]
        for _ in range(4):
            if all(grid[y+j][x+i] == int(max(abs(i-3), abs(j-3)) != 2)
                   for x, y in ((0, 0), (n-7, 0), (0, n-7)) for j in range(7) for i in range(7)):
                try:
                    return payload(grid, version)
                except ValueError:
                    pass
            grid = list(zip(*grid[::-1]))
    raise ValueError('No supported QR code')


def explain(value):
    caution = 'Nothing was opened. Use the official app or a website you already know.'
    try:
        check(value.isascii() and not any(c.isspace() or not c.isprintable() for c in value))
        check('\\' not in value)
        address = urlsplit(value)
        check(address.scheme in ('http', 'https') and address.hostname)
        check('%' not in address.hostname)
        address.port  # validates the optional port
    except ValueError:
        return 'This code has no clear web address. It may contain private information or an app command. ' + caution
    notes = inspect_message(value)
    return ('Website name: ' + address.hostname + '\n\n' +
            ('\n\n'.join(notes) if notes else 'The website has not been verified.') + '\n\n' + caution)
