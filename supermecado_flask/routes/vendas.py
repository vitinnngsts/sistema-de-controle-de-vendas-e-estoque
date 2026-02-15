from flask import Blueprint, render_template, request, redirect
from flask_login import login_required
from models import Produto, Venda
from services.vendas_service import registrar_venda
from datetime import date
from sqlalchemy import func

vendas_bp = Blueprint('vendas', __name__)

@vendas_bp.route('/nova_venda', methods=['GET', 'POST'])
@login_required
def nova_venda():
    produtos = Produto.query.all()

    if request.method == 'POST':
        try:
            produto_id = int(request.form['produto_id'])
            quantidade = int(request.form['quantidade'])

            registrar_venda(produto_id, quantidade)
            return redirect('/')

        except ValueError as e:
            return str(e)

    return render_template('nova_venda.html', produtos=produtos)


@vendas_bp.route('/vendas')
def listar_vendas():
    vendas = Venda.query.all()
    return render_template('vendas.html', vendas=vendas)

@vendas_bp.route('/relatorio', methods=['GET'])
def relatorio_vendas():
    data_inicio = request.args.get('inicio')
    data_fim = request.args.get('fim')

    vendas = []
    total = 0

    if data_inicio and data_fim:
        vendas = Venda.query.filter(
            Venda.data.between(data_inicio, data_fim)
        ).all()

        total = db.session.query(func.sum(Venda.total)).filter(
            Venda.data.between(data_inicio, data_fim)
        ).scalar() or 0

    return render_template(
        'relatorio.html',
        vendas=vendas,
        total=total
    )