from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from app import db, login_manager

class Permission:
    VIEW_DASHBOARD = 1
    MANAGE_PRODUCTS = 2
    MANAGE_SUPPLIERS = 4
    MANAGE_STOCK = 8
    MANAGE_ORDERS = 32 # New permission
    VIEW_REPORTS = 16
    ADMINISTER = 128

class Role(db.Model):
    __tablename__ = 'roles'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(64), unique=True)
    default = db.Column(db.Boolean, default=False, index=True)
    permissions = db.Column(db.Integer)
    users = db.relationship('User', backref='role', lazy='dynamic')

    def __init__(self, **kwargs):
        super(Role, self).__init__(**kwargs)
        if self.permissions is None:
            self.permissions = 0

    def add_permission(self, perm):
        if not self.has_permission(perm):
            self.permissions += perm

    def remove_permission(self, perm):
        if self.has_permission(perm):
            self.permissions -= perm

    def reset_permissions(self):
        self.permissions = 0

    def has_permission(self, perm):
        return self.permissions & perm == perm

    @staticmethod
    def insert_roles():
        roles = {
            'Staff': [Permission.VIEW_DASHBOARD, Permission.MANAGE_PRODUCTS, Permission.MANAGE_STOCK, Permission.VIEW_REPORTS, Permission.MANAGE_ORDERS],
            'Admin': [Permission.VIEW_DASHBOARD, Permission.MANAGE_PRODUCTS, Permission.MANAGE_SUPPLIERS, Permission.MANAGE_STOCK, Permission.VIEW_REPORTS, Permission.ADMINISTER, Permission.MANAGE_ORDERS]
        }
        default_role = 'Staff'
        for r in roles:
            role = Role.query.filter_by(name=r).first()
            if role is None:
                role = Role(name=r)
            role.reset_permissions()
            for perm in roles[r]:
                role.add_permission(perm)
            role.default = (role.name == default_role)
            db.session.add(role)
        db.session.commit()

    def __repr__(self):
        return '<Role %r>' % self.name

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), index=True, unique=True)
    username = db.Column(db.String(64), index=True, unique=True)
    password_hash = db.Column(db.String(128))
    role_id = db.Column(db.Integer, db.ForeignKey('roles.id'))
    stock_transactions = db.relationship('StockTransaction', backref='user', lazy='dynamic')
    orders = db.relationship('Order', backref='user', lazy='dynamic') # New relationship

    def __init__(self, **kwargs):
        super(User, self).__init__(**kwargs)
        if self.role is None:
            self.role = Role.query.filter_by(default=True).first()

    @property
    def password(self):
        raise AttributeError('password is not a readable attribute')

    @password.setter
    def password(self, password):
        self.password_hash = generate_password_hash(password)

    def verify_password(self, password):
        return check_password_hash(self.password_hash, password)

    def can(self, perm):
        return self.role is not None and self.role.has_permission(perm)

    def is_administrator(self):
        return self.can(Permission.ADMINISTER)

    def __repr__(self):
        return '<User %r>' % self.username

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

class Product(db.Model):
    __tablename__ = 'products'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(128), nullable=False)
    category = db.Column(db.String(64))
    quantity = db.Column(db.Integer, default=0)
    sku = db.Column(db.String(64), unique=True, index=True)
    storage_location_id = db.Column(db.Integer, db.ForeignKey('warehouse_locations.id'))
    supplier_id = db.Column(db.Integer, db.ForeignKey('suppliers.id'))
    expiry_date = db.Column(db.DateTime)
    low_stock_threshold = db.Column(db.Integer, default=10)
    stock_transactions = db.relationship('StockTransaction', backref='product', lazy='dynamic')
    order_items = db.relationship('OrderItem', backref='product', lazy='dynamic') # New relationship
    barcode = db.Column(db.String(255))

    def __repr__(self):
        return f'<Product {self.name}>'

class Supplier(db.Model):
    __tablename__ = 'suppliers'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(128), nullable=False)
    contact_person = db.Column(db.String(128))
    phone = db.Column(db.String(20))
    email = db.Column(db.String(120))
    products = db.relationship('Product', backref='supplier', lazy='dynamic')

    def __repr__(self):
        return f'<Supplier {self.name}>'

class StockTransaction(db.Model):
    __tablename__ = 'stock_transactions'
    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'))
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    type = db.Column(db.String(10), nullable=False)  # 'in' or 'out'
    quantity = db.Column(db.Integer, nullable=False)
    timestamp = db.Column(db.DateTime, index=True, default=datetime.utcnow)
    notes = db.Column(db.Text)

    def __repr__(self):
        return f'<StockTransaction {self.type} {self.quantity} of product {self.product_id}>'

class WarehouseLocation(db.Model):
    __tablename__ = 'warehouse_locations'
    id = db.Column(db.Integer, primary_key=True)
    row = db.Column(db.String(10))
    rack = db.Column(db.String(10))
    bin = db.Column(db.String(10))
    products = db.relationship('Product', backref='storage_location', lazy='dynamic')

    def __repr__(self):
        return f'Location(Row: {self.row}, Rack: {self.rack}, Bin: {self.bin})'

class Order(db.Model):
    __tablename__ = 'orders'
    id = db.Column(db.Integer, primary_key=True)
    order_number = db.Column(db.String(64), unique=True, nullable=False)
    customer_name = db.Column(db.String(128), nullable=False)
    customer_email = db.Column(db.String(120))
    order_date = db.Column(db.DateTime, index=True, default=datetime.utcnow)
    status = db.Column(db.String(64), default='Pending') # Pending, Processed, Shipped, Cancelled
    user_id = db.Column(db.Integer, db.ForeignKey('users.id')) # User who created the order
    order_items = db.relationship('OrderItem', backref='order', lazy='dynamic', cascade='all, delete-orphan')

    def __repr__(self):
        return f'<Order {self.order_number}>'

class OrderItem(db.Model):
    __tablename__ = 'order_items'
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('orders.id'))
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'))
    quantity = db.Column(db.Integer, nullable=False)
    price = db.Column(db.Float, nullable=False) # Price at the time of order

    def __repr__(self):
        return f'<OrderItem Order:{self.order_id} Product:{self.product_id} Qty:{self.quantity}>'
