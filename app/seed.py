from app import db
from app.models import Role, User, Product, Supplier, WarehouseLocation, Permission, Order, OrderItem
from werkzeug.security import generate_password_hash
from datetime import datetime

def seed_data():
    """Seeds the database with initial data."""
    db.drop_all()
    db.create_all()

    # Create roles and assign permissions
    Role.insert_roles()

    # Create users
    admin_role = Role.query.filter_by(name='Admin').first()
    staff_role = Role.query.filter_by(name='Staff').first()

    admin_user = User(
        email='admin@gmail.com',
        username='admin',
        password_hash=generate_password_hash('adminpass'),
        role=admin_role
    )
    staff_user = User(
        email='staff@example.com',
        username='staff',
        password_hash=generate_password_hash('staff'),
        role=staff_role
    )
    db.session.add_all([admin_user, staff_user])
    db.session.commit()

    # Create suppliers
    supplier1 = Supplier(name='Supplier A', contact_person='John Doe', phone='123-456-7890', email='supplier.a@example.com')
    supplier2 = Supplier(name='Supplier B', contact_person='Jane Smith', phone='098-765-4321', email='supplier.b@example.com')
    db.session.add_all([supplier1, supplier2])
    db.session.commit()

    # Create warehouse locations
    location1 = WarehouseLocation(row='A', rack='1', bin='1')
    location2 = WarehouseLocation(row='B', rack='2', bin='2')
    db.session.add_all([location1, location2])
    db.session.commit()

    # Create products
    product1 = Product(
        name='Product 1',
        category='Category 1',
        quantity=100,
        sku='P1-001',
        storage_location=location1,
        supplier=supplier1,
        low_stock_threshold=20
    )
    product2 = Product(
        name='Product 2',
        category='Category 2',
        quantity=50,
        sku='P2-002',
        storage_location=location2,
        supplier=supplier2,
        low_stock_threshold=15
    )
    db.session.add_all([product1, product2])
    db.session.commit()

    # Create sample orders
    order1 = Order(
        order_number='ORD-001',
        customer_name='Customer One',
        customer_email='customer1@example.com',
        order_date=datetime.utcnow(),
        status='Pending',
        user=admin_user
    )
    order2 = Order(
        order_number='ORD-002',
        customer_name='Customer Two',
        customer_email='customer2@example.com',
        order_date=datetime.utcnow(),
        status='Processed',
        user=staff_user
    )
    db.session.add_all([order1, order2])
    db.session.commit()

    # Create sample order items
    order_item1 = OrderItem(order=order1, product=product1, quantity=10, price=10.50)
    order_item2 = OrderItem(order=order1, product=product2, quantity=5, price=20.00)
    order_item3 = OrderItem(order=order2, product=product1, quantity=20, price=10.50)
    db.session.add_all([order_item1, order_item2, order_item3])
    db.session.commit()

    print('Database seeded!')

if __name__ == '__main__':
    from app import create_app
    app = create_app('development')
    with app.app_context():
        seed_data()
