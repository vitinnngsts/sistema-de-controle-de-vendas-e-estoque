from flask import Blueprint, render_template, request, redirect
from sqlalchemy import func
from datetime import datetime, timedelta

from models import db, Produto, Venda

produtos_bp = Blueprint('produtos', __name__)

@produtos_bp.route('/')
def dashboard():

    q = request.args.get('q','')

    if q:
        produtos = Produto.query.filter(Produto.nome.like('%'+q+'%')).all()
    else:
        produtos = Produto.query.all()

    total_produtos = Produto.query.count()
    total_vendas = Venda.query.count()
    faturamento_total = db.session.query(func.sum(Venda.total)).scalar() or 0

    # HOJE EM UTC

    hoje_utc = datetime.utcnow().date()
    inicio_hoje = datetime.combine(hoje_utc, datetime.min.time())
    fim_hoje = inicio_hoje + timedelta(days=1)

    faturamento_hoje = db.session.query(func.sum(Venda.total)) \
                           .filter(Venda.data >= inicio_hoje) \
                           .filter(Venda.data < fim_hoje) \
                           .scalar() or 0

    # GRÁFICO - ÚLTIMOS 7 DIAS (UTC)

    dias = []
    valores = []

    for i in range(6, -1, -1):
        dia = hoje_utc - timedelta(days=i)
        inicio = datetime.combine(dia, datetime.min.time())
        fim = inicio + timedelta(days=1)

        total_dia = db.session.query(func.sum(Venda.total)) \
                        .filter(Venda.data >= inicio) \
                        .filter(Venda.data < fim) \
                        .scalar() or 0

        dias.append(dia.strftime('%d/%m'))
        valores.append(float(total_dia))

    return render_template(
        'produtos.html',
        produtos=produtos,
        total_produtos=total_produtos,
        total_vendas=total_vendas,
        faturamento_total=faturamento_total,
        faturamento_hoje=faturamento_hoje,
        grafico_dias=dias,
        grafico_valores=valores,
        q=q
    )

@produtos_bp.route('/novo_produto',methods=['POST'])
def novo_produto():
    produto = Produto(
        nome = request.form['nome'],
        preco = request.form['preco'],
        estoque = request.form['estoque'],
    )

    db.session.add(produto)
    db.session.commit()
    return redirect('/?toast=Produto cadastrado com sucesso')

@produtos_bp.route('/produtos/<int:id>/editar',methods=['GET','POST'])
def editar_produto(id):
    produto = Produto.query.get_or_404(id)

    if request.method == 'POST':
        produto.nome = request.form['nome']
        produto.preco = request.form['preco']
        produto.estoque = request.form['estoque']
        db.session.commit()
        return redirect('/?toast=Produto atualizado com sucesso')

    return render_template('editar_produto.html', produto=produto)


@produtos_bp.route('/produtos/<int:id>/excluir', methods=['POST'])
def excluir_produto(id):
    produto = Produto.query.get_or_404(id)
    db.session.delete(produto)
    db.session.commit()
    return redirect('/?toast=Produto excluído com sucesso')


@produtos_bp.route('/nova_venda', methods=['GET', 'POST'])
def nova_venda():
    produtos = Produto.query.all()

    if request.method == 'POST':
        produto_id = int(request.form['produto_id'])
        quantidade = int(request.form['quantidade'])

        produto = Produto.query.get_or_404(produto_id)

        if produto.estoque < quantidade:
            return redirect('/?toast=Estoque insuficiente')

        venda = Venda(total=produto.preco * quantidade)
        db.session.add(venda)
        db.session.flush()

        produto.estoque -= quantidade
        db.session.commit()

        return redirect('/?toast=Venda registrada com sucesso')

    return render_template('nova_venda.html', produtos=produtos)