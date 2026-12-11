"""LogiDoc-IN deterministic validator v2 (shipped post-processor).
validate(doc_text, pred) -> new pred dict with the 7 issue codes set/cleared by rules where the rule's inputs are available,
and the model's own flag kept where they are not (merge policy). Never changes extracted fields.
Rules: GSTIN format + PAN embed + state code 01-38 + mod-36 check char; vehicle registration; e-way bill > Rs 50,000;
tax amount = taxable x rate (+-Rs 1); tax type vs supplier/recipient state codes (recipient = Billed-to/Buyer/Payer GSTIN).
"""
import re

CH = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
RTO = {"OD","JH","WB","CG","MH","KA","TN","GJ","DL","UP","BR","HR","RJ","MP","TS","AP","PB","AS","KL"}
GST_RE = re.compile(r"\d{2}[A-Z]{5}\d{4}[A-Z][1-9A-Z]Z[0-9A-Z]")
DIG = str.maketrans("०१२३४५६७८९୦୧୨୩୪୫୬୭୮୯", "01234567890123456789")


def check_char(s14):
    tot = 0
    for i, c in enumerate(s14):
        p = CH.index(c) * (1 if i % 2 == 0 else 2)
        tot += p // 36 + p % 36
    return CH[(36 - tot % 36) % 36]


def gstin_status(g):
    """None if absent; else dict(valid, reason)."""
    if not g:
        return None
    g = str(g).strip().upper()
    if not GST_RE.fullmatch(g):
        return {"valid": False, "reason": "format/PAN-embed"}
    if not 1 <= int(g[:2]) <= 38:
        return {"valid": False, "reason": "state code"}
    if check_char(g[:14]) != g[14]:
        return {"valid": False, "reason": f"check char {g[14]} != computed {check_char(g[:14])}"}
    return {"valid": True, "reason": "ok"}


def vehicle_ok(v):
    v = re.sub(r"[\s\-]", "", str(v or "")).upper()
    return bool(re.fullmatch(r"[A-Z]{2}\d{2}[A-Z]{1,3}\d{4}", v)) and v[:2] in RTO


BILL_HDR = re.compile(
    r"(Billed\s+To|Bill\s+to|Party\s+Billed|Billed\s+Party|Party\s+GST(?:IN|N)|"
    r"बिल\s+प्राप्तकर्ता|ବିଲ୍\s+ପ୍ରାପକ|Name\s*&\s*Address\s+of\s+Customer)(?![A-Za-z])",
    re.I,
)
ROLE_PAYER_RE = re.compile(
    r"(?:BILL_TO|Bill\s+to|Freight\s+payable\s+by)\s*[:|\-]\s*(CNE|CNR|Consignee|Consignor)\b",
    re.I,
)


def payer_gstin(text, pred=None):
    t = text.translate(DIG)
    rm = ROLE_PAYER_RE.search(t)
    if rm and pred:
        role = rm.group(1).lower()
        if role in ("cne", "consignee") and pred.get("consignee_gstin"):
            return str(pred["consignee_gstin"]).strip().upper()
        if role in ("cnr", "consignor") and pred.get("consignor_gstin"):
            return str(pred["consignor_gstin"]).strip().upper()
    m = BILL_HDR.search(t)
    if m:
        rest = t[m.end():]
        for g in re.finditer(r"(?<![0-9A-Z])\d{2}[0-9A-Z]{8,16}(?![0-9A-Z])", rest):
            tok = g.group(0)
            if re.search(r"[A-Z]", tok[2:]):
                return tok
    if pred and pred.get("doc_type") == "hire_invoice":
        cands = [pred.get("consignor_gstin"), pred.get("consignee_gstin")]
        cands = [str(c).strip().upper() for c in cands if c]
        if len(set(cands)) == 1:
            return cands[0]
    return None


def tax_rate(text, pred):
    t = text.translate(DIG)
    m = re.search(r"\b(IGST|CGST|Integrated\s+(?:Tax|GST)|Central\s+(?:Tax|GST))\s*(?:@|\||:)?\s*([\d.]+)\s*%", t, re.I)
    if m:
        head = m.group(1).lower()
        mult = 1 if ("igst" in head or "integrated" in head) else 2
        return float(m.group(2)) / 100.0 * mult
    m = re.search(r"CGST\s*\+\s*SGST\s+([\d.]+)\s*\+\s*([\d.]+)", t, re.I)
    if m:
        return (float(m.group(1)) + float(m.group(2))) / 100.0
    m = re.search(r"\bGST_RATE\s*[:=]\s*([\d.]+)\b", t, re.I)
    if m:
        return float(m.group(1)) / 100.0
    m = re.search(r"(?<!Central )(?<!State )(?<!Integrated )\bGST\s*(?:@)?\s*([\d.]+)\s*%", t, re.I)
    if m:
        return float(m.group(1)) / 100.0
    tc = pred.get("tax_check") if isinstance(pred.get("tax_check"), dict) else None
    if tc and tc.get("rate_pct") is not None:
        try:
            return float(tc["rate_pct"]) / 100.0
        except Exception:
            return None
    return None


def validate(doc_text, pred):
    p = dict(pred)
    model = set(p.get("issues") or [])
    out = set(model)
    why = {}
    for k in ("consignor", "consignee", "transporter"):
        code = f"INVALID_GSTIN_{k.upper()}"
        s = gstin_status(p.get(f"{k}_gstin"))
        if s is None:
            out.discard(code)
        elif s["valid"]:
            out.discard(code)
        else:
            out.add(code)
            why[code] = s["reason"]
    if p.get("vehicle_no"):
        (out.discard if vehicle_ok(p["vehicle_no"]) else out.add)("INVALID_VEHICLE_NO")
    try:
        gv = float(p.get("goods_value") or 0)
    except Exception:
        gv = None
    if gv is not None and p.get("doc_type") in ("lorry_receipt", "freight_invoice"):
        (out.add if (gv > 50000 and not p.get("eway_bill_no")) else out.discard)("MISSING_EWAY_BILL")
    if p.get("doc_type") in ("freight_invoice", "hire_invoice"):
        if p.get("tax_type") in ("IGST", "CGST+SGST"):
            rate = tax_rate(doc_text, p)
            try:
                tx = float(p.get("freight_amount"))
                tt = float(p.get("total_tax"))
                if rate is not None:
                    (out.add if abs(tt - round(tx * rate, 2)) > 1.0 + 1e-9 else out.discard)("TAX_AMOUNT_MISMATCH")
            except Exception:
                pass
            pg = payer_gstin(doc_text, p)
            sup = p.get("transporter_gstin")
            if pg and sup:
                ps = gstin_status(pg)
                if ps and not ps["valid"]:
                    out.discard("WRONG_TAX_TYPE")
                elif ps:
                    same = str(sup)[:2] == pg[:2]
                    (out.add if ((p["tax_type"] == "IGST") == same) else out.discard)("WRONG_TAX_TYPE")
        elif p.get("tax_type") == "RCM":
            out.discard("TAX_AMOUNT_MISMATCH")
            out.discard("WRONG_TAX_TYPE")
    p["issues"] = sorted(out)
    p["status"] = "FLAG" if p["issues"] else "OK"
    p["_validator"] = {"added": sorted(out - model), "removed": sorted(model - out), "why": why}
    return p
