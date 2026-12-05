#!/usr/bin/env python3
"""Rebuild WebView assets, patch the known original Android toolbar, sign APK v2.
Requires Python 3.10+ and cryptography. No Android SDK needed for this rebuild.
"""
from __future__ import annotations
import argparse, datetime, hashlib, io, json, pathlib, struct, zipfile, zlib
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.x509.oid import NameOID
from patch_host import patch_overlay_toolbar
ROOT=pathlib.Path(__file__).resolve().parents[1]
U32=lambda v:struct.pack('<I',v)
U64=lambda v:struct.pack('<Q',v)
LP=lambda b:U32(len(b))+b
MAGIC=b'APK Sig Block 42'
ALG=0x0103 # RSASSA-PKCS1-v1_5 with SHA-256

def merged_guide(src=ROOT/'src'):
    data=json.loads((src/'curated.json').read_text())
    ids=[x['id'] for group in data.values() for x in group];assert len(ids)==len(set(ids)), 'duplicate guide IDs'
    plates=json.loads((src/'plates.json').read_text())
    catalog=json.loads((src/'catalog.json').read_text())
    envs={x['id'] for x in catalog['environments']};seen=set()
    for group in data.values():
        for x in group:
            assert x.get('auditSource','').startswith('https://'), ('missing source',x['id'])
            assert x.get('publishedEnvironments') and set(x['publishedEnvironments'])<=envs, ('invalid environment',x['id'])
    for x in data['plates']:
        plate=x.get('originalPlate'); assert plate in plates and x['compatiblePlates']==[plate], ('must use reported plate',x['id'])
        assert x.get('auditLevel') in ('community','tested') and x.get('steps'), ('no speculative concrete recipe',x['id'])
        assert x['usedSlots']==len(x['steps'])+bool(x.get('preSauce'))<=plates[plate]['cap']+1, ('invalid capacity',x['id'])
        key=(plate,x['base'],x.get('preSauce',''),tuple(x['steps'])); assert key not in seen, ('duplicate recipe',x['id']); seen.add(key)
    for x in data['recipes']:
        assert not x.get('steps') and '食材示例' not in x['body'], ('category rule is not a concrete recipe',x['id'])
    return data

