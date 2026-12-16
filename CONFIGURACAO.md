# APU PREDICT — FITOTOXICIDADE

Base pública de conhecimento agronômico; não contém registros particulares de campo.
A REV30 inclui 44 regras locais e contexto climático incremental. Não diagnostica a causa
de sintomas nem autoriza aplicação. Não é modelo neural treinado.

## Como ativar o feed autenticado

1. Em um computador com Python 3 e OpenSSL, execute `python publicar_fito.py init`.
   Escolha senha forte para a chave privada criptografada. Ela fica FORA do repositório.
2. Configure o sketch REV30 entregue em privado:
   `python publicar_fito.py configure APU_PREDICT_1_0_REV30_FITOTOXICIDADE_32_TELAS.ino APU_PREDICT_1_0_REV30_FITO_CONFIGURADO.ino`.
   Grave a versão configurada pelo Arduino IDE após compilar.
3. Use `data/proposta_v6.json` como estrutura. Registre as fontes, escopo, identificadores,
   revisão técnica por profissional e data, e aumente a versão a cada atualização.
   Não assine uma proposta não revisada.
4. `python publicar_fito.py sign data/proposta_v6.json data/fitotoxicidade.apu`.
   O operador deve revisar e confirmar; a senha é pedida pelo OpenSSL.
5. Publique o arquivo `data/fitotoxicidade.apu` e a proposta revisada no ramo main.
   O ESP32 compara a versão, verifica HTTPS e assinatura ECDSA P-256/SHA-256 e só ativa
   pacote novo após gravar a cópia local. Consulta diária, nova tentativa em 15 minutos.
   O GitHub não pesquisa nem aprova artigos por conta própria: curadoria técnica é pré-requisito.

## Privacidade e limites

Nunca publique chave privada, senha, arquivos de firmware com coordenadas ou registros de talhão.
O feed contém apenas dados agronômicos genéricos. Máximo 24 regras remotas, 3072 bytes de corpo.
As 44 regras locais não podem ser removidas pelo feed. A base recebida é um conjunto completo
das regras adicionais (mesmas regras anteriores devem permanecer no pacote sucessor).
Se a verificação falhar, a base anterior permanece. Sem chave configurada, a base local funciona.
A coleta NASA POWER e INMET é independente; dados climáticos não comprovam fitotoxicidade.
