# APU PREDICT — FITOTOXICIDADE: assinatura digital ativada

A base científica embarcada contém 44 orientações para investigação. O pacote
inicial remoto v6 reproduz uma orientação que já existe na base local.
Não é diagnóstico, recomendação de mistura, dose ou autorização para pulverizar.

## Status da ativação

- Chave de assinatura ECDSA P-256 protegida no cofre GitHub Actions, como segredo.
- Chave pública: `data/chave_publica.pem`.
- Pacote autenticado: `data/fitotoxicidade.apu`.
- O INO privado atualizado inclui a chave pública. Após compilar e gravar,
  o ESP32 consulta o arquivo uma vez ao dia e conserva a última versão válida.
- Workflow de assinatura somente leitura e acionamento manual, sem permissão de
  alterar o repositório. A publicação do resultado é uma etapa separada.
- A coleta de novos estudos e sua validação agronômica não é automática.

## Atualizar conhecimento

1. Preparar uma versão superior à atual em `data/pacote_aprovado.json`.
   Usar até 24 regras adicionais. Incluir fonte, referência e escopo.
   A revisão técnica por profissional é obrigatória: preencher data, revisor
   e status `approved`. Não declarar revisão que não ocorreu.
2. Executar o workflow **FITOTOXICIDADE - assinar e verificar** no ramo main.
3. Verificar o resultado e publicar apenas a chave pública e o pacote assinado
   (dois resultados públicos do workflow). Essa etapa exige acesso autorizado
   de escrita ao repositório e pode ser feita pela interface ou por assistente.
4. O ESP32 verifica assinatura e versão antes de salvar em LittleFS. Falha
   de rede, chave diferente ou conteúdo inválido preservam a base anterior.

Os scripts antigos de geração local não são necessários para a chave atual.
Não substitua o segredo de assinatura ou gere outra chave sem reconfigurar o firmware.
Nunca publique chave privada, escalar privado, senha, token, firmware com coordenadas
ou dados particulares de campo. Restrinja o acesso de escrita ao repositório.

## Exceção estritamente informativa de uso pessoal — V8

O proprietário autorizou a V8 de uso pessoal exclusivamente para observações de
campo e consultas cadastrais, sem revisão agronômica profissional. 
O status é `personal_informational`, não `approved`.
O assinador fixa o hash de todas as regras V8, incl. textos, tema, fontes,
referências e escopo, e recusa qualquer alteração/versionamento nessa modalidade.
A exigência de revisão profissional permanece para novas orientações técnicas.
Não há prescrição, diagnóstico, dose, mistura ou autorização de pulverização.
A assinatura digital ECDSA e a verificação no ESP32 permanecem intactas.
A base publicada no GitHub é pública; não inserir dados privados de talhão.
A proposta permanece em `data/proposta_v8_fontes_publicas.json`.
O arquivo de entrada `data/pacote_aprovado.json` contém o status real,
sem declaração de revisão profissional. A etapa de assinatura e a publicação
do feed assinado continuam manuais e separadas.
