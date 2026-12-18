"""CP8 canonical tokenizer (v2.0-bpe) — standalone encoder/decoder.
Loads cp8_tokenizer.json (same directory). Byte-level BPE, vocab 1024.
Specials: 0 BOS, 1 EOS, 2 PAD, 3 UNK (UNK reserved; encoder never emits it).
"""
import json, re, unicodedata, pathlib

_CHUNK = re.compile(r'[A-Za-z0-9]+|[^\sA-Za-z0-9]|\s+')
_BASE = 4

class CP8Tokenizer:
    def __init__(self, path=None):
        p = pathlib.Path(path) if path else pathlib.Path(__file__).with_name('cp8_tokenizer.json')
        d = json.loads(p.read_text(encoding='utf-8'))
        self.vocab_size = d['vocab_size']
        self.vocab_sha256 = d['vocab_sha256']
        self.token_bytes = {int(k): bytes.fromhex(v) for k, v in d['token_bytes_hex'].items()}
        self.merge_rank = {}
        self.merge_new = {}
        for rank, (a, b, nid) in enumerate(d['merges']):
            self.merge_rank[(a, b)] = rank
            self.merge_new[(a, b)] = nid
        self.bos_id, self.eos_id, self.pad_id, self.unk_id = 0, 1, 2, 3

    def encode(self, text, add_bos=False, add_eos=False):
        text = unicodedata.normalize('NFC', text)
        ids = []
        for chunk in _CHUNK.findall(text):
            toks = [_BASE + b for b in chunk.encode('utf-8')]
            while len(toks) > 1:
                best_i, best_rank = -1, None
                for i in range(len(toks) - 1):
                    r = self.merge_rank.get((toks[i], toks[i + 1]))
                    if r is not None and (best_rank is None or r < best_rank):
                        best_rank, best_i = r, i
                if best_i < 0:
                    break
                toks = toks[:best_i] + [self.merge_new[(toks[best_i], toks[best_i + 1])]] + toks[best_i + 2:]
            ids.extend(toks)
        if add_bos:
            ids = [self.bos_id] + ids
        if add_eos:
            ids = ids + [self.eos_id]
        return ids

    def decode(self, ids, skip_specials=True):
        out = bytearray()
        for i in ids:
            if i < _BASE:
                if not skip_specials:
                    out.extend({0: b'<|bos|>', 1: b'<|eos|>', 2: b'<|pad|>', 3: b'<|unk|>'}[i])
                continue
            out.extend(self.token_bytes[i])
        return out.decode('utf-8', errors='replace')
