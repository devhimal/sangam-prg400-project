from flask import render_template, redirect, url_for, flash, request, session, jsonify
from flask_login import login_required, current_user
from . import main
from .. import db
from ..models import Product, Supplier, StockTransaction, WarehouseLocation, Permission, Order, OrderItem
from .forms import ProductForm, SupplierForm, StockTransactionForm, OrderForm
from ..api.decorators import permission_required
import requests
import os

@main.route('/')
@login_required
@permission_required(Permission.VIEW_DASHBOARD)
def index():
    total_products = Product.query.count()
    low_stock_products = Product.query.filter(Product.quantity <= Product.low_stock_threshold).count()
    recent_transactions = StockTransaction.query.order_by(StockTransaction.timestamp.desc()).limit(5).all()
    recent_orders = Order.query.order_by(Order.order_date.desc()).limit(5).all() # New
    return render_template('index.html', total_products=total_products,
                           low_stock_products=low_stock_products,
                           recent_transactions=recent_transactions,
                           recent_orders=recent_orders) # New

@main.route('/products')
@login_required
@permission_required(Permission.MANAGE_PRODUCTS)
def products():
    page = request.args.get('page', 1, type=int)
    pagination = Product.query.paginate(page=page, per_page=10, error_out=False)
    products = pagination.items
    return render_template('products.html', products=products, pagination=pagination)

@main.route('/add_product', methods=['GET', 'POST'])
@login_required
@permission_required(Permission.MANAGE_PRODUCTS)
def add_product():
    form = ProductForm()
    if form.validate_on_submit():
        product = Product(
            name=form.name.data,
            category=form.category.data,
            quantity=form.quantity.data,
            sku=form.sku.data,
            storage_location_id=form.storage_location.data.id,
            supplier_id=form.supplier.data.id,
            expiry_date=form.expiry_date.data,
            low_stock_threshold=form.low_stock_threshold.data
        )
        db.session.add(product)
        db.session.commit()
        flash('Product added successfully.')
        return redirect(url_for('main.products'))
    return render_template('add_product.html', form=form)

@main.route('/edit_product/<int:id>', methods=['GET', 'POST'])
@login_required
@permission_required(Permission.MANAGE_PRODUCTS)
def edit_product(id):
    product = Product.query.get_or_404(id)
    form = ProductForm(obj=product)
    if form.validate_on_submit():
        product.name = form.name.data
        product.category = form.category.data
        product.quantity = form.quantity.data
        product.sku = form.sku.data
        product.storage_location_id = form.storage_location.data.id
        product.supplier_id = form.supplier.data.id
        product.expiry_date = form.expiry_date.data
        product.low_stock_threshold = form.low_stock_threshold.data
        db.session.commit()
        flash('Product updated successfully.')
        return redirect(url_for('main.products'))
    return render_template('edit_product.html', form=form, product=product)

@main.route('/delete_product/<int:id>', methods=['POST'])
@login_required
@permission_required(Permission.MANAGE_PRODUCTS)
def delete_product(id):
    product = Product.query.get_or_404(id)
    db.session.delete(product)
    db.session.commit()
    flash('Product deleted successfully.')
    return redirect(url_for('main.products'))

@main.route('/suppliers')
@login_required
@permission_required(Permission.MANAGE_SUPPLIERS)
def suppliers():
    page = request.args.get('page', 1, type=int)
    pagination = Supplier.query.paginate(page=page, per_page=10, error_out=False)
    suppliers = pagination.items
    return render_template('suppliers.html', suppliers=suppliers, pagination=pagination)

@main.route('/add_supplier', methods=['GET', 'POST'])
@login_required
@permission_required(Permission.MANAGE_SUPPLIERS)
def add_supplier():
    form = SupplierForm()
    if form.validate_on_submit():
        supplier = Supplier(
            name=form.name.data,
            contact_person=form.contact_person.data,
            phone=form.phone.data,
            email=form.email.data
        )
        db.session.add(supplier)
        db.session.commit()
        flash('Supplier added successfully.')
        return redirect(url_for('main.suppliers'))
    return render_template('add_supplier.html', form=form)

