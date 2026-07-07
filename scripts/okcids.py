#!/usr/bin/env python3
import argparse
import hashlib
import os
import struct
from pathlib import Path

CHUNK = 1 << 20

def iter_ascii_ints(path):
    with open(path, "rb") as f:
        n = 0
        in_num = False
        while True:
            chunk = f.read(CHUNK)
            if not chunk:
                break
            for b in chunk:
                if 48 <= b <= 57:
                    n = n * 10 + (b - 48)
                    in_num = True
                else:
                    if in_num:
                        yield n
                        n = 0
                        in_num = False
        if in_num:
            yield n

def write_ascii(ids, out_path, per_line=20000):
    with open(out_path, "w", encoding="ascii") as f:
        buf = []
        started = False
        for x in ids:
            buf.append(str(int(x)))
            if len(buf) >= per_line:
                s = " ".join(buf)
                if started:
                    f.write(" " + s)
                else:
                    f.write(s)
                    started = True
                buf.clear()
        if buf:
            s = " ".join(buf)
            if started:
                f.write(" " + s)
            else:
                f.write(s)
        f.write("\n")

def seq_hash_ascii(path):
    h = hashlib.sha256()
    first = True
    count = 0
    max_id = -1
    for x in iter_ascii_ints(path):
        if not first:
            h.update(b" ")
        first = False
        h.update(str(int(x)).encode("ascii"))
        count += 1
        if x > max_id:
            max_id = x
    h.update(b"\n")
    return h.hexdigest(), count, max_id

def canonicalize(args):
    write_ascii(iter_ascii_ints(args.input), args.output)
    h, n, m = seq_hash_ascii(args.output)
    print(f"OK canonicalize tokens={n} max_id={m} seq_sha256={h}")

def verify(args):
    ha, na, ma = seq_hash_ascii(args.a)
    hb, nb, mb = seq_hash_ascii(args.b)
    print(f"a_tokens={na} a_max_id={ma} a_seq_sha256={ha}")
    print(f"b_tokens={nb} b_max_id={mb} b_seq_sha256={hb}")
    if ha != hb or na != nb:
        raise SystemExit("VERIFY_FAIL")
    print("VERIFY_OK")

def ascii_to_u32le(args):
    count = 0
    max_id = -1
    with open(args.output, "wb") as f:
        for x in iter_ascii_ints(args.input):
            if x < 0 or x > 0xFFFFFFFF:
                raise SystemExit(f"u32 out of range: {x}")
            f.write(struct.pack("<I", x))
            count += 1
            if x > max_id:
                max_id = x
    print(f"OK ascii_to_u32le tokens={count} max_id={max_id} bytes={os.path.getsize(args.output)}")

def u32le_to_ascii(args):
    size = os.path.getsize(args.input)
    if size % 4:
        raise SystemExit(f"bad u32le byte size: {size}")
    def ids():
        with open(args.input, "rb") as f:
            while True:
                b = f.read(4 * 65536)
                if not b:
                    break
                for i in range(0, len(b), 4):
                    yield struct.unpack_from("<I", b, i)[0]
    write_ascii(ids(), args.output)
    h, n, m = seq_hash_ascii(args.output)
    print(f"OK u32le_to_ascii tokens={n} max_id={m} seq_sha256={h}")

def ascii_to_u16le(args):
    count = 0
    max_id = -1
    with open(args.output, "wb") as f:
        for x in iter_ascii_ints(args.input):
            if x < 0 or x > 0xFFFF:
                raise SystemExit(f"u16 out of range: {x}")
            f.write(struct.pack("<H", x))
            count += 1
            if x > max_id:
                max_id = x
    print(f"OK ascii_to_u16le tokens={count} max_id={max_id} bytes={os.path.getsize(args.output)}")

def u16le_to_ascii(args):
    size = os.path.getsize(args.input)
    if size % 2:
        raise SystemExit(f"bad u16le byte size: {size}")
    def ids():
        with open(args.input, "rb") as f:
            while True:
                b = f.read(2 * 65536)
                if not b:
                    break
                for i in range(0, len(b), 2):
                    yield struct.unpack_from("<H", b, i)[0]
    write_ascii(ids(), args.output)
    h, n, m = seq_hash_ascii(args.output)
    print(f"OK u16le_to_ascii tokens={n} max_id={m} seq_sha256={h}")

def ascii_to_npy(args):
    import numpy as np
    dtype = args.dtype
    arr = np.fromiter(iter_ascii_ints(args.input), dtype=np.dtype(dtype))
    np.save(args.output, arr)
    print(f"OK ascii_to_npy tokens={arr.size} max_id={int(arr.max()) if arr.size else -1} dtype={arr.dtype}")

def npy_to_ascii(args):
    import numpy as np
    arr = np.load(args.input, mmap_mode="r")
    write_ascii((int(x) for x in arr), args.output)
    h, n, m = seq_hash_ascii(args.output)
    print(f"OK npy_to_ascii tokens={n} max_id={m} seq_sha256={h}")

def main():
    ap = argparse.ArgumentParser(description="OKC ID stream converter and verifier")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("canonicalize")
    p.add_argument("input")
    p.add_argument("output")
    p.set_defaults(fn=canonicalize)

    p = sub.add_parser("verify")
    p.add_argument("a")
    p.add_argument("b")
    p.set_defaults(fn=verify)

    p = sub.add_parser("ascii-to-u32le")
    p.add_argument("input")
    p.add_argument("output")
    p.set_defaults(fn=ascii_to_u32le)

    p = sub.add_parser("u32le-to-ascii")
    p.add_argument("input")
    p.add_argument("output")
    p.set_defaults(fn=u32le_to_ascii)

    p = sub.add_parser("ascii-to-u16le")
    p.add_argument("input")
    p.add_argument("output")
    p.set_defaults(fn=ascii_to_u16le)

    p = sub.add_parser("u16le-to-ascii")
    p.add_argument("input")
    p.add_argument("output")
    p.set_defaults(fn=u16le_to_ascii)

    p = sub.add_parser("ascii-to-npy")
    p.add_argument("input")
    p.add_argument("output")
    p.add_argument("--dtype", default="uint32")
    p.set_defaults(fn=ascii_to_npy)

    p = sub.add_parser("npy-to-ascii")
    p.add_argument("input")
    p.add_argument("output")
    p.set_defaults(fn=npy_to_ascii)

    args = ap.parse_args()
    args.fn(args)

if __name__ == "__main__":
    main()
