import unicodedata as u
C="Lu Ll Lt Lm Lo Mn Mc Me Nd Nl No Pc Pd Ps Pe Pi Pf Po Sm Sc Sk So Zs Zl Zp Cc Cf Cs Co Cn".split()
S="ABCDEFGHIJKLMNOPQRSTUVWXYZ!#$%"
out=[];last=None;start=0
def d(n): return "%x"%n
prev=0
for c in range(0x110000):
    k=C.index(u.category(chr(c)))
    if k!=last:
        out.append((d(c-prev),k)); prev=c; last=k
s="".join((h if h!="1" else "")+S[k] for h,k in out)
open('cats.lmn','w').write('''// The general category of every character, made from Unicode %s: runs of one
// category, each as how far it is from the start of the one before (in hex,
// nothing for 1) and a letter from `letters` for its category, in the order
// Lu Ll Lt Lm Lo Mn Mc Me Nd Nl No Pc Pd Ps Pe Pi Pf Po Sm Sc Sk So Zs Zl Zp
// Cc Cf Cs Co Cn.
pub struct Cats {
    from: List[Int],
    kind: List[Int],
}

fn letters() -> Str { "%s" }

pub fn cats() -> Cats {
    let mut t = Cats { from: [], kind: [] }
    let b = runs().to_bytes()
    let mut n = 0
    let mut some = false
    let mut at = 0
    for i in 0..<b.len() {
        let c = b[i]
        let d = if c >= 48 && c <= 57 { c - 48 } else if c >= 97 && c <= 102 { c - 87 } else { -1 }
        if d >= 0 {
            n = n * 16 + d
            some = true
            continue
        }
        at = at + (if some { n } else { 1 })
        t.from.push(at)
        t.kind.push(if c >= 65 { c - 65 } else if c == 33 { 26 } else { c - 8 })
        n = 0
        some = false
    }
    t
}

pub fn of(self: Cats, c: Int) -> Int {
    let mut lo = 0
    let mut hi = self.from.len()
    while hi - lo > 1 {
        let mid = (lo + hi) / 2
        if self.from[mid] <= c { lo = mid } else { hi = mid }
    }
    self.kind[lo]
}

// The categories of the first 128 characters, by the same letters.
pub fn ascii() -> Bytes { "%s".to_bytes() }

pub fn number(c: Int) -> Int { if c >= 65 { c - 65 } else if c == 33 { 26 } else { c - 8 } }

fn runs() -> Str {
    "%s"
}

test "categories" {
    let t = cats()
    for (c, k) in [(65, 0), (97, 1), (0xe9, 1), (0xc9, 0), (0x4e2d, 4), (0x301, 5), (0x663, 8), (95, 11), (0xa0, 22), (0x1f600, 21), (0x10ffff, 29)] { assert_eq(t.of(c), k) }
    for c in 0..<128 { assert_eq(t.of(c), number(ascii()[c])) }
}
'''%(u.unidata_version,S,"".join(S[C.index(u.category(chr(c)))] for c in range(128)),s))
print(len(s),len(out))
