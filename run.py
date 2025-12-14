import os
from app import create_app, db
from app.models import User, Product, Supplier, StockTransaction, WarehouseLocation
from flask_migrate import Migrate

app = create_app(os.getenv('FLASK_CONFIG') or 'default')
migrate = Migrate(app, db)

@app.shell_context_processor
def make_shell_context():
    return dict(db=db, User=User, Product=Product, Supplier=Supplier,
                StockTransaction=StockTransaction, WarehouseLocation=WarehouseLocation)

@app.cli.command()
def seed():
    """Seed the database with initial data."""
    from app.seed import seed_data
    seed_data()

if __name__ == '__main__':
    app.run()
