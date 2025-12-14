from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from . import admin
from .. import db
from ..models import User, Role, Permission
from ..api.decorators import permission_required, admin_required
from .forms import EditUserForm

@admin.before_app_request
def before_request():
    if not current_user.is_authenticated and \
            request.endpoint and \
            request.blueprint == 'admin' and \
            not current_user.is_administrator():
        return redirect(url_for('auth.login'))

@admin.route('/')
@login_required
@admin_required
def index():
    return render_template('admin/index.html')

@admin.route('/users')
@login_required
@admin_required
def users():
    page = request.args.get('page', 1, type=int)
    pagination = User.query.order_by(User.username).paginate(page=page, per_page=10, error_out=False)
    users = pagination.items
    return render_template('admin/users.html', users=users, pagination=pagination)

@admin.route('/users/edit/<int:id>', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_user(id):
    user = User.query.get_or_404(id)
    form = EditUserForm(user=user)
    if form.validate_on_submit():
        user.email = form.email.data
        user.username = form.username.data
        user.role = Role.query.get(form.role.data)
        db.session.add(user)
        db.session.commit()
        flash('The user has been updated.')
        return redirect(url_for('admin.users'))
    form.email.data = user.email
    form.username.data = user.username
    form.role.data = user.role_id
    return render_template('admin/edit_user.html', form=form, user=user)

@admin.route('/users/delete/<int:id>', methods=['POST'])
@login_required
@admin_required
def delete_user(id):
    user = User.query.get_or_404(id)
    if user.id == current_user.id:
        flash('You cannot delete your own account.')
    else:
        db.session.delete(user)
        db.session.commit()
        flash('The user has been deleted.')
    return redirect(url_for('admin.users'))