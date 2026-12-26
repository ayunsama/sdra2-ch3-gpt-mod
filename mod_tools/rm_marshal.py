# -*- coding: utf-8 -*-
"""
RGSS3 (Ruby 1.9.2 Marshal 4.8) 无损双向解析与序列化器
专门用于实机魔改 RPG Maker VX Ace (*.rvdata2) 地图、事件与存档文件。
完整保留：
- UTF-8 字符串编码 ivar (E: true) 与原始字节
- UserDef (Table / Color / Tone) 原始二进制块
- UserMarshal / Object / Subclass / Symbol Table / 对象引用图
"""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any


@dataclass
class RubySym:
    name: str
    def __hash__(self): return hash(("RubySym", self.name))
    def __eq__(self, o): return isinstance(o, RubySym) and self.name == o.name


@dataclass
class RubyBytes:
    raw: bytes
    ivars: list[tuple[str, Any]] = field(default_factory=list)
    def text(self) -> str:
        return self.raw.decode("utf-8", errors="replace")


def make_utf8_str(s: str) -> RubyBytes:
    """构造带 RGSS3 标准 UTF-8 标志 (E: true) 的 Ruby 字符串。"""
    return RubyBytes(s.encode("utf-8"), [("E", True)])


@dataclass
class RubyFloat:
    raw: bytes  # 保留原始 ASCII 浮点表示避免精度漂移


@dataclass
class RubyObj:
    cls: str
    attrs: list[tuple[str, Any]] = field(default_factory=list)

    def get(self, key: str, default: Any = None) -> Any:
        for k, v in self.attrs:
            if k == key:
                return v
        return default

    def set(self, key: str, val: Any) -> None:
        for i, (k, _) in enumerate(self.attrs):
            if k == key:
                self.attrs[i] = (key, val)
                return
        self.attrs.append((key, val))


@dataclass
class RubyUserDef:
    cls: str
    raw: bytes
    ivars: list[tuple[str, Any]] = field(default_factory=list)


@dataclass
class RubyUserMarshal:
    cls: str
    val: Any


@dataclass
class RubySubClass:
    cls: str
    val: Any
    ivars: list[tuple[str, Any]] = field(default_factory=list)


@dataclass
class RubyClassRef:
    tag: str  # 'c' or 'm'
    name: bytes


@dataclass
class RubyRegexp:
    raw: bytes
    opts: int
    ivars: list[tuple[str, Any]] = field(default_factory=list)


@dataclass
class RubyHash:
    items: list[tuple[Any, Any]]
    default: Any = None
    has_default: bool = False
    ivars: list[tuple[str, Any]] = field(default_factory=list)


@dataclass
class RubyBignum:
    value: int


@dataclass
class RubyIvarWrap:
    val: Any
    ivars: list[tuple[str, Any]]


