# feature: REALIZAR PEDIDO + SOLICITAR PAGAMENTO
*ator principal: Cliente (app/web/totem) ou atendente (balcão)
*ator secundário: gateway de pagamento (mock)

## as Pré condições
- Usuário autenticado (token JWT válido) com perfil permitido.
- unidade existente e ativa.
- produtos presentes no cardápio da unidade.

## Fluxo principal
1- O ator envia o pedido com canalPedido, unidade, itens, forma de pagamento.
2- o sistema valida os dados (campos obrigatórios, canal válido, quantidade > 0).
3- O sistema confere se a unidade e os produtos existem.
4- O sistema confere o estoque da unidade para cada item.
5- O sistema calcula o valor total e grava o pedido com status.
_AGUARDANDO_PAGAMENTO.
6- O sistema reserva o estqoue (baixa) e registra o movimento.
7- O sistema solicita o pagamento ao gateway mock e registra a tentativa.
8- O gateway aprova: pagamento APROVADO, então pedido vai ser PAGO e pontos de fidelidade são creditados (se houver consenso)
9- O sistema registra a ação na auditoria e devolve a resposta ao cliente.

## Fluxos alternativos / exceções 
- campo obrigatório ausente ou canalPedido inválido: erro 400/422.
-Unidade ou produto inexistente: erro 404.
-estoque insuficiente: erro 409 e o pedido não é criado.
-pagamento recusado: pedido PAGAMENTO_RECUSADO, estoque, estoque devolvido e mensagem coerente ao cliente.
-falha ou timeout do gateway: pagamento marcado como ERRO, cliente pode tentar novamente.
-repetição da mesma requisição (mesma idempotency_key): devolve o resultado anterior, sem cobrar duas vezes.
- sem token: 401. perfil sem permissão: 403.

#Pós-condições
-pedido gravado com canalPedido, os itens e status coerenetes.
- estoque atualizado.
-pagamento registrado com status e payload do gateway.
-ação registrada em auditoria_log.

## Regras de negócio
-Canalpedido é obrigatório e restrito ao enum (APP, TOTEM, BALCAO, PICKUP, WEB).
-O item guarda o preço unitário da época da compra.
-estoque é controlado por unidade.
-pagamento é idempotente (idempotency_key única).
-pontos só são creditados com consentimento registrado.