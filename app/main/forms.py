from flask_wtf import FlaskForm
from wtforms import StringField, IntegerField, SubmitField, SelectField, DateField, TextAreaField, FloatField, FieldList, FormField
from wtforms.validators import DataRequired, Length, NumberRange, Optional, Email
from wtforms_sqlalchemy.fields import QuerySelectField
from ..models import Supplier, WarehouseLocation, Product, Role, Order

def get_suppliers():
    return Supplier.query.all()

def get_locations():
    return WarehouseLocation.query.all()

def get_products():
    return Product.query.all()

def get_roles():
    return Role.query.all()

def get_orders():
    return Order.query.all()

class ProductForm(FlaskForm):
    name = StringField('Product Name', validators=[DataRequired(), Length(max=128)])
    category = StringField('Category', validators=[Length(max=64)])
    quantity = IntegerField('Quantity', validators=[DataRequired(), NumberRange(min=0)])
    sku = StringField('SKU', validators=[DataRequired(), Length(max=64)])
    storage_location = QuerySelectField('Storage Location', query_factory=get_locations, get_label='__repr__', allow_blank=False)
    supplier = QuerySelectField('Supplier', query_factory=get_suppliers, get_label='name', allow_blank=False)
    expiry_date = DateField('Expiry Date', format='%Y-%m-%d', validators=[Optional()])
    low_stock_threshold = IntegerField('Low Stock Threshold', default=10, validators=[NumberRange(min=0)])
    submit = SubmitField('Submit')

class SupplierForm(FlaskForm):
    name = StringField('Supplier Name', validators=[DataRequired(), Length(max=128)])
    contact_person = StringField('Contact Person', validators=[Length(max=128)])
    phone = StringField('Phone', validators=[Length(max=20)])
    email = StringField('Email', validators=[Length(max=120)])
    submit = SubmitField('Submit')

class StockTransactionForm(FlaskForm):
    product = QuerySelectField('Product', query_factory=get_products, get_label='name', allow_blank=False)
    quantity = IntegerField('Quantity', validators=[DataRequired(), NumberRange(min=1)])
    notes = TextAreaField('Notes')
    submit = SubmitField('Submit')

class OrderItemForm(FlaskForm):
    class Meta:
        csrf = False # Disable CSRF for dynamically added order items
    product = QuerySelectField('Product', query_factory=get_products, get_label='name', allow_blank=False)
    quantity = IntegerField('Quantity', validators=[DataRequired(), NumberRange(min=1)])
    price = FloatField('Price', validators=[DataRequired(), NumberRange(min=0)])

class OrderForm(FlaskForm):
    order_number = StringField('Order Number', validators=[DataRequired(), Length(max=64)])
    customer_name = StringField('Customer Name', validators=[DataRequired(), Length(max=128)])
    customer_email = StringField('Customer Email', validators=[Email(), Optional()])
    status = SelectField('Status', choices=[('Pending', 'Pending'), ('Processed', 'Processed'), ('Shipped', 'Shipped'), ('Cancelled', 'Cancelled')])
    order_items = FieldList(FormField(OrderItemForm), min_entries=1)
    submit = SubmitField('Submit')
