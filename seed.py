from decimal import Decimal

from app.core.security import gerar_hash
from app.domain.enums import PerfilUsuario
from app.infrastructure import models
from app.infrastructure.database import Base, SessionLocal, engine

SENHA_TESTE = "Senha@123"


def rodar_seed():
    # Recria o banco do zero a cada execução (só para desenvolvimento)
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        u1 = models.Unidade(nome="Unidade Centro", cidade="São José dos Campos", endereco="Rua A, 100")
        u2 = models.Unidade(nome="Unidade Jacareí", cidade="Jacareí", endereco="Av. B, 200")
        db.add_all([u1, u2])
        db.flush()

        senha = gerar_hash(SENHA_TESTE)
        gerente = models.Usuario(nome="Gerente", email="gerente@rede.com", senha_hash=senha, perfil=PerfilUsuario.GERENTE)
        atendente = models.Usuario(nome="Atendente", email="atendente@rede.com", senha_hash=senha, perfil=PerfilUsuario.ATENDENTE, unidade_id=u1.id)
        cozinha = models.Usuario(nome="Cozinha", email="cozinha@rede.com", senha_hash=senha, perfil=PerfilUsuario.COZINHA, unidade_id=u1.id)
        cliente = models.Usuario(nome="Cliente Teste", email="cliente@rede.com", senha_hash=senha, perfil=PerfilUsuario.CLIENTE)
        db.add_all([gerente, atendente, cozinha, cliente])
        db.flush()

        db.add(models.Consentimento(usuario_id=cliente.id, finalidade="FIDELIDADE", aceito=True))

        produtos = [
            models.Produto(nome="X-Burger", descricao="Hambúrguer com queijo", preco_base=Decimal("25.90")),
            models.Produto(nome="Batata frita", descricao="Porção média", preco_base=Decimal("12.00")),
            models.Produto(nome="Refrigerante", descricao="Lata 350ml", preco_base=Decimal("7.50")),
            models.Produto(nome="Suco natural", descricao="Copo 400ml", preco_base=Decimal("9.00")),
        ]
        db.add_all(produtos)
        db.flush()

        for unidade in (u1, u2):
            for p in produtos:
                db.add(models.CardapioUnidade(unidade_id=unidade.id, produto_id=p.id, preco=p.preco_base))
                # Suco na Unidade Jacareí com estoque baixo, para testar o erro 409
                qtd = 2 if (unidade is u2 and p.nome == "Suco natural") else 50
                db.add(models.Estoque(unidade_id=unidade.id, produto_id=p.id, quantidade=qtd))

        db.commit()

        print("Seed concluído:")
        print(" unidades:", db.query(models.Unidade).count())
        print(" usuários:", db.query(models.Usuario).count())
        print(" produtos:", db.query(models.Produto).count())
        print(" estoques:", db.query(models.Estoque).count())
        print(f" senha de todos os usuários de teste: {SENHA_TESTE}")
    finally:
        db.close()


if __name__ == "__main__":
    rodar_seed()