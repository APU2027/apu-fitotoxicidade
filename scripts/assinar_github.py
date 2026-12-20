#!/usr/bin/env python3
"""Assina pacote revisado ou os conjuntos informativos pessoais V8/V9 explicitamente fixados."""
import hashlib
import json
import os
import pathlib
import re
import subprocess
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / 'data'
INPUT = DATA / 'pacote_aprovado.json'
PUBLIC = DATA / 'chave_publica.pem'
FEED = DATA / 'fitotoxicidade.apu'
ORDER = int('ffffffff00000000ffffffffffffffffbce6faada7179e84f3b9cac2fc632551', 16)
BOOTSTRAP = b'APUFIT1|6\n4|EMBRAPA DOC13|COMPARE PLANTAS DA AREA|REGISTRE AREA TESTEMUNHA\n'

def run(*args):
    subprocess.run(['openssl', *args], check=True, stdout=subprocess.DEVNULL)

def validate(doc):
    version = doc.get('version')
    if type(version) is not int or not 6 <= version <= 999999999:
        raise ValueError('Versao invalida')
    rules = doc.get('rules')
    if not isinstance(rules, list) or not 1 <= len(rules) <= 24:
        raise ValueError('Quantidade invalida')
    lines = [f'APUFIT1|{version}']
    seen = set()
    for rule in rules:
        topic = rule.get('topic')
        if type(topic) is not int or not 0 <= topic <= 5:
            raise ValueError('Tema invalido')
        ident = rule.get('id')
        if not ident or ident in seen or not rule.get('reference') or not rule.get('scope'):
            raise ValueError('ID, referencia e escopo obrigatorios')
        seen.add(ident)
        cols = [rule.get('source'),rule.get('a'),rule.get('b')]
        for col, limit in zip(cols, [19,26,26]):
            if not isinstance(col,str) or not 1 <= len(col) <= limit or any(not 32 <= ord(c) <= 126 or c in '|<>' for c in col):
                raise ValueError('Texto nao aceito pelo firmware')
        lines.append('|'.join([str(topic), *cols]))
    body = ('\n'.join(lines)+'\n').encode('ascii')
    if len(body)>3072:
        raise ValueError('Limite de corpo excedido')
    review = doc.get('technical_review',{})
    # Excecao unica: pacote de ativacao reproduz exatamente uma regra ja embarcada.
    if review.get('status') == 'bootstrap_existing':
        if body != BOOTSTRAP:
            raise ValueError('Pacote inicial nao corresponde ao conhecimento embarcado')
    elif review.get('status') == 'personal_informational':
        # Excecao estrita e transparente: somente os conjuntos V8/V9 autorizados.
        # Nao altera a exigencia de revisao profissional para outras regras/versoes.
        # O hash inclui IDs, temas, fontes, textos, referencias e escopo.
        packed = json.dumps(rules, sort_keys=True, ensure_ascii=True,
                            separators=(',', ':')).encode('ascii')
        allowed = {8: '09a8f9e306b51070188696773c75e1daf4c4b016e2f3e210a44288ba35d80f60',
                   9: 'e1552d6adb9c58984fba6b2e41e8db6382c2ad8cc173b7b2927a725cd45422a9'}
        if hashlib.sha256(packed).hexdigest() != allowed.get(version):
            raise ValueError('Uso pessoal limitado aos conjuntos informativos V8/V9 autorizados')
    elif review.get('status') != 'approved' or not review.get('reviewer') or not re.fullmatch(r'\d{4}-\d{2}-\d{2}',review.get('date','')):
        raise ValueError('Revisao tecnica obrigatoria antes de publicar')
    return version,body

def main():
    scalar = os.environ.pop('FITO_SIGNING_SCALAR','')
    if not re.fullmatch(r'[0-9a-fA-F]{64}',scalar) or not 0 < int(scalar,16) < ORDER:
        raise SystemExit('Chave do cofre ausente ou invalida')
    secret = bytes.fromhex(scalar)
    del scalar
    version,body=validate(json.loads(INPUT.read_text(encoding='utf8')))
    # SEC1 ECPrivateKey (RFC 5915): versao, escalar P-256, OID da curva nomeada.
    # OpenSSL deriva o ponto publico, assina e verifica. Nenhum segredo e impresso.
    der = bytes.fromhex('30310201010420') + secret + bytes.fromhex('a00a06082a8648ce3d030107')
    del secret
    with tempfile.TemporaryDirectory(prefix='fito-sign-') as temp:
        td=pathlib.Path(temp)
        key=td/'key.der'; pub=td/'pub.pem'; msg=td/'body'; sig=td/'signature'
        key.write_bytes(der); key.chmod(0o600); del der
        run('pkey','-inform','DER','-in',str(key),'-pubout','-out',str(pub))
        public = pub.read_bytes()
        if PUBLIC.exists() and PUBLIC.read_bytes()!=public:
            raise SystemExit('Chave publica diferente; rotacao exige reconfigurar firmware')
        if FEED.exists():
            prev_sig,prev_body=FEED.read_bytes().split(b'\n',1)
            (td/'prev.sig').write_bytes(bytes.fromhex(prev_sig.decode('ascii')))
            (td/'prev.body').write_bytes(prev_body)
            run('dgst','-sha256','-verify',str(pub),'-signature',str(td/'prev.sig'),str(td/'prev.body'))
            old_version=int(prev_body.split(b'\n',1)[0].split(b'|')[1])
            if version<old_version or (version==old_version and body!=prev_body):
                raise SystemExit('Versao nao crescente')
            if version==old_version:
                print('Pacote ja publicado e verificado. Nenhum commit necessario.')
                return
        msg.write_bytes(body)
        run('dgst','-sha256','-sign',str(key),'-keyform','DER','-out',str(sig),str(msg))
        run('dgst','-sha256','-verify',str(pub),'-signature',str(sig),str(msg))
        signature=sig.read_bytes()
        if not 1<=len(signature)<=80: raise SystemExit('Assinatura excede limite')
        PUBLIC.write_bytes(public)
        FEED.write_bytes(signature.hex().encode('ascii')+b'\n'+body)
        print(f'Pacote v{version} verificado; SHA256 da chave publica: {hashlib.sha256(public).hexdigest()}')

if __name__=='__main__':
    main()