@main.route('/edit_supplier/<int:id>', methods=['GET', 'POST'])
@login_required
@permission_required(Permission.MANAGE_SUPPLIERS)
def edit_supplier(id):
    supplier = Supplier.query.get_or_404(id)
    form = SupplierForm(obj=supplier)
    if form.validate_on_submit():
        supplier.name = form.name.data
        supplier.contact_person = form.contact_person.data
        supplier.phone = form.phone.data
        supplier.email = form.email.data
        db.session.commit()
        flash('Supplier updated successfully.')
        return redirect(url_for('main.suppliers'))
    return render_template('edit_supplier.html', form=form, supplier=supplier)

@main.route('/delete_supplier/<int:id>', methods=['POST'])
@login_required
@permission_required(Permission.MANAGE_SUPPLIERS)
def delete_supplier(id):
    supplier = Supplier.query.get_or_404(id)
    db.session.delete(supplier)
    db.session.commit()
    flash('Supplier deleted successfully.')
    return redirect(url_for('main.suppliers'))

@main.route('/stock_transactions')
@login_required
@permission_required(Permission.MANAGE_STOCK)
def stock_transactions():
    page = request.args.get('page', 1, type=int)
    pagination = StockTransaction.query.order_by(StockTransaction.timestamp.desc()).paginate(page=page, per_page=10, error_out=False)
    transactions = pagination.items
    return render_template('stock_transactions.html', transactions=transactions, pagination=pagination)

@main.route('/stock_in', methods=['GET', 'POST'])
@login_required
@permission_required(Permission.MANAGE_STOCK)
def stock_in():
    form = StockTransactionForm()
    if form.validate_on_submit():
        product = form.product.data
        product.quantity += form.quantity.data
        transaction = StockTransaction(
            product_id=product.id,
            user_id=current_user.id,
            type='in',
            quantity=form.quantity.data,
            notes=form.notes.data
        )
        db.session.add(transaction)
        db.session.commit()
        flash('Stock updated successfully.')
        return redirect(url_for('main.stock_transactions'))
    return render_template('stock_in.html', form=form)

@main.route('/stock_out', methods=['GET', 'POST'])
@login_required
@permission_required(Permission.MANAGE_STOCK)
def stock_out():
    form = StockTransactionForm()
    if form.validate_on_submit():
        product = form.product.data
        if product.quantity < form.quantity.data:
            flash('Not enough stock to perform this transaction.')
            return redirect(url_for('main.stock_out'))
        product.quantity -= form.quantity.data
        transaction = StockTransaction(
            product_id=product.id,
            user_id=current_user.id,
            type='out',
            quantity=form.quantity.data,
            notes=form.notes.data
        )
        db.session.add(transaction)
        db.session.commit()
        flash('Stock updated successfully.')
        return redirect(url_for('main.stock_transactions'))
    return render_template('stock_out.html', form=form)

@main.route('/orders')
@login_required
@permission_required(Permission.MANAGE_ORDERS)
def orders():
    page = request.args.get('page', 1, type=int)
    pagination = Order.query.order_by(Order.order_date.desc()).paginate(page=page, per_page=10, error_out=False)
    orders = pagination.items
    return render_template('orders/orders.html', orders=orders, pagination=pagination)