class MarshalReader:
    def __init__(self, data: bytes, pos: int = 0):
        self.data = data
        self.pos = pos
        self.syms: list[str] = []
        self.objs: list[Any] = []

    def rb(self) -> int:
        b = self.data[self.pos]
        self.pos += 1
        return b

    def rbs(self, n: int) -> bytes:
        b = self.data[self.pos : self.pos + n]
        self.pos += n
        return b

    def ri(self) -> int:
        c = self.rb()
        if c == 0:
            return 0
        if 5 <= c <= 127:
            return c - 5
        if 128 <= c <= 251:
            return (c - 256) + 5
        if c in (1, 2, 3, 4):
            v = 0
            for i in range(c):
                v |= self.rb() << (8 * i)
            return v
        n = 256 - c
        v = -1
        for i in range(n):
            v &= ~(0xFF << (8 * i))
            v |= self.rb() << (8 * i)
        return v

    def rsym(self) -> str:
        t = self.rb()
        if t == ord(":"):
            s = self.rbs(self.ri()).decode("utf-8", errors="replace")
            self.syms.append(s)
            return s
        elif t == ord(";"):
            return self.syms[self.ri()]
        raise ValueError(f"Expected symbol at {self.pos - 1}, got {t}")

    def load(self) -> Any:
        maj, minv = self.rb(), self.rb()
        if (maj, minv) != (4, 8):
            raise ValueError(f"Unsupported Marshal version {maj}.{minv}")
        self.syms = []
        self.objs = []
        return self.rv()

    def rv(self) -> Any:
        t = self.rb()
        if t == ord("0"):
            return None
        if t == ord("T"):
            return True
        if t == ord("F"):
            return False
        if t == ord("i"):
            return self.ri()
        if t == ord(":"):
            s = self.rbs(self.ri()).decode("utf-8", errors="replace")
            self.syms.append(s)
            return RubySym(s)
        if t == ord(";"):
            return RubySym(self.syms[self.ri()])
        if t == ord("@"):
            return self.objs[self.ri()]
        if t == ord('"'):
            rb = RubyBytes(self.rbs(self.ri()))
            self.objs.append(rb)
            return rb
        if t == ord("I"):
            val = self.rv()
            n_iv = self.ri()
            ivars = [(self.rsym(), self.rv()) for _ in range(n_iv)]
            if isinstance(val, (RubyBytes, RubyUserDef, RubySubClass, RubyRegexp, RubyHash)):
                val.ivars = ivars
                return val
            return RubyIvarWrap(val, ivars)
        if t == ord("["):
            arr: list[Any] = []
            self.objs.append(arr)
            n = self.ri()
            for _ in range(n):
                arr.append(self.rv())
            return arr
        if t in (ord("{"), ord("}")):
            rh = RubyHash([], has_default=(t == ord("}")))
            self.objs.append(rh)
            n = self.ri()
            for _ in range(n):
                k = self.rv()
                v = self.rv()
                rh.items.append((k, v))
            if t == ord("}"):
                rh.default = self.rv()
            return rh
        if t == ord("f"):
            rf = RubyFloat(self.rbs(self.ri()))
            self.objs.append(rf)
            return rf
        if t == ord("o"):
            cls = self.rsym()
            obj = RubyObj(cls)
            self.objs.append(obj)
            n = self.ri()
            for _ in range(n):
                k = self.rsym()
                v = self.rv()
                obj.attrs.append((k, v))
            return obj
        if t == ord("u"):
            cls = self.rsym()
            raw = self.rbs(self.ri())
            ud = RubyUserDef(cls, raw)
            self.objs.append(ud)
            return ud
        if t == ord("U"):
            cls = self.rsym()
            um = RubyUserMarshal(cls, None)
            self.objs.append(um)
            um.val = self.rv()
            return um
        if t == ord("C"):
            cls = self.rsym()
            # In Ruby Marshal 4.8, C wraps the inner object (which registers in self.objs)
            idx_before = len(self.objs)
            val = self.rv()
            sc = RubySubClass(cls, val)
            if len(self.objs) > idx_before:
                self.objs[idx_before] = sc
            else:
                self.objs.append(sc)
            return sc
        if t in (ord("c"), ord("m")):
            cr = RubyClassRef(chr(t), self.rbs(self.ri()))
            self.objs.append(cr)
            return cr
        if t == ord("l"):
            sign = self.rb()
            n = self.ri()
            raw = self.rbs(n * 2)
            v = int.from_bytes(raw, "little") * (1 if sign == ord("+") else -1)
            bn = RubyBignum(v)
            self.objs.append(bn)
            return bn
        if t == ord("/"):
            raw = self.rbs(self.ri())
            opts = self.rb()
            rr = RubyRegexp(raw, opts)
            self.objs.append(rr)
            return rr
        raise ValueError(f"Unknown Marshal tag {t} ({chr(t)}) at pos {self.pos - 1}")


