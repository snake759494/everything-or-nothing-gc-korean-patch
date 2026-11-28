"""VID1 무비(movies/jap/*.vid)에 한국어 자막을 입힌다.

python movie_sub.py [이름 ...]      -> work/out/movies/jap/<이름>_ntscw.vid

원본: Factor 5 VID1, 512x448 29.97fps, MPEG-4 Part 2 계열(I/P/S, B 없음), 오디오 Vorbis(AUDD).
방법: vid1_decode.py(VID1-Preservation, ffmpeg mpeg4 디코더 사용)로 디코드 -> 자막이 걸린 GOP 구간만
      자막 합성 후 ffmpeg mpeg4(I/P, H.263 양자화)로 재인코딩 -> VOP 헤더를 VID1 픽처 헤더로 바꾸고
      매크로블록 비트는 그대로 옮겨 원래 FRAM 자리에 넣는다. 자막 없는 GOP와 오디오(AUDD)는 원본 그대로.
      구간마다 q를 낮은 값부터 시도해 원본 구간 크기 이하인 가장 고운 q를 쓴다.
자막: 이전 작업(라쳇앤클랭크/간츠)과 같은 NanumSquare Neo Bold 19px, 흰 글자 + 검은 외곽선 2px,
      640x480 기준 화면 아래 가운데에 그린 뒤 512x448로 축소. 타이밍은 게임의 SUBTITLE_* 문자열
      (\\sNN 공백, \\tNN 표시, 단위 0.1초)을 그대로 따른다.
"""
import os, sys, re, struct, subprocess, json, tempfile, shutil
import numpy as np
import av
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vid1, build, loc

ROOT = 'D:/gc/007_에브리띵오어낫띵/'
VD = build.EXT + 'movies/jap/'
OUTD = build.OUT + 'movies/jap/'
DEC = ROOT + 'tools/ext_src/VID1-Preservation/vid1_decode.py'
import imageio_ffmpeg
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
FONT = ImageFont.truetype(ROOT + 'NanumSquareNeo-cBd.ttf', 19)
W, H = 512, 448
FPS = 30000 / 1001
B = chr(92)
Q_STEPS = [3, 4, 5, 6, 7, 8, 9, 10, 12, 14, 17, 20, 24, 31]

# ---------------- subtitles
def subtitles():
    d = open(build.EXT + 'driving/misc.viv', 'rb').read()
    L = [x[1] for x in build.bigf_parse(d)[0] if x[0].endswith('locale_Japanese.locale')][0]
    tr = build.load_tr()
    S = {}
    for k, h, v in loc.parse(L)[1]:
        k = k.decode()
        if k.startswith('SUBTITLE_') and v:
            S[k[9:].lower()] = tr.get(v, v)
    return S

def timeline(s):
    t = 0.0; out = []
    for ln in s.split('\n'):
        m = re.match('^[' + B + B + '/]([st])(\\d\\d)(.*)$', ln.strip())
        if not m: continue
        dur = int(m.group(2)) / 10.0
        if m.group(1) == 't' and m.group(3).strip():
            out.append((t, t + dur, m.group(3).strip().replace(B + 'n', ' ')))
        t += dur
    return out

def wrap(text, maxw=600):
    out = [];cur = ''
    for w in text.split(' '):
        t = (cur + ' ' + w).strip()
        if FONT.getlength(t) > maxw and cur: out.append(cur); cur = w
        else: cur = t
    out.append(cur)
    return out

