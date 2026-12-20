# APU PREDICT — feed autenticado de fitotoxicidade

## Pacote ativo
- V9 — 24 mensagens informativas de uso pessoal. Publicado em 20/12/2026.
- `data/fitotoxicidade.apu`: assinatura ECDSA P-256 / SHA-256 e corpo APUFIT1.
- `data/chave_publica.pem`: mesma chave pública já incorporada ao INO; não houve rotação.
- A consulta do ESP32 é feita a cada 24 h após consulta bem-sucedida e o dispositivo conserva a última base válida em LittleFS. Recebimento físico não foi verificado.
- Verificação independente da assinatura V9 com a chave pública do INO: sucesso.

## Escopo da autorização
O proprietário autorizou expressamente a V9 nos mesmos parâmetros da V8, exclusivamente para lembretes de observação e consultas cadastrais. Não houve revisão agronômica profissional; não é receituário, diagnóstico, recomendação de produto, dose, mistura ou autorização de pulverização.
O assinador permite `personal_informational` somente para as listas exatas V8 e V9, fixadas por hashes completos, incluindo IDs, temas, fontes, textos, referências e escopos. Qualquer outra versão ou alteração nessa modalidade é recusada. Para orientações técnicas, permanece a revisão profissional real, com responsável, data e status aprovado. Não declarar uma revisão inexistente.

## Privacidade e atualizações
A biblioteca completa e os scripts de seleção foram transferidos para um repositório separado privado do proprietário. Foram retirados da árvore atual deste repositório, mas commits públicos antigos podem preservar cópias. Este repositório precisa permanecer público porque o firmware consulta a URL sem autenticação; o feed e os metadados necessários à assinatura das suas 24 mensagens são públicos. Não inserir dados pessoais, coordenadas privadas, segredos ou detalhes de talhões.
O cofre GitHub Actions preserva a chave privada. Nunca publicar ou substituir o segredo. O workflow manual assina e verifica, sem publicar automaticamente; após verificação independente, a publicação do feed é separada.