class MarshalWriter:
    def __init__(self):
        self.buf = bytearray()
        self.sym_map: dict[str, int] = {}
        self.obj_map: dict[int, int] = {}
        self.obj_count = 0

    def dump(self, val: Any) -> bytes:
        self.buf = bytearray(b"\x04\x08")
        self.sym_map = {}
        self.obj_map = {}
        self.obj_count = 0
        self.wv(val)
        return bytes(self.buf)

    def wi(self, n: int) -> None:
        if n == 0:
            self.buf.append(0)
        elif 0 < n < 123:
            self.buf.append(n + 5)
        elif -124 < n < 0:
            self.buf.append((n - 5) & 0xFF)
        elif n > 0:
            b = []
            x = n
            while x > 0:
                b.append(x & 0xFF)
                x >>= 8
            self.buf.append(len(b))
            self.buf.extend(b)
        else:
            # negative multi-byte
            b = []
            x = n
            while x < -1 or (len(b) == 0):
                b.append(x & 0xFF)
                x >>= 8
                if x == -1 and (b[-1] & 0x80):
                    break
            self.buf.append((256 - len(b)) & 0xFF)
            self.buf.extend(b)

    def wsym(self, name: str) -> None:
        if name in self.sym_map:
            self.buf.append(ord(";"))
            self.wi(self.sym_map[name])
        else:
            idx = len(self.sym_map)
            self.sym_map[name] = idx
            raw = name.encode("utf-8")
            self.buf.append(ord(":"))
            self.wi(len(raw))
            self.buf.extend(raw)

    def _reg_obj(self, obj: Any) -> bool:
        oid = id(obj)
        if oid in self.obj_map:
            self.buf.append(ord("@"))
            self.wi(self.obj_map[oid])
            return True
        self.obj_map[oid] = self.obj_count
        self.obj_count += 1
        return False

    def _w_ivars(self, ivars: list[tuple[str, Any]]) -> None:
        self.wi(len(ivars))
        for k, v in ivars:
            self.wsym(k)
            self.wv(v)

    def wv(self, v: Any) -> None:
        if v is None:
            self.buf.append(ord("0"))
            return
        if v is True:
            self.buf.append(ord("T"))
            return
        if v is False:
            self.buf.append(ord("F"))
            return
        if isinstance(v, int):
            self.buf.append(ord("i"))
            self.wi(v)
            return
        if isinstance(v, RubySym):
            self.wsym(v.name)
            return
        if isinstance(v, str):
            v = make_utf8_str(v)
        if isinstance(v, RubyIvarWrap):
            self.buf.append(ord("I"))
            self.wv(v.val)
            self._w_ivars(v.ivars)
            return
        if isinstance(v, RubyBytes):
            if id(v) in self.obj_map:
                self.buf.append(ord("@"))
                self.wi(self.obj_map[id(v)])
                return
            if v.ivars:
                self.buf.append(ord("I"))
            self._reg_obj(v)
            self.buf.append(ord('"'))
            self.wi(len(v.raw))
            self.buf.extend(v.raw)
            if v.ivars:
                self._w_ivars(v.ivars)
            return
        if isinstance(v, list):
            if self._reg_obj(v):
                return
            self.buf.append(ord("["))
            self.wi(len(v))
            for item in v:
                self.wv(item)
            return
        if isinstance(v, RubyHash):
            if id(v) in self.obj_map:
                self.buf.append(ord("@"))
                self.wi(self.obj_map[id(v)])
                return
            if v.ivars:
                self.buf.append(ord("I"))
            self._reg_obj(v)
            self.buf.append(ord("}") if v.has_default else ord("{"))
            self.wi(len(v.items))
            for k, val in v.items:
                self.wv(k)
                self.wv(val)
            if v.has_default:
                self.wv(v.default)
            if v.ivars:
                self._w_ivars(v.ivars)
            return
        if isinstance(v, RubyFloat):
            if self._reg_obj(v):
                return
            self.buf.append(ord("f"))
            self.wi(len(v.raw))
            self.buf.extend(v.raw)
            return
        if isinstance(v, RubyObj):
            if self._reg_obj(v):
                return
            self.buf.append(ord("o"))
            self.wsym(v.cls)
            self.wi(len(v.attrs))
            for k, val in v.attrs:
                self.wsym(k)
                self.wv(val)
            return
        if isinstance(v, RubyUserDef):
            if id(v) in self.obj_map:
                self.buf.append(ord("@"))
                self.wi(self.obj_map[id(v)])
                return
            if v.ivars:
                self.buf.append(ord("I"))
            self._reg_obj(v)
            self.buf.append(ord("u"))
            self.wsym(v.cls)
            self.wi(len(v.raw))
            self.buf.extend(v.raw)
            if v.ivars:
                self._w_ivars(v.ivars)
            return
        if isinstance(v, RubyUserMarshal):
            if self._reg_obj(v):
                return
            self.buf.append(ord("U"))
            self.wsym(v.cls)
            self.wv(v.val)
            return
        if isinstance(v, RubySubClass):
            if id(v) in self.obj_map:
                self.buf.append(ord("@"))
                self.wi(self.obj_map[id(v)])
                return
            if v.ivars:
                self.buf.append(ord("I"))
            self.buf.append(ord("C"))
            self.wsym(v.cls)
            self.wv(v.val)
            if v.ivars:
                self._w_ivars(v.ivars)
            return
        if isinstance(v, RubyClassRef):
            if self._reg_obj(v):
                return
            self.buf.append(ord(v.tag))
            self.wi(len(v.name))
            self.buf.extend(v.name)
            return
        if isinstance(v, RubyBignum):
            if self._reg_obj(v):
                return
            self.buf.append(ord("l"))
            sign = ord("+") if v.value >= 0 else ord("-")
            self.buf.append(sign)
            mag = abs(v.value)
            nbytes = (mag.bit_length() + 7) // 8
            if nbytes % 2 == 1:
                nbytes += 1
            raw = mag.to_bytes(nbytes, "little")
            self.wi(nbytes // 2)
            self.buf.extend(raw)
            return
        if isinstance(v, RubyRegexp):
            if id(v) in self.obj_map:
                self.buf.append(ord("@"))
                self.wi(self.obj_map[id(v)])
                return
            if v.ivars:
                self.buf.append(ord("I"))
            self._reg_obj(v)
            self.buf.append(ord("/"))
            self.wi(len(v.raw))
            self.buf.extend(v.raw)
            self.buf.append(v.opts)
            if v.ivars:
                self._w_ivars(v.ivars)
            return
        raise TypeError(f"Unsupported type for MarshalWriter: {type(v)}")


def load_rvdata2(path: str) -> Any:
    with open(path, "rb") as f:
        return MarshalReader(f.read()).load()


def dump_rvdata2(path: str, obj: Any) -> None:
    data = MarshalWriter().dump(obj)
    with open(path, "wb") as f:
        f.write(data)