# 영상에 박힌 지명 자막(좌하단)과 겹치는 프레임 구간: 이 구간에서는 한국어 자막을 위로 올린다
RAISE = {'ep1': [(1225, 1450)]}
_cache = {}
def overlay(text, up=0):
    if (text, up) in _cache: return _cache[(text, up)]
    im = Image.new('RGBA', (640, 480), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    lines = wrap(text); lh = 24; y = 480 - 30 - lh * len(lines) - up
    for ln in lines:
        d.text((320, y + lh / 2), ln, font=FONT, anchor='mm', fill=(255, 255, 255, 255),
               stroke_width=2, stroke_fill=(0, 0, 0, 255))
        y += lh
    a = np.asarray(im.resize((W, H), Image.LANCZOS)).astype(np.float32) / 255.0
    _cache[(text, up)] = a
    return a

# ---------------- MPEG-4 (ffmpeg output) parsing
class BR:
    def __init__(s, b, p=0): s.b = b; s.p = p
    def r(s, n):
        v = 0
        for _ in range(n): v = (v << 1) | ((s.b[s.p >> 3] >> (7 - (s.p & 7))) & 1); s.p += 1
        return v

def m4v_vops(es):
    """-> list of (type, rounding, dc, q, fcode, mb_bytes, mb_bitlen)"""
    sc = [m.start() for m in re.finditer(b'\x00\x00\x01', es)]
    tib = None; vops = []
    for i, s in enumerate(sc):
        code = es[s + 3]; e = sc[i + 1] if i + 1 < len(sc) else len(es)
        if 0x20 <= code <= 0x2f:  # VOL
            b = BR(es, (s + 4) * 8)
            b.r(1); b.r(8); ver = 1
            if b.r(1): ver = b.r(4); b.r(3)
            ar = b.r(4)
            if ar == 15: b.r(16)
            if b.r(1):
                b.r(2); b.r(1)
                if b.r(1): b.r(79)
            shape = b.r(2); assert shape == 0
            b.r(1); res = b.r(16); b.r(1)
            tib = max(1, (res - 1).bit_length())
            if b.r(1): b.r(tib)
            b.r(1); w = b.r(13); b.r(1); h = b.r(13); b.r(1)
            inter = b.r(1); obmc = b.r(1)
            spr = b.r(1 if ver == 1 else 2)
            n8 = b.r(1); assert not n8
            qt = b.r(1); assert qt == 0, 'mpeg quant'
            qpel = b.r(1) if ver != 1 else 0
            cplx = b.r(1); resync = b.r(1); dp = b.r(1)
            assert (w, h, inter, obmc, spr, qpel, dp) == (W, H, 0, 1, 0, 0, 0), (w, h, inter, obmc, spr, qpel, cplx, resync, dp)
        elif code == 0xb6:
            b = BR(es, (s + 4) * 8)
            t = b.r(2)
            while b.r(1): pass
            b.r(1); b.r(tib); b.r(1)
            coded = b.r(1); assert coded
            rnd = b.r(1) if t == 1 else 0
            dc = b.r(3); q = b.r(5); fc = b.r(3) if t == 1 else 1
            assert t in (0, 1)
            # MB data: bits from b.p to end minus stuffing (0 then 1s to byte boundary)
            endbits = e * 8
            last = es[e - 1]; k = 0
            while k < 8 and (last >> k) & 1: k += 1
            endbits -= k + 1
            vops.append((t, rnd, dc, q, fc, b.p, endbits))
    return vops

def bitcopy(src, a, b):
    """bits [a,b) of src -> bytes (MSB first), zero padded"""
    n = b - a; out = bytearray((n + 7) // 8)
    for i in range(n):
        p = a + i
        if (src[p >> 3] >> (7 - (p & 7))) & 1: out[i >> 3] |= 0x80 >> (i & 7)
    return bytes(out)

def bitcopy_fast(src, a, b):
    n = b - a
    sb = a >> 3; sh = a & 7
    chunk = int.from_bytes(src[sb:(b + 7) // 8 + 1], 'big')
    total = (len(src[sb:(b + 7) // 8 + 1])) * 8
    v = (chunk >> (total - sh - n)) & ((1 << n) - 1)
    pad = (-n) % 8
    return (v << pad).to_bytes((n + pad) // 8, 'big')

class BW:
    def __init__(s): s.v = 0; s.n = 0
    def w(s, n, x): s.v = (s.v << n) | (x & ((1 << n) - 1)); s.n += n
    def bytes(s):
        pad = (-s.n) % 8
        return ((s.v << pad).to_bytes((s.n + pad) // 8, 'big'))

def vid1_packet(vop, es, tc, ihdr):
    t, rnd, dc, q, fc, a, b = vop
    bw = BW(); bw.w(16, 1); bw.w(2, t)
    if t == 0:
        bw.w(1, 1)
        for n, v in ihdr: bw.w(n, v)
    else:
        bw.w(1, 0)
    bw.w(1, rnd); bw.w(3, dc); bw.w(5, q)
    if t == 1: bw.w(3, fc)
    bw.w(32, tc)
    return b'\0\0\0\0' + bw.bytes() + bitcopy_fast(es, a, b)

# ---------------- container
def frames(d):
    hoff, hsz, ch = vid1.chunks(d)
    F = []
    for tag, p, sz in ch:
        assert tag == b'FRAM'
        kids = vid1.fram_children(d, p, sz)
        v = [k for k in kids if k[0] == b'VIDD'][0]
        h = vid1.parse_hdr(d[v[1] + 12:v[1] + v[2]])
        F.append(dict(off=p, size=sz, kids=kids, vidd=v, type=h['type'], tc=h['tc'], ext=h['extbits']))
    return hoff + hsz, F

def fram_bytes(d, f, newvidd):
    out = bytearray()
    for tag, q, s in f['kids']:
        if tag == b'VIDD':
            body = newvidd + bytes((-(len(newvidd) + 8)) % 0x20)
            out += b'VIDD' + struct.pack('>I', len(body) + 8) + body
        else: out += d[q:q + s]
    # FRAM: keep 32-byte alignment like original chunks
    while (len(out) + 0x20) % 0x20: out += b'\0'
    hdr = bytearray(d[f['off']:f['off'] + 0x20]); struct.pack_into('>I', hdr, 4, len(out) + 0x20)
    return bytes(hdr) + bytes(out)

def decode(path, tmp):
    mkv = os.path.join(tmp, 'dec.mkv')
    subprocess.run([sys.executable, '-I', DEC, path, mkv, '--ffmpeg', FFMPEG, '--overwrite', '-q', '--progress', 'never'], check=True)
    return mkv

def encode(frames_rgb, q, keys):
    cmd = [FFMPEG, '-hide_banner', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H),
           '-r', '30000/1001', '-i', '-', '-threads', '1', '-c:v', 'mpeg4', '-slices', '1', '-bf', '0', '-g', '600', '-sc_threshold', '1000000000',
           '-qscale:v', str(q), '-qmin', str(q), '-qmax', str(q), '-flags', '+bitexact', '-pix_fmt', 'yuv420p',
           '-force_key_frames', 'expr:' + '+'.join('eq(n,%d)' % k for k in keys) if keys else 'expr:eq(n,0)', '-f', 'm4v', '-']
    r = subprocess.run(cmd, input=b''.join(f.tobytes() for f in frames_rgb), capture_output=True, check=True)
    return r.stdout

def process(name):
    S = subtitles(); subs = timeline(S[name])
    src = VD + name + '_ntscw.vid'; d = open(src, 'rb').read()
    start, F = frames(d)
    n = len(F)
    ihdr = [x for f in F if f['type'] == 0 for x in [f['ext']]][0]
    vh = d.find(b'VIDH'); maxf = struct.unpack('>I', d[vh + 0x14:vh + 0x18])[0]
    omax = max(f['vidd'][2] for f in F)
    # frame -> text
    txt = [None] * n
    up = [0] * n
    for s, e, t in subs:
        a, b = int(s * FPS), min(n, int(e * FPS) + 1)
        u = 64 if any(a < b0 and a0 < b for a0, b0 in RAISE.get(name, [])) else 0
        for i in range(a, b): txt[i] = t; up[i] = u
    istarts = [i for i, f in enumerate(F) if f['type'] == 0] + [n]
    gops = [(istarts[k], istarts[k + 1]) for k in range(len(istarts) - 1)]
    need = [g for g in gops if any(txt[i] for i in range(*g))]
    # merge consecutive gops into ranges
    rng = []
    for g in need:
        if rng and rng[-1][1] == g[0]: rng[-1] = (rng[-1][0], g[1])
        else: rng.append(g)
    tmp = tempfile.mkdtemp(dir=ROOT + 'work')
    try:
        mkv = decode(src, tmp)
        repl = {}
        c = av.open(mkv); it = c.decode(video=0)
        fi = 0; ri = 0; buf = []
        for fr in it:
            if ri < len(rng) and rng[ri][0] <= fi < rng[ri][1]:
                a = fr.to_ndarray(format='rgb24').astype(np.float32)
                if txt[fi]:
                    o = overlay(txt[fi], up[fi]); al = o[..., 3:4]
                    a = a * (1 - al) + o[..., :3] * 255 * al
                buf.append(np.clip(a + 0.5, 0, 255).astype(np.uint8))
                if fi == rng[ri][1] - 1:
                    r0, r1 = rng[ri]
                    keys = [i - r0 for i in istarts if r0 <= i < r1]
                    old = sum(F[i]['size'] for i in range(r0, r1))
                    for q in Q_STEPS:
                        es = encode(buf, q, keys); vops = m4v_vops(es)
                        assert len(vops) == r1 - r0, (len(vops), r1 - r0)
                        pk = [fram_bytes(d, F[r0 + j], vid1_packet(v, es, F[r0 + j]['tc'], ihdr)) for j, v in enumerate(vops)]
                        new = sum(len(p) for p in pk)
                        big = max(len(p) for p in pk)
                        if new <= old and big <= max(maxf, omax): break
                    print('  range %d-%d q=%d %d -> %d' % (r0, r1, q, old, new))
                    for j, p in enumerate(pk): repl[r0 + j] = p
                    buf = []; ri += 1
            fi += 1
        c.close()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    out = bytearray(d[:start])
    for i, f in enumerate(F):
        out += repl.get(i, d[f['off']:f['off'] + f['size']])
    out += d[F[-1]['off'] + F[-1]['size']:]
    os.makedirs(OUTD, exist_ok=True)
    open(OUTD + name + '_ntscw.vid', 'wb').write(out)
    print(name, 'maxframe', hex(maxf), hex(omax), len(d), '->', len(out), 'subs', len(subs), 'ranges', len(rng))

if __name__ == '__main__':
    names = sys.argv[1:] or sorted(k for k, v in subtitles().items() if os.path.exists(VD + k + '_ntscw.vid') and timeline(v))
    for nm in names: process(nm)
