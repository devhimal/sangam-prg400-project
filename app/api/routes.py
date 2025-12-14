from flask import jsonify, request, g, url_for
from . import api
from .. import db
from ..models import User, Product, Supplier, StockTransaction
from .decorators import permission_required
from .errors import forbidden
from flask_login import login_user, logout_user
from werkzeug.security import generate_password_hash

# Using a simple token-based authentication for the API
# In a real application, consider using a more robust solution like JWT.
def generate_auth_token(user):
    # In a real app, this would be a securely generated token
    return f"token-for-user-{user.id}"

@api.before_request
def before_request():
    # For simplicity, we'll allow API access if the user is logged in via the web interface
    # or if a valid token is provided in the headers.
    token = request.headers.get('Authorization')
    if token:
        # In a real app, you would validate the token properly
        user_id = int(token.split('-')[-1])
        g.current_user = User.query.get(user_id)
    else:
        g.current_user = None


@api.route('/auth/register', methods=['POST'])
def register():
    data = request.get_json()
    if not data or not 'email' in data or not 'password' in data or not 'username' in data:
        return jsonify({'message': 'Must include username, email and password fields'}), 400
    if User.query.filter_by(email=data['email']).first():
        return jsonify({'message': 'Email already registered'}), 400
    if User.query.filter_by(username=data['username']).first():
        return jsonify({'message': 'Username already in use'}), 400

    user = User(
        email=data['email'],
        username=data['username'],
        password_hash=generate_password_hash(data['password'])
    )
    db.session.add(user)
    db.session.commit()
    return jsonify({'message': 'User registered successfully'}), 201

@api.route('/auth/login', methods=['POST'])
def login():
    data = request.get_json()
    if not data or not 'email' in data or not 'password' in data:
        return jsonify({'message': 'Must include email and password fields'}), 400

    user = User.query.filter_by(email=data['email']).first()
    if user and user.verify_password(data['password']):
        login_user(user) # This is for session-based login
        token = generate_auth_token(user)
        return jsonify({'token': token})

    return jsonify({'message': 'Invalid credentials'}), 401

@api.route('/auth/logout')
def logout():
    logout_user()
    return jsonify({'message': 'User logged out'})


@api.route('/products')
def get_products():
    products = Product.query.all()
    return jsonify([{'id': p.id, 'name': p.name, 'quantity': p.quantity, 'sku': p.sku} for p in products])

@api.route('/products/<int:id>')
def get_product(id):
    product = Product.query.get_or_404(id)
    return jsonify({'id': product.id, 'name': product.name, 'quantity': product.quantity, 'sku': product.sku})

@api.route('/products', methods=['POST'])
def new_product():
    data = request.get_json()
    if not data or not 'name' in data or not 'sku' in data:
        return jsonify({'message': 'Must include name and sku fields'}), 400
    product = Product(
        name=data['name'],
        category=data.get('category', ''),
        quantity=data.get('quantity', 0),
        sku=data['sku']
    )
    db.session.add(product)
    db.session.commit()
    return jsonify(product.to_json()), 201, \
           {'Location': url_for('api.get_product', id=product.id, _external=True)}

@api.route('/products/<int:id>', methods=['PUT'])
def edit_product(id):
    product = Product.query.get_or_404(id)
    data = request.get_json()
    product.name = data.get('name', product.name)
    product.category = data.get('category', product.category)
    product.quantity = data.get('quantity', product.quantity)
    product.sku = data.get('sku', product.sku)
    db.session.add(product)
    db.session.commit()
    return jsonify(product.to_json())

@api.route('/products/<int:id>', methods=['DELETE'])
def delete_product(id):
    product = Product.query.get_or_404(id)
    db.session.delete(product)
    db.session.commit()
    return jsonify({'message': 'Product deleted'})

@api.route('/stock/in', methods=['POST'])
def stock_in():
    data = request.get_json()
    if not data or not 'product_id' in data or not 'quantity' in data:
        return jsonify({'message': 'Must include product_id and quantity fields'}), 400
    product = Product.query.get_or_404(data['product_id'])
    product.quantity += data['quantity']
    transaction = StockTransaction(
        product_id=product.id,
        user_id=g.current_user.id if g.current_user else None,
        type='in',
        quantity=data['quantity']
    )
    db.session.add(transaction)
    db.session.commit()
    return jsonify({'message': 'Stock updated', 'new_quantity': product.quantity})

@api.route('/stock/out', methods=['POST'])
def stock_out():
    data = request.get_json()
    if not data or not 'product_id' in data or not 'quantity' in data:
        return jsonify({'message': 'Must include product_id and quantity fields'}), 400
    product = Product.query.get_or_404(data['product_id'])
    if product.quantity < data['quantity']:
        return jsonify({'message': 'Not enough stock'}), 400
    product.quantity -= data['quantity']
    transaction = StockTransaction(
        product_id=product.id,
        user_id=g.current_user.id if g.current_user else None,
        type='out',
        quantity=data['quantity']
    )
    db.session.add(transaction)
    db.session.commit()
    return jsonify({'message': 'Stock updated', 'new_quantity': product.quantity})

@api.route('/suppliers')
def get_suppliers():
    suppliers = Supplier.query.all()
    return jsonify([{'id': s.id, 'name': s.name, 'contact_person': s.contact_person, 'email': s.email} for s in suppliers])

Product.to_json = lambda self: {'id': self.id, 'name': self.name, 'quantity': self.quantity, 'sku': self.sku}
