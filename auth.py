from functools import wraps
from flask import flash, redirect, url_for
from flask_login import current_user


def check_rights(action):
    """
    Декоратор для проверки прав пользователя на выполнение действий.

    Права доступа:
    - Администратор: все действия
    - Пользователь: только редактирование своих данных и просмотр своего профиля
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated:
                flash('Для доступа к этой странице необходимо пройти процедуру аутентификации.', 'warning')
                return redirect(url_for('login'))

            # Администратор имеет доступ ко всем действиям
            if current_user.is_admin():
                return f(*args, **kwargs)

            # Проверка прав для обычных пользователей
            if action == 'create_user':
                flash('У вас недостаточно прав для доступа к данной странице.', 'danger')
                return redirect(url_for('index'))

            elif action == 'delete_user':
                flash('У вас недостаточно прав для доступа к данной странице.', 'danger')
                return redirect(url_for('index'))

            elif action == 'edit_user':
                user_id = kwargs.get('user_id')
                if user_id != current_user.id:
                    flash('У вас недостаточно прав для доступа к данной странице.', 'danger')
                    return redirect(url_for('index'))
                return f(*args, **kwargs)

            elif action == 'view_user':
                user_id = kwargs.get('user_id')
                if user_id != current_user.id:
                    flash('У вас недостаточно прав для доступа к данной странице.', 'danger')
                    return redirect(url_for('index'))
                return f(*args, **kwargs)

            elif action == 'view_logs':
                return f(*args, **kwargs)

            elif action == 'view_stats':
                flash('У вас недостаточно прав для доступа к данной странице.', 'danger')
                return redirect(url_for('index'))

            flash('У вас недостаточно прав для доступа к данной странице.', 'danger')
            return redirect(url_for('index'))

        return decorated_function
    return decorator