from flask import Blueprint, request, jsonify, abort
from functools import wraps
from models import db, Produto, Venda, ItemVenda

api_bp = Blueprint('api', __name__, url_prefix='/api')


API_TOKEN = 'supermercado123'

def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('X-API-KEY')

        if token != API_TOKEN:
            abort(401)

        return f(*args, **kwargs)
    return decorated


@api_bp.route('/teste', methods=['GET'])
def teste():
    return jsonify({'msg': 'API OK'})


@api_bp.route('/vendas', methods=['POST'])
@token_required
def api_criar_venda():
    data = request.get_json()

    produto_id = data['produto_id']
    quantidade = data['quantidade']

    produto = Produto.query.get(produto_id)

    venda = Venda(total=produto.preco * quantidade)
    db.session.add(venda)
    db.session.flush()

    item = ItemVenda(
        venda_id=venda.id,
        produto_id=produto.id,
        quantidade=quantidade,
        preco_unitario=produto.preco
    )

    produto.estoque -= quantidade

    db.session.add(item)
    db.session.commit()

    return jsonify({'message': 'Venda criada com sucesso'}), 201


@api_bp.route('/vendas', methods=['GET'])
@token_required
def api_listar_vendas():
    vendas = Venda.query.all()

    return jsonify([
        {
            'id': v.id,
            'total': v.total
        } for v in vendas
    ])
