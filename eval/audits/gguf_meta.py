"""Read a GGUF file's metadata over HTTP without downloading the weights.

Used by the 32 GB Mac study (eval/mac-32gb-test-plan.md) to work out each model's KV-cache bytes per token.
Prints the non-array metadata (arrays are summarised by length).

    .venv/bin/python eval/audits/gguf_meta.py <repo> <revision> <file>
"""
import struct
import sys
import urllib.request

FMT = {0: "<B", 1: "<b", 2: "<H", 3: "<h", 4: "<I", 5: "<i", 6: "<f", 7: "<?", 10: "<Q", 11: "<q", 12: "<d"}


def fetch(url: str, n: int) -> bytes:
    req = urllib.request.Request(url, headers={"Range": f"bytes=0-{n - 1}", "User-Agent": "gguf-meta"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


class Reader:
    def __init__(self, b: bytes):
        self.b, self.p = b, 0

    def take(self, fmt: str):
        v = struct.unpack_from(fmt, self.b, self.p)[0]
        self.p += struct.calcsize(fmt)
        return v

    def string(self) -> str:
        n = self.take("<Q")
        s = self.b[self.p:self.p + n].decode("utf-8", "replace")
        self.p += n
        return s

    def value(self, t: int):
        if t in FMT:
            return self.take(FMT[t])
        if t == 8:
            return self.string()
        if t == 9:
            et, n = self.take("<I"), self.take("<Q")
            items = [self.value(et) for _ in range(n)]
            return items if n <= 64 else f"<array of {n}>"
        raise ValueError(f"unknown GGUF type {t}")


def main() -> None:
    repo, rev, name = sys.argv[1:4]
    url = f"https://huggingface.co/{repo}/resolve/{rev}/{name}"
    size = 16 << 20
    while True:
        try:
            r = Reader(fetch(url, size))
            assert r.b[:4] == b"GGUF", "not a GGUF file"
            r.p = 4
            version, _tensors, kvs = r.take("<I"), r.take("<Q"), r.take("<Q")
            out = {}
            for _ in range(kvs):
                k = r.string()
                out[k] = r.value(r.take("<I"))
            break
        except struct.error:
            size *= 2
            if size > 256 << 20:
                raise
    print(f"gguf v{version}")
    for k, v in out.items():
        if not k.startswith("tokenizer."):
            print(f"{k} = {v}")


if __name__ == "__main__":
    main()
