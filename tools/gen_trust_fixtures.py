#!/usr/bin/env python3
"""Writes bloodpdf/src/data/trust_fixtures.blood: a small public key infrastructure, revocation
data made with it, and files signed and time-stamped by pyHanko, for the tests. The plain file
comes from fixtures.blood.

Needs pyhanko and cryptography.
"""
import base64, datetime as dt, io, os, re, zlib
from asn1crypto import keys as akeys, x509 as ax
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization as ser
from cryptography.hazmat.primitives.asymmetric import ec, ed25519, rsa
from cryptography.x509 import ocsp
from cryptography.x509.oid import ExtendedKeyUsageOID as EKU
from pyhanko.pdf_utils.incremental_writer import IncrementalPdfFileWriter
from pyhanko.sign import fields, signers
from pyhanko.sign.timestamps.dummy_client import DummyTimeStamper
from pyhanko_certvalidator import ValidationContext
from pyhanko_certvalidator.registry import SimpleCertificateStore

here = os.path.dirname(os.path.abspath(__file__))
data = os.path.join(here, "..", "bloodpdf", "src", "data")
plain = zlib.decompress(base64.b64decode(re.search(r'const FX_PDF_RL: str = "([^"]*)"', open(os.path.join(data, "fixtures.blood")).read()).group(1)))
items = []
def add(name, d): items.append((name, base64.b64encode(zlib.compress(bytes(d), 9)).decode()))
day = lambda s: dt.datetime.fromisoformat(s).replace(tzinfo=dt.timezone.utc)

certs = {}; serial = 100
def cert(name, by=None, frm="2026-01-01", to="2036-01-01", ca=None, usage=("digital_signature",), eku=(), key=None, more=()):
    global serial; serial += 1
    key = key or ec.generate_private_key(ec.SECP256R1())
    ic, ik = certs[by] if by else (None, key)
    dn = x509.Name([x509.NameAttribute(x509.NameOID.ORGANIZATION_NAME, "Bloodpdf tests"), x509.NameAttribute(x509.NameOID.COMMON_NAME, name)])
    b = (x509.CertificateBuilder().subject_name(dn).issuer_name(ic.subject if ic else dn).public_key(key.public_key()).serial_number(serial)
         .not_valid_before(day(frm)).not_valid_after(day(to)))
    if ca is not None: b = b.add_extension(x509.BasicConstraints(True, ca if ca >= 0 else None), True); usage = ("key_cert_sign", "crl_sign", *usage)
    names = "digital_signature content_commitment key_encipherment data_encipherment key_agreement key_cert_sign crl_sign encipher_only decipher_only".split()
    b = b.add_extension(x509.KeyUsage(**{n: n in usage for n in names}), True)
    if eku: b = b.add_extension(x509.ExtendedKeyUsage(eku), True)
    for e, crit in more: b = b.add_extension(e, crit)
    c = b.sign(ik, None if isinstance(ik, ed25519.Ed25519PrivateKey) else hashes.SHA256()); certs[name] = (c, key); return c

aia = x509.AuthorityInformationAccess([
    x509.AccessDescription(x509.AuthorityInformationAccessOID.OCSP, x509.UniformResourceIdentifier("http://ocsp.example.test/")),
    x509.AccessDescription(x509.AuthorityInformationAccessOID.CA_ISSUERS, x509.UniformResourceIdentifier("http://example.test/ca.crt"))])
cdp = x509.CRLDistributionPoints([x509.DistributionPoint([x509.UniformResourceIdentifier("http://example.test/ca.crl")], None, None, None)])
cert("Root", ca=-1, to="2056-01-01")
cert("CA", "Root", ca=0)
cert("Signer", "CA", to="2026-06-01", usage=("digital_signature", "content_commitment"), more=[(aia, False), (cdp, False)])
cert("Short TSA", "Root", to="2027-01-01", eku=(EKU.TIME_STAMPING,), key=rsa.generate_private_key(65537, 2048))
cert("Long TSA", "Root", to="2046-01-01", eku=(EKU.TIME_STAMPING,), key=rsa.generate_private_key(65537, 2048))
cert("OCSP helper", "CA", eku=(EKU.OCSP_SIGNING,))
cert("Encrypt only", "CA", usage=("key_agreement",))
cert("Web server", "CA", eku=(EKU.SERVER_AUTH,))
cert("Document signer", "CA", eku=(x509.ObjectIdentifier("1.3.6.1.5.5.7.3.36"),))
cert("Not a CA", "CA")
cert("Below not a CA", "Not a CA")
cert("Second CA", "CA", ca=0)
cert("Too deep", "Second CA")
cert("Small key", "CA", key=rsa.generate_private_key(65537, 1024))
cert("Unknown extension", "CA", more=[(x509.UnrecognizedExtension(x509.ObjectIdentifier("1.2.3.4"), b"\5\0"), True)])
cert("Edwards CA", "Root", ca=0, key=ed25519.Ed25519PrivateKey.generate())
cert("Below Edwards", "Edwards CA")
cert("Other root", ca=-1)
pem = lambda n: certs[n][0].public_bytes(ser.Encoding.PEM)
add("FX_TRUST_CERTS", b"".join(map(pem, certs)))

