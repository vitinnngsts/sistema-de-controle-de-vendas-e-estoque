from flask import Flask
from models import db
import os


app = Flask(__name__)

basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'supermercado.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)


from routes.produtos import produtos_bp

app.register_blueprint(produtos_bp)


with app.app_context():
    db.create_all()


if __name__ == '__main__':
    app.run(debug=True)