@main.route('/add_order', methods=['GET', 'POST'])
@login_required
@permission_required(Permission.MANAGE_ORDERS)
def add_order():
    form = OrderForm()
    if form.validate_on_submit():
        order = Order(
            order_number=form.order_number.data,
            customer_name=form.customer_name.data,
            customer_email=form.customer_email.data,
            status=form.status.data,
            user=current_user
        )
        db.session.add(order)
        db.session.flush() # To get order.id for order items

        for item_form in form.order_items.entries:
            product = item_form.product.data
            # Check if product exists and quantity is available
            if not product:
                flash('Invalid product selected for an order item.', 'danger')
                db.session.rollback()
                return redirect(url_for('main.add_order'))
            if product.quantity < item_form.quantity.data:
                flash(f'Not enough stock for {product.name}. Available: {product.quantity}, Requested: {item_form.quantity.data}', 'danger')
                db.session.rollback()
                return redirect(url_for('main.add_order'))

            order_item = OrderItem(
                order=order,
                product=product,
                quantity=item_form.quantity.data,
                price=item_form.price.data
            )
            db.session.add(order_item)
            # Deduct stock
            product.quantity -= item_form.quantity.data
            stock_transaction = StockTransaction(
                product=product,
                user=current_user,
                type='out',
                quantity=item_form.quantity.data,
                notes=f'Order {order.order_number}'
            )
            db.session.add(stock_transaction)

        db.session.commit()
        flash('Order added successfully.', 'success')
        return redirect(url_for('main.orders'))
    else:
        for field, errors in form.errors.items():
            for error in errors:
                flash(f"Error in {field}: {error}", 'danger')
    return render_template('orders/add_order.html', form=form)

@main.route('/edit_order/<int:id>', methods=['GET', 'POST'])
@login_required
@permission_required(Permission.MANAGE_ORDERS)
def edit_order(id):
    order = Order.query.get_or_404(id)
    form = OrderForm(obj=order)
    if form.validate_on_submit():
        order.order_number = form.order_number.data
        order.customer_name = form.customer_name.data
        order.customer_email = form.customer_email.data
        order.status = form.status.data
        # Handle order items update (more complex, requires careful logic for stock adjustments)
        # For simplicity, this example assumes items are re-added or existing ones updated.
        # A more robust solution would compare existing items with submitted items.
        db.session.commit()
        flash('Order updated successfully.')
        return redirect(url_for('main.orders'))
    return render_template('orders/edit_order.html', form=form, order=order)

@main.route('/view_order/<int:id>')
@login_required
@permission_required(Permission.MANAGE_ORDERS)
def view_order(id):
    order = Order.query.get_or_404(id)
    return render_template('orders/view_order.html', order=order)

@main.route('/process_order/<int:id>', methods=['POST'])
@login_required
@permission_required(Permission.MANAGE_ORDERS)
def process_order(id):
    order = Order.query.get_or_404(id)
    if order.status == 'Pending':
        # This is where you'd typically deduct stock for each item
        # For now, just update status
        order.status = 'Processed'
        db.session.commit()
        flash('Order processed successfully.')
    else:
        flash('Order cannot be processed from its current status.')
    return redirect(url_for('main.view_order', id=order.id))

@main.route('/delete_order/<int:id>', methods=['POST'])
@login_required
@permission_required(Permission.MANAGE_ORDERS)
def delete_order(id):
    order = Order.query.get_or_404(id)
    db.session.delete(order)
    db.session.commit()
    flash('Order deleted successfully.')
    return redirect(url_for('main.orders'))

@main.route('/search')
@login_required
def search():
    query = request.args.get('q', '')
    if not query:
        return jsonify([])
    products = Product.query.filter(Product.name.ilike(f'%{query}%')).all()
    return jsonify([{'id': p.id, 'name': p.name} for p in products])

@main.route('/generate_barcode/<int:id>')
@login_required
@permission_required(Permission.MANAGE_PRODUCTS)
def generate_barcode(id):
    product = Product.query.get_or_404(id)
    if not product.barcode:
        # Using a simple barcode generation API
        # In a real application, you would use a more robust service
        # and handle potential errors.
        api_key = os.environ.get('BARCODE_API_KEY')
        if not api_key:
            flash('Barcode API key not configured.')
            return redirect(url_for('main.products'))

        url = f"https://api.barcode-generator.com/v1/barcode?value={product.sku}&apikey={api_key}"
        try:
            response = requests.get(url)
            response.raise_for_status()
            product.barcode = response.url
            db.session.commit()
            flash('Barcode generated successfully.')
        except requests.exceptions.RequestException as e:
            flash(f'Error generating barcode: {e}')

    return redirect(url_for('main.products'))