def render(src=ROOT/'src'):
    catalog=json.loads((src/'catalog.json').read_text());catalog.pop('unlockExamples',None);catalog.pop('unconfirmed',None);catalog['unconfirmed']=[]
    values={'CSS':(src/'guide.css').read_text(),'JS':(src/'planner.js').read_text()+'\n'+(src/'guide.js').read_text()}
    for key,name in [('DATA','guide.json'),('PLATES','plates.json'),('CATALOG','catalog.json')]:
        values[key]=json.dumps(merged_guide(src) if key=='DATA' else catalog if key=='CATALOG' else json.loads((src/name).read_text()),ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
    s=(src/'guide.html').read_text()
    for k,v in values.items():s=s.replace('/*__'+k+'__*/',v)
    return s.encode()

def patch_manifest(b,parallel):
    # Original AXML has UTF-8 strings. Fixed-length substitutions preserve offsets.
    assert b.count(b'0.1.5\x00')==1
    b=b.replace(b'0.1.5\x00',b'0.3.4\x00')
    if parallel:
        assert b.count(b'com.cakehelper.overlay\x00')==1
        b=b.replace(b'com.cakehelper.overlay\x00',b'com.cakehelper.guide21\x00')
        old='蛋糕助手'.encode(); new='蛋糕校订'.encode()
        assert b.count(old+b'\x00')==1
        b=b.replace(old+b'\x00',new+b'\x00')
    # Find manifest start element and patch versionCode typed integer.
    b=bytearray(b); off=8
    while off<len(b):
        typ,h,size=struct.unpack_from('<HHI',b,off)
        if typ==0x102:
            _,name,ast,asz,ac,_,_,_=struct.unpack_from('<IIHHHHHH',b,off+16)
            assert name==24 # manifest string-pool index in v0.1.5
            for j in range(ac):
                a=off+16+ast+j*asz
                _,nm,_,_,_,tp,value=struct.unpack_from('<IIIHBBI',b,a)
                if nm==5:
                    assert tp==0x10 and value==6
                    struct.pack_into('<I',b,a+16,12);return bytes(b)
            raise ValueError('versionCode missing')
        off+=size
    raise ValueError('manifest element missing')

def patch_dex(b,parallel):
    b=patch_overlay_toolbar(b)
    if parallel:
        old=b'package:com.cakehelper.overlay\x00'; new=b'package:com.cakehelper.guide21\x00'
        assert len(old)==len(new) and b.count(old)==1
        b=b.replace(old,new)
    b=bytearray(b); b[12:32]=hashlib.sha1(b[32:]).digest(); struct.pack_into('<I',b,8,zlib.adler32(b[12:])&0xffffffff)
    return bytes(b)

def unsigned(original,parallel):
    with zipfile.ZipFile(original) as old:
        assert old.testzip() is None
        data={'AndroidManifest.xml':patch_manifest(old.read('AndroidManifest.xml'),parallel),'classes.dex':patch_dex(old.read('classes.dex'),parallel),'assets/guide.html':render(),'assets/guide.json':json.dumps(merged_guide(),ensure_ascii=False,separators=(',',':')).encode()}
    out=io.BytesIO()
    with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for name,value in data.items():
            info=zipfile.ZipInfo(name,(2026,12,3,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;z.writestr(info,value)
    return out.getvalue()

def zip_parts(b):
    e=b.rfind(b'PK\x05\x06');assert e>=0 and e+22+struct.unpack_from('<H',b,e+20)[0]==len(b)
    c=struct.unpack_from('<I',b,e+16)[0];assert b[c:c+4]==b'PK\x01\x02'
    return c,e

def digest(parts):
    chunks=[]
    for part in parts:
        for i in range(0,len(part),1024*1024):
            chunk=part[i:i+1024*1024];chunks.append(hashlib.sha256(b'\xa5'+U32(len(chunk))+chunk).digest())
    return hashlib.sha256(b'\x5a'+U32(len(chunks))+b''.join(chunks)).digest()

def keypair(path):
    if path.exists():
        key=serialization.load_pem_private_key(path.read_bytes(),password=None)
    else:
        key=rsa.generate_private_key(public_exponent=65537,key_size=2048)
        path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(key.private_bytes(serialization.Encoding.PEM,serialization.PrivateFormat.PKCS8,serialization.NoEncryption()));path.chmod(0o600)
    dn=x509.Name([x509.NameAttribute(NameOID.COMMON_NAME,'CakeHelper local signing')]); now=datetime.datetime(2026,12,3,tzinfo=datetime.timezone.utc)
    # Deterministic certificate for a given key; same identity on subsequent builds.
    serial=int.from_bytes(hashlib.sha256(key.public_key().public_bytes(serialization.Encoding.DER,serialization.PublicFormat.SubjectPublicKeyInfo)).digest()[:19],'big') or 1
    cert=x509.CertificateBuilder().subject_name(dn).issuer_name(dn).public_key(key.public_key()).serial_number(serial).not_valid_before(now-datetime.timedelta(days=1)).not_valid_after(now+datetime.timedelta(days=365*30)).sign(key,hashes.SHA256())
    return key,cert

def sign(b,key,cert):
    c,e=zip_parts(b); h=digest([b[:c],b[c:e],b[e:]])
    signed=LP(LP(U32(ALG)+LP(h)))+LP(LP(cert.public_bytes(serialization.Encoding.DER)))+LP(b'')
    sig=key.sign(signed,padding.PKCS1v15(),hashes.SHA256()); pub=key.public_key().public_bytes(serialization.Encoding.DER,serialization.PublicFormat.SubjectPublicKeyInfo)
    signer=LP(signed)+LP(LP(U32(ALG)+LP(sig)))+LP(pub)
    payload=U32(0x7109871a)+LP(LP(signer));pair=U64(len(payload))+payload
    size=len(pair)+24;block=U64(size)+pair+U64(size)+MAGIC
    eocd=bytearray(b[e:]);struct.pack_into('<I',eocd,16,c+len(block));return b[:c]+block+b[c:e]+eocd

def main():
    p=argparse.ArgumentParser();p.add_argument('--original',type=pathlib.Path,default=ROOT/'original/CakeHelper-v0.1.5.apk');p.add_argument('--key',type=pathlib.Path,default=ROOT/'local-signing.pem');p.add_argument('--out',type=pathlib.Path,default=ROOT/'dist/CakeHelper-v0.3.4.apk');p.add_argument('--same-package',action='store_true',help='Cannot install over original without original signing key');a=p.parse_args()
    key,cert=keypair(a.key);b=sign(unsigned(a.original,not a.same_package),key,cert);a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_bytes(b)
    print(f'{a.out} {len(b)} bytes SHA256 {hashlib.sha256(b).hexdigest()}')
if __name__=='__main__':main()
