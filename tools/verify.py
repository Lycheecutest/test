#!/usr/bin/env python3
"""Independently parse and verify the v2 signature, digest and ZIP CRCs."""
import hashlib,struct,sys,zipfile,io,zlib
from pathlib import Path
from cryptography import x509
from cryptography.hazmat.primitives import hashes,serialization
from cryptography.hazmat.primitives.asymmetric import padding

def u32(b,p=0):return struct.unpack_from('<I',b,p)[0]
def u64(b,p=0):return struct.unpack_from('<Q',b,p)[0]
def lp(b,p=0):
    n=u32(b,p);end=p+4+n;assert end<=len(b);return b[p+4:end],end
b=Path(sys.argv[1]).read_bytes();e=b.rfind(b'PK\x05\x06');c=u32(b,e+16);assert b[c-16:c]==b'APK Sig Block 42';n=u64(b,c-24);start=c-n-8;assert u64(b,start)==n
pair=b[start+8:c-24];assert u64(pair)==len(pair)-8 and u32(pair,8)==0x7109871a
signers,p=lp(pair,12);assert p==len(pair);signer,p=lp(signers);assert p==len(signers)
signed,p=lp(signer);signatures,p=lp(signer,p);pub,p=lp(signer,p);assert p==len(signer)
entry,p=lp(signatures);assert p==len(signatures) and u32(entry)==0x0103;signature,p=lp(entry,4);assert p==len(entry)
digests,p=lp(signed);certs,p=lp(signed,p);attrs,p=lp(signed,p);assert p==len(signed) and not attrs
entry,p=lp(digests);assert p==len(digests) and u32(entry)==0x0103;expected,p=lp(entry,4);assert p==len(entry)
certder,p=lp(certs);assert p==len(certs);cert=x509.load_der_x509_certificate(certder);assert cert.public_key().public_bytes(serialization.Encoding.DER,serialization.PublicFormat.SubjectPublicKeyInfo)==pub
cert.public_key().verify(signature,signed,padding.PKCS1v15(),hashes.SHA256())
end=bytearray(b[e:]);struct.pack_into('<I',end,16,start);chunks=[]
for part in (b[:start],b[c:e],end):
    for i in range(0,len(part),1048576):
        chunk=part[i:i+1048576];chunks.append(hashlib.sha256(b'\xa5'+struct.pack('<I',len(chunk))+chunk).digest())
actual=hashlib.sha256(b'\x5a'+struct.pack('<I',len(chunks))+b''.join(chunks)).digest();assert actual==expected
with zipfile.ZipFile(io.BytesIO(b)) as z:
    assert z.testzip() is None;dex=z.read('classes.dex');assert dex[12:32]==hashlib.sha1(dex[32:]).digest();assert u32(dex,8)==zlib.adler32(dex[12:])&0xffffffff
print('PASS: APK Signature Scheme v2 RSA/SHA-256; content digest; all ZIP CRCs; DEX header checksum')
