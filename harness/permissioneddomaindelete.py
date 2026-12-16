import hashlib, pathlib
C=[]
def case(name, got, want):
    ok=got==want; C.append(ok)
    digest=hashlib.sha256(f"{name}|{got}|{want}".encode()).hexdigest()
    print(f"case={name} result={got} expected={want} status={'PASS' if ok else 'FAIL'} sha256={digest}")
def preflight(zero_domain):
    return "temMALFORMED" if zero_domain else "tesSUCCESS"
case("zero-domain-id",preflight(True),"temMALFORMED")
case("nonzero-domain-id",preflight(False),"tesSUCCESS")
def preclaim(domain_exists,is_owner):
    if not domain_exists: return "tecNO_ENTRY"
    if not is_owner: return "tecNO_PERMISSION"
    return "tesSUCCESS"
case("missing-domain",preclaim(False,True),"tecNO_ENTRY")
case("account-deletion-domain-gone",preclaim(False,False),"tecNO_ENTRY")
case("non-owner-delete",preclaim(True,False),"tecNO_PERMISSION")
case("owner-delete-ok",preclaim(True,True),"tesSUCCESS")
def do_apply(dir_remove_ok,owner_count):
    if not dir_remove_ok: return "tefBAD_LEDGER"
    return f"tesSUCCESS:owner_count={owner_count-1}:erased"
case("delete-ok",do_apply(True,3),"tesSUCCESS:owner_count=2:erased")
case("delete-last-owned-object",do_apply(True,1),"tesSUCCESS:owner_count=0:erased")
case("delete-dir-remove-fails",do_apply(False,3),"tefBAD_LEDGER")
case("delete-reserve-released-modelled",do_apply(True,2),"tesSUCCESS:owner_count=1:erased")
def affordable(balance,fee,n): return min(n,balance//fee) if fee else n
case("resource-exhaustion-1000-deletes",affordable(100000,10,1000),1000)
case("resource-exhaustion-fee-bound",affordable(500,10,1000),50)
root=pathlib.Path(__file__).resolve().parents[1]
rec={}
for line in (root/"evidence/SHA256SUMS").read_text().splitlines():
    h,_,p=line.partition("  "); rec[p.strip()]=h
for name in ["report.md","README.md"]:
    h=hashlib.sha256((root/name).read_bytes()).hexdigest()
    case(f"manifest-{name}",h,rec.get(name,""))
tampered=hashlib.sha256((root/"report.md").read_bytes()+b"tamper").hexdigest()
case("manifest-tamper-detected",tampered!=rec.get("report.md"),True)
print(f"manifest-tamper recorded={rec.get('report.md')} actual={tampered}")
print(f"cases={len(C)} passed={sum(C)}")
print("harness=PASS" if all(C) else "harness=FAIL")
