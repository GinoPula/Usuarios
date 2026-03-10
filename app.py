"""
Sistema de Gestión de Usuarios y Roles
Tecnologías: Python (Flask) + MySQL
Autor: Gino Pulache
"""

from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
from datetime import timedelta
import os

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'mysql+pymysql://root:password@localhost/user_management')
app.config['JWT_SECRET_KEY'] = os.getenv('JWT_SECRET', 'super-secret-key')
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=8)

db = SQLAlchemy(app)
bcrypt = Bcrypt(app)
jwt = JWTManager(app)

# ── MODELOS ──────────────────────────────────────────────

class Role(db.Model):
    __tablename__ = 'roles'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)
    description = db.Column(db.String(200))
    users = db.relationship('User', backref='role', lazy=True)

    def to_dict(self):
        return {'id': self.id, 'name': self.name, 'description': self.description}

class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    role_id = db.Column(db.Integer, db.ForeignKey('roles.id'), nullable=False)
    active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, server_default=db.func.now())

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'email': self.email,
            'role': self.role.name,
            'active': self.active,
            'created_at': str(self.created_at)
        }

# ── AUTENTICACIÓN ─────────────────────────────────────────

@app.route('/auth/login', methods=['POST'])
def login():
    data = request.get_json()
    user = User.query.filter_by(email=data.get('email')).first()
    if not user or not bcrypt.check_password_hash(user.password, data.get('password')):
        return jsonify({'error': 'Credenciales inválidas'}), 401
    if not user.active:
        return jsonify({'error': 'Usuario inactivo'}), 403
    token = create_access_token(identity={'id': user.id, 'role': user.role.name})
    return jsonify({'token': token, 'user': user.to_dict()})

# ── USUARIOS ──────────────────────────────────────────────

@app.route('/users', methods=['GET'])
@jwt_required()
def get_users():
    current = get_jwt_identity()
    if current['role'] not in ['admin']:
        return jsonify({'error': 'Acceso denegado'}), 403
    users = User.query.all()
    return jsonify([u.to_dict() for u in users])

@app.route('/users', methods=['POST'])
@jwt_required()
def create_user():
    current = get_jwt_identity()
    if current['role'] != 'admin':
        return jsonify({'error': 'Acceso denegado'}), 403
    data = request.get_json()
    hashed_pw = bcrypt.generate_password_hash(data['password']).decode('utf-8')
    user = User(
        name=data['name'],
        email=data['email'],
        password=hashed_pw,
        role_id=data['role_id']
    )
    db.session.add(user)
    db.session.commit()
    return jsonify(user.to_dict()), 201

@app.route('/users/<int:user_id>', methods=['PUT'])
@jwt_required()
def update_user(user_id):
    current = get_jwt_identity()
    if current['role'] != 'admin' and current['id'] != user_id:
        return jsonify({'error': 'Acceso denegado'}), 403
    user = User.query.get_or_404(user_id)
    data = request.get_json()
    if 'name' in data:
        user.name = data['name']
    if 'active' in data and current['role'] == 'admin':
        user.active = data['active']
    if 'role_id' in data and current['role'] == 'admin':
        user.role_id = data['role_id']
    db.session.commit()
    return jsonify(user.to_dict())

@app.route('/users/<int:user_id>', methods=['DELETE'])
@jwt_required()
def delete_user(user_id):
    current = get_jwt_identity()
    if current['role'] != 'admin':
        return jsonify({'error': 'Acceso denegado'}), 403
    user = User.query.get_or_404(user_id)
    user.active = False  # Soft delete
    db.session.commit()
    return jsonify({'message': f'Usuario {user.name} desactivado'})

# ── ROLES ─────────────────────────────────────────────────

@app.route('/roles', methods=['GET'])
@jwt_required()
def get_roles():
    return jsonify([r.to_dict() for r in Role.query.all()])

@app.route('/roles', methods=['POST'])
@jwt_required()
def create_role():
    current = get_jwt_identity()
    if current['role'] != 'admin':
        return jsonify({'error': 'Acceso denegado'}), 403
    data = request.get_json()
    role = Role(name=data['name'], description=data.get('description', ''))
    db.session.add(role)
    db.session.commit()
    return jsonify(role.to_dict()), 201

# ── PERFIL ────────────────────────────────────────────────

@app.route('/profile', methods=['GET'])
@jwt_required()
def profile():
    current = get_jwt_identity()
    user = User.query.get(current['id'])
    return jsonify(user.to_dict())

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        # Seed roles por defecto
        if not Role.query.first():
            for r in [
                Role(name='admin', description='Administrador del sistema'),
                Role(name='docente', description='Docente o mentor'),
                Role(name='estudiante', description='Estudiante de la plataforma'),
            ]:
                db.session.add(r)
            db.session.commit()
            print("Roles creados: admin, docente, estudiante")
    app.run(debug=True, port=5000)
