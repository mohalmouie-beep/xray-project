"""Finer hand meshes (5x the triangles) from BodyParts3D_3.0_obj_95.zip, read by HTTP range so only the needed
members are downloaded. -> raw/bp3d_fine/*.obj"""
import io, json, pathlib, urllib.request, zipfile, collections
from concurrent.futures import ThreadPoolExecutor
R = pathlib.Path(__file__).resolve().parent.parent; O = R / "raw/bp3d_fine"; O.mkdir(parents=True, exist_ok=True)
U = "https://dbarchive.biosciencedbc.jp/data/bodyparts3d/20110915/BodyParts3D_3.0_obj_95.zip"
def rng(a, b):
    for t in range(4):
        try: return urllib.request.urlopen(urllib.request.Request(U, headers={"Range": f"bytes={a}-{b}"}), timeout=60).read()
        except Exception as e: err = e
    raise err
class H(io.RawIOBase):
    def __init__(s): s.n = int(urllib.request.urlopen(urllib.request.Request(U, method="HEAD"), timeout=60).headers["Content-Length"]); s.p = 0; s.c = (0, b"")
    def seekable(s): return True
    def readable(s): return True
    def tell(s): return s.p
    def seek(s, o, w=0): s.p = o if w == 0 else (s.p + o if w == 1 else s.n + o); return s.p
    def read(s, k=-1):
        k = s.n - s.p if k < 0 else min(k, s.n - s.p)
        a, b = s.c
        if not (a <= s.p and s.p + k <= a + len(b)): a = s.p; b = rng(a, min(s.n, a + max(k, 300000)) - 1); s.c = (a, b)
        r = b[s.p - a: s.p - a + k]; s.p += len(r); return r
if __name__ == "__main__":
    I = json.load(open(R / "work/inventory.json"))
    want = {v["fma"] for v in I.values() if v["rel"] == "3.0" and len(v["bounds"]) == 6 and v["bounds"][5] < 850 and v["bounds"][2] > 600 and (v["bounds"][0] > 190 or v["bounds"][3] < -190)}
    z = zipfile.ZipFile(H()); N = {pathlib.Path(i.filename).stem: i for i in z.infolist()}
    todo = [N[f] for f in want if f in N and not (O / f"{f}.obj").exists()]
    print(len(want), "wanted,", len(todo), "to fetch,", round(sum(i.compress_size for i in todo) / 1e6, 1), "MB")
    import zlib, struct
    def one(i):
        h = rng(i.header_offset, i.header_offset + i.compress_size + 400); a, b = struct.unpack("<HH", h[26:30])
        d = zlib.decompress(h[30 + a + b: 30 + a + b + i.compress_size], -15) if i.compress_type == 8 else h[30 + a + b: 30 + a + b + i.compress_size]
        assert zlib.crc32(d) == i.CRC; (O / (pathlib.Path(i.filename).name)).write_bytes(d)
    with ThreadPoolExecutor(6) as ex: list(ex.map(one, todo))
    print("have", len(list(O.glob("*.obj"))))
