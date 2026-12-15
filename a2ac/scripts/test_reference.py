import unittest
from reference import parse, raw_encode, raw_decode

TRACE = [
    "P>S#10:D|base=0;rev=1|def($1,tsmc_n2)|",
    "S>P#11^10:A|rev=1||",
    "P>S#12:Q|at=1|get(yld,$1)|evidence=req|in:zh-Hans",
    "S>P#13^12:R|at=1|yld($1)>=0.8:ratio[u,-,-]|",
    "P>S#14:C||brief(@m13)|b=100:tok;trust=all|out:en",
    r"P>S#15:Q||get(yld,tsmc_n2)||raw:zh-Hans:原文|附录;out:fr\n第二行\\n",
]
POS = TRACE + [
    "P>S#1:Q||get(yld,tsmc_n2)|evidence=req",
    "S>P#2^1:R||yld(tsmc_n2)>=0.8:ratio[u,-,-]|",
    "S>P#4^3:R||yld(tsmc_n2)~[0.8,0.9]:ratio[u,-,-]|",
    "S2>P#77^5:R||capex(tsmc_n2,d:2027)==-2.5:pct_yoy[f,-,@a1]|",
    "P>S#5:Q||get(yld,tsmc_n2)|src_after=2024-02-29|out:en",
    r"P>S#5:Q||get(yld,tsmc_n2)||in:zh-Hans@a7;out:en;raw:zh-Hans:甲|乙;丙",
    "P>S#5:Q||snap(state)|",
    "S>P#6^5:R||snap(12,@a44)|",
    "P>S#7^6:A|rev=12||",
    "S>P#6^5:E||err(base_mismatch,12)|",
    "P>S#5:Q||get(yld,tsmc_n2)||in:zh-Hans;out:en",
    "S>P#6^5:R||yld(tsmc_n2)<0.8:ratio[u,-,-];capex(tsmc_n2,d:2027)>=18:pct_yoy[v,0.95,@a44]|",
]
NEG = [
    "P>S#1:Q||get(yld,tsmc_n2)|boot=1",
    "P>S#1:Q|boot=1|get(yld,tsmc_n2)|",
    "P>S#1:Q||get(yld,tsmc_n2)",
    "P>S#1:Q||get(yld,tsmc_n2)||",
    "P>S#1:Q||get(yld,tsmc_n2)||;out:en",
    "P>S#1:Q||get(yld,tsmc_n2)||out:en;",
    "P>S#1:Q||get(yld,tsmc_n2)||out:en;in:zh-Hans",
    "P>S#1:Q||get(yld,tsmc_n2)||out:en; raw:en:x",
    "P>S#1:Q||get(yld,tsmc_n2)||out:en|raw:en:x",
    "P>S#1:Q||get(yld,tsmc_n2)||in:zh-hans",
    "P>S#1:Q||get(yld,tsmc_n2)||in:en;in:en",
    r"P>S#1:Q||get(yld,tsmc_n2)||raw:en:\x",
    "P>S#1:Q||get(yld,tsmc_n2)||raw:en:",
    "P>S#1:Q||get(yld,tsmc_n2)||raw:en:line\nmore",
    "P>S#1:Q||get(yld,tsmc_n2)||raw:en:\0",
    "P>S#1:Q||get(yld,tsmc_n2)||raw:en:"+"甲"*1366,
    b"P>S#1:Q||get(yld,tsmc_n2)||raw:en:\xff",
    b"\xef\xbb\xbfP>S#1:Q||get(yld,tsmc_n2)|",
    "P>S#0001:Q||get(yld,tsmc_n2)|",
    "P>S#9007199254740992:Q||get(yld,tsmc_n2)|",
    "P>S#1:q||get(yld,tsmc_n2)|",
    "P>S#1:Q||get(yld,tsmc_n2) |",
    "P>S#1:Q||get(yld,tsmc_n2)|src_after=2026-02-29",
    "P>S#1:Q||get(yld,tsmc_n2)|evidence=req,trust=v",
    "P>S#1:Q||get(yld,tsmc_n2)|trust=v;evidence=req",
    "P>S#1:Q||get(yld,tsmc_n2)|evidence=opt;evidence=req",
    "P>S#1:Q||get(yld,$1)|",
    "U>S#1:Q||get(yld,tsmc_n2)|",
    "S>P#1:R||yld(tsmc_n2)==0.8:ratio|",
    "S>P#1^1:R||yld(tsmc_n2)==0.8:ratio|",
    "S>P#2^1:R||yld(tsmc_n2)==+0.8:ratio|",
    "S>P#2^1:R||yld(tsmc_n2)==0.80:ratio|",
    "S>P#2^1:R||yld(tsmc_n2)==-0:ratio|",
    "S>P#2^1:R||yld(tsmc_n2)==1.1:ratio|",
    "S>P#2^1:R||yld(tsmc_n2)~0.8:ratio|",
    "S>P#2^1:R||yld(tsmc_n2)~[0.9,0.8]:ratio|",
    "S>P#2^1:R||yld(tsmc_n2)==0.8:ms|",
    "S>P#2^1:R||yld(tsmc_n2)==0.8:ratio[v,-,-]|",
    "S>P#2^1:R||yld(tsmc_n2)==0.8:ratio[f,0.9,-]|",
    "S>P#2^1:R||yld(tsmc_n2)==0.8:ratio[u,1.01,@a1]|",
    "S>P#2^1:R||capex(tsmc_n2,2027)==18:pct_yoy|",
    "S>P#2^1:R||capex(tsmc_n2,d:0000)==18:pct_yoy|",
    "P>S#2:D|base=1;rev=3|def($1,tsmc_n2)|",
    "P>S#2:D|base=1;rev=2|def($1,tsmc_n2);def($1,tsmc_n2)|",
    "P>S#2:D|base=1;rev=2|def($1,tsmc_n2)||out:en",
    "P>S#2^1:A|rev=1|unset(watch)|",
    "P>S#2^1:E||err(base_mismatch,-)|",
    "P>S#2^1:E||err(unauthorized,1)|",
    "P>S#2:C||submit(@m1)|",
]
class Contract(unittest.TestCase):
    def test_positive(self):
        for f in POS:
            with self.subTest(f=f):
                parse(f.encode())
    def test_negative(self):
        for f in NEG:
            with self.subTest(f=repr(f)[:200]):
                with self.assertRaises(ValueError):
                    parse(f if isinstance(f,bytes) else f.encode())
    def test_raw_semantics(self):
        result = parse(TRACE[-1].encode())
        self.assertEqual(result["lang"], {"raw":("zh-Hans", "原文|附录;out:fr\n第二行\\n")})
        for s in ("|;", "字\\n", "字\n", "字\r\n", " a\\r", "\\", "🙂"):
            self.assertEqual(raw_decode(raw_encode(s)),s)
    def test_claim_semantics(self):
        f = POS[-1]
        claims = parse(f.encode())["claims"]
        self.assertEqual(claims[0], {"pred":"yld","subject":"tsmc_n2","year":None,"op":"<",
                                      "values":["0.8"],"unit":"ratio","evidence":["u","-","-"]})
        self.assertEqual(claims[1], {"pred":"capex","subject":"tsmc_n2","year":"2027","op":">=",
                                      "values":["18"],"unit":"pct_yoy","evidence":["v","0.95","@a44"]})
    def test_effective_policy(self):
        for f, pol in [
            ("S>P#2^1:R||yld(tsmc_n2)<0.8:ratio|", {"evidence":"req"}),
            (POS[8], {"approx":"deny"}),
            (POS[8], {"trust":"v"}),
        ]:
            with self.subTest(f=f, pol=pol), self.assertRaises(ValueError):
                parse(f.encode(), reply_policy=pol)

if __name__ == "__main__":
    print(f"{len(POS)} accepted-frame cases; {len(NEG)} rejected-frame cases; additional semantic assertions.")
    unittest.main()

