#!/usr/bin/env python3
"""Sign a strictly numeric AGROFIT snapshot. Separate format, no rules, no advice."""
import datetime
import hashlib
import json
import os
import pathlib
import re
import subprocess
import tempfile
ROOT=pathlib.Path(__file__).resolve().parent.parent
DATA=ROOT/'data'
ORDER=int('ffffffff00000000ffffffffffffffffbce6faada7179e84f3b9cac2fc632551',16)
FIELDS=('received_yyyymmdd','formulated_rows','formulated_unique','technical_unique','technical_herbicide_unique','soy_unique','soy_herbicide_unique','gm_soy_unique','gm_soy_herbicide_unique','soy_union_unique','soy_herbicide_union_unique','soy_overlap','soy_herbicide_overlap')
HASHES=('sha256_formulated_csv','sha256_technical_csv','sha256_compact_catalog')
def validate(obj):
    if type(obj) is not dict or set(obj)!={'schema','version',*FIELDS,*HASHES} or obj['schema']!='APUAGROFIT1':
        raise ValueError('Schema exclusivamente cadastral exigido')
    v=obj['version']
    if type(v) is not int or not 7<=v<=999999999:
        raise ValueError('Versao invalida')
    n=[obj[f] for f in FIELDS]
    if any(type(x) is not int or not 0<=x<=999999999 for x in n):
        raise ValueError('Numeros invalidos')
    date,rows,form,tech,techherb,soy,soyherb,gm,gmherb,union,herbunion,over,herbover=n
    if not 20000101<=date<=20991231:
        raise ValueError('Data de recebimento invalida')
    datetime.date(date//10000,date//100%100,date%100)
    if not (0<form<=rows and 0<tech and techherb<=tech and soy<=form and gm<=form and soyherb<=soy and gmherb<=gm and over<=min(soy,gm) and herbover<=min(soyherb,gmherb,over) and union==soy+gm-over<=form and herbunion==soyherb+gmherb-herbover<=union):
        raise ValueError('Totais e intersecoes inconsistentes')
    hashes=[obj[k] for k in HASHES]
    if any(type(x) is not str or not re.fullmatch('[0-9a-f]{64}',x) for x in hashes):
        raise ValueError('Hashes alterados/invalidos')
    body=(f'APUAGROFIT1|{v}\n'+'|'.join(map(str,n))+'\n'+'|'.join(hashes)+'\n').encode('ascii')
    if len(body)>512:raise ValueError('Pacote grande demais')
    return v,body
def run(*args):
    subprocess.run(['openssl',*args],check=True,stdout=subprocess.DEVNULL)
def main():
    version,body=validate(json.loads((DATA/'agrofit_snapshot.json').read_text(encoding='utf-8')))
    scalar=os.environ.pop('FITO_SIGNING_SCALAR','')
    if not re.fullmatch('[0-9a-fA-F]{64}',scalar) or not 0<int(scalar,16)<ORDER:
        raise SystemExit('Chave do cofre ausente ou invalida')
    der=bytes.fromhex('30310201010420')+bytes.fromhex(scalar)+bytes.fromhex('a00a06082a8648ce3d030107')
    del scalar
    public=DATA/'chave_publica.pem'
    feed=DATA/'agrofit_cadastral.apu'
    with tempfile.TemporaryDirectory(prefix='agrofit-sign-') as temp:
        td=pathlib.Path(temp)
        key=td/'key.der'; pub=td/'pub.pem'; msg=td/'body'; sig=td/'sig'
        key.write_bytes(der);key.chmod(0o600);del der
        run('pkey','-inform','DER','-in',str(key),'-pubout','-out',str(pub))
        if public.read_bytes()!=pub.read_bytes():
            raise SystemExit('Chave publica divergente - recusar')
        if feed.exists():
            oldsig,oldbody=feed.read_bytes().split(b'\n',1)
            (td/'old.sig').write_bytes(bytes.fromhex(oldsig.decode('ascii')))
            (td/'old.body').write_bytes(oldbody)
            run('dgst','-sha256','-verify',str(pub),'-signature',str(td/'old.sig'),str(td/'old.body'))
            header=oldbody.split(b'\n',1)[0]
            if not header.startswith(b'APUAGROFIT1|'):raise SystemExit('Formato anterior invalido')
            oldversion=int(header.split(b'|',1)[1])
            if version<oldversion or (version==oldversion and oldbody!=body):raise SystemExit('Versao nao crescente')
            if version==oldversion:
                print('Pacote cadastral ja assinado');return
        msg.write_bytes(body)
        run('dgst','-sha256','-sign',str(key),'-keyform','DER','-out',str(sig),str(msg))
        run('dgst','-sha256','-verify',str(pub),'-signature',str(sig),str(msg))
        signature=sig.read_bytes()
        if not 1<=len(signature)<=80:raise SystemExit('Assinatura longa demais')
        feed.write_bytes(signature.hex().encode('ascii')+b'\n'+body)
        print('V'+str(version)+' cadastral assinada; SHA256 corpo: '+hashlib.sha256(body).hexdigest())
if __name__=='__main__':main()
