from models import db, Produto, Venda, ItemVenda

def registrar_venda(produto_id: int, quantidade: int):
    produto = Produto.query.get(produto_id)

    if not produto:
        raise ValueError("Produto não encontrado")

    if produto.estoque < quantidade:
        raise ValueError("Estoque insuficiente")

    venda = Venda(total=produto.preco * quantidade)
    db.session.add(venda)
    db.session.flush()  # garante venda.id

    item = ItemVenda(
        venda_id=venda.id,
        produto_id=produto.id,
        quantidade=quantidade,
        preco_unitario=produto.preco
    )

    produto.estoque -= quantidade

    db.session.add(item)
    db.session.commit()

    return venda