def crl(name, by, at, until, revoked=()):
    c, k = certs[by]
    b = x509.CertificateRevocationListBuilder().issuer_name(c.subject).last_update(day(at)).next_update(day(until))
    for who, when, why in revoked:
        b = b.add_revoked_certificate(x509.RevokedCertificateBuilder().serial_number(certs[who][0].serial_number).revocation_date(day(when)).add_extension(x509.CRLReason(why), False).build())
    d = b.sign(k, hashes.SHA256()).public_bytes(ser.Encoding.DER)
    if name: add(name, d)
    return d
compromised = x509.ReasonFlags.key_compromise
root_ok = crl("FX_CRL_ROOT", "Root", "2026-02-01", "2036-01-01")
ca_ok = crl("FX_CRL_CA", "CA", "2026-02-20", "2026-03-20")
crl("FX_CRL_EARLY", "CA", "2026-05-01", "2026-12-01", [("Signer", "2026-02-10", compromised)])
crl("FX_CRL_LATE", "CA", "2026-05-01", "2026-12-01", [("Signer", "2026-04-10", compromised)])
def answer(name, by, status, at="2026-02-25", until="2026-03-25", when=None, attach=()):
    b = ocsp.OCSPResponseBuilder().add_response(certs["Signer"][0], certs["CA"][0], hashes.SHA1(), status, day(at), day(until), day(when) if when else None, compromised if when else None)
    b = b.responder_id(ocsp.OCSPResponderEncoding.HASH, certs[by][0])
    if attach: b = b.certificates([certs[x][0] for x in attach])
    d = b.sign(certs[by][1], hashes.SHA256()).public_bytes(ser.Encoding.DER); add(name, d); return d
S = ocsp.OCSPCertStatus
answer("FX_OCSP_GOOD", "CA", S.GOOD)
helped = answer("FX_OCSP_HELPER", "OCSP helper", S.GOOD, attach=["OCSP helper"])
answer("FX_OCSP_FAKE", "Signer", S.GOOD, attach=["Signer"])
answer("FX_OCSP_REVOKED", "CA", S.REVOKED, when="2026-02-10")

hc = lambda n: ax.Certificate.load(certs[n][0].public_bytes(ser.Encoding.DER))
hk = lambda n: akeys.PrivateKeyInfo.load(certs[n][1].private_bytes(ser.Encoding.DER, ser.PrivateFormat.PKCS8, ser.NoEncryption()))
store = SimpleCertificateStore(); store.register_multiple([hc("CA")])
signer = signers.SimpleSigner(signing_cert=hc("Signer"), signing_key=hk("Signer"), cert_registry=store)
def stamper(n, when): return DummyTimeStamper(hc(n), hk(n), fixed_dt=day(when))
def context(when, **kw): return ValidationContext(trust_roots=[hc("Root")], other_certs=[hc("CA")], moment=day(when), crls=[root_ok, ca_ok], ocsps=[helped], revocation_mode="soft-fail", **kw)
def sign(name, src, tsa=None, **kw):
    meta = signers.PdfSignatureMetadata(field_name="Sig", md_algorithm="sha256", **kw)
    o = signers.PdfSigner(meta, signer, timestamper=tsa).sign_pdf(IncrementalPdfFileWriter(io.BytesIO(src)))
    add(name, o.getvalue()); return o.getvalue()
P, A = fields.SigSeedSubFilter.PADES, fields.SigSeedSubFilter.ADOBE_PKCS7_DETACHED
sign("FX_SIG_PLAIN", plain, subfilter=P)
sign("FX_SIG_STAMPED", plain, stamper("Short TSA", "2026-03-01"), subfilter=P)
sign("FX_SIG_ADOBE", plain, stamper("Short TSA", "2026-03-01"), subfilter=A, embed_validation_info=True, validation_context=context("2026-03-01"))
lt = sign("FX_SIG_STORE", plain, stamper("Short TSA", "2026-03-01"), subfilter=P, embed_validation_info=True, validation_context=context("2026-03-01"))
o = signers.PdfTimeStamper(stamper("Long TSA", "2026-12-01"), field_name="Later").timestamp_pdf(IncrementalPdfFileWriter(io.BytesIO(lt)), "sha256")
add("FX_SIG_ARCHIVE", o.getvalue())
key = certs["Signer"][1].private_bytes(ser.Encoding.PEM, ser.PrivateFormat.PKCS8, ser.NoEncryption())
add("FX_PEM_SIGNER", key + pem("Signer") + pem("CA"))
key = certs["Short TSA"][1].private_bytes(ser.Encoding.PEM, ser.PrivateFormat.PKCS8, ser.NoEncryption())
add("FX_PEM_TSA", key + pem("Short TSA"))

out = os.path.join(data, "trust_fixtures.blood")
with open(out, "w") as f:
    f.write("/// Certificates, revocation data and signed files, for the tests. The keys are throwaway test\n/// keys. Generated by tools/gen_trust_fixtures.py; don't edit.\nnamespace bloodpdf\n")
    for n, s in items: f.write(f'\nconst {n}: str = "{s}"\n')
print(len(items), "fixtures,", os.path.getsize(out), "bytes")
