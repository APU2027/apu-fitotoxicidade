#!/usr/bin/env python3
"""Gera chave local, configura sketch e assina pacote FITO aprovado (Python 3 + OpenSSL).
Nunca envie a chave privada ao GitHub. O operador revisa o texto e confirma antes de assinar."""
import argparse, subprocess, pathlib, re, json, sys, os, tempfile
HOME=pathlib.Path.home()/'.apu-fitotoxicidade'
KEY=HOME/'signing-private.pem'
PUB=HOME/'signing-public.pem'
MARKER=r'static const char PHYTO_PUBLIC_KEY30\[\]=R"PHYTO_KEY\(.*?\)PHYTO_KEY";'
def run(*args, **kwargs):
    subprocess.run(['openssl',*args],check=True,**kwargs)
def init():
    HOME.mkdir(mode=0o700,exist_ok=True)
    if KEY.exists(): raise SystemExit('Chave ja existe; nao substitua a chave em uso.')
    # OpenSSL interativo: a senha nao e gravada no script nem no historico.
    run('genpkey','-algorithm','EC','-pkeyopt','ec_paramgen_curve:P-256','-aes-256-cbc','-out',str(KEY))
    if os.name!='nt': KEY.chmod(0o600)
    run('pkey','-in',str(KEY),'-pubout','-out',str(PUB))
    print('Chave criada em pasta privada. Guarde backup criptografado fora do repositorio.')
def configure(src,dest):
    key=PUB.read_text()
    if not key.startswith('-----BEGIN PUBLIC KEY-----') or ')PHYTO_KEY' in key:raise SystemExit('Chave publica invalida.')
    s=src.read_text(encoding='utf8')
    if len(re.findall(MARKER,s,re.S))!=1:raise SystemExit('Marcador de chave nao localizado.')
    s=re.sub(MARKER,lambda _: 'static const char PHYTO_PUBLIC_KEY30[]=R"PHYTO_KEY('+key+')PHYTO_KEY";',s,flags=re.S)
    if dest.exists(): raise SystemExit('Arquivo de destino ja existe; escolha novo destino.')
    dest.write_text(s,encoding='utf8');print('Sketch configurado. Confira o nome da pasta no Arduino IDE.')
def sign(src,dest):
    data=json.loads(src.read_text(encoding='utf8'))
    if type(data['version']) is not int or not 6<=data['version']<=999999999:raise SystemExit('Versao invalida.')
    rules=data['rules'];assert 1<=len(rules)<=24
    body=f"APUFIT1|{data['version']}\n"
    review=data.get('technical_review',{})
    if review.get('status')!='approved' or not review.get('reviewer') or not review.get('date'):raise SystemExit('Revisao tecnica formal pendente.')
    ids=set()
    for r in rules:
        if type(r['topic']) is not int or not 0<=r['topic']<=5:raise SystemExit('Tema invalido.')
        if not r.get('reference') or not r.get('scope') or not r.get('id') or r['id'] in ids:raise SystemExit('Referencia, escopo e ID unico obrigatorios.')
        ids.add(r['id'])
        vals=[r['source'],r['a'],r['b']]
        for val,n in zip(vals,[19,26,26]):
            if not 1<=len(val)<=n or any(not 32<=ord(c)<=126 or c in '|<>' for c in val):raise SystemExit('Linha invalida ou muito longa.')
        body+=f"{r['topic']}|"+'|'.join(vals)+'\n'
    payload=body.encode('ascii')
    if len(payload)>3072:raise SystemExit('Pacote ultrapassa limite do ESP32.')
    print(body)
    if input('Confirma que as regras foram revisadas e nao prescrevem aplicacao? Digite APROVADO: ')!='APROVADO':raise SystemExit('Cancelado.')
    with tempfile.TemporaryDirectory() as t:
        f=pathlib.Path(t)/'body';sig=pathlib.Path(t)/'sig';f.write_bytes(payload)
        run('dgst','-sha256','-sign',str(KEY),'-out',str(sig),str(f))
        run('dgst','-sha256','-verify',str(PUB),'-signature',str(sig),str(f))
        assert 0<len(sig.read_bytes())<=80
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_bytes(sig.read_bytes().hex().encode()+b'\n'+payload)
    print('Pacote assinado. Publique apenas o .apu e a referencia revisada, nunca a chave privada.')
def main():
    p=argparse.ArgumentParser();sp=p.add_subparsers(dest='cmd',required=True);sp.add_parser('init')
    c=sp.add_parser('configure');c.add_argument('sketch',type=pathlib.Path);c.add_argument('output',type=pathlib.Path)
    s=sp.add_parser('sign');s.add_argument('draft',type=pathlib.Path);s.add_argument('output',type=pathlib.Path)
    a=p.parse_args()
    if a.cmd=='init':init()
    elif a.cmd=='configure':configure(a.sketch,a.output)
    else:sign(a.draft,a.output)
if __name__=='__main__':main()
