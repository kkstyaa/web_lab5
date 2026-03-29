from flask import Flask, render_template, request, redirect, url_for, flash
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from config import Config
from models import db, User, Role, VisitLog
from validators import validate_user_form, validate_password
from sqlalchemy.exc import IntegrityError
from auth import check_rights
from visit_logs import visit_logs_bp

app = Flask(__name__)
app.config.from_object(Config) #загрузка настроек


db.init_app(app) #подключение бд к приложению

app.register_blueprint(visit_logs_bp)
@app.before_request
def log_visit():
    if request.endpoint and 'static' not in request.endpoint:
        if request.endpoint != 'visit_logs.index':
            try:
                visit = VisitLog(
                    path=request.path,
                    user_id=current_user.id if current_user.is_authenticated else None
                )
                db.session.add(visit)
                db.session.commit()
            except Exception as e:
                db.session.rollback()
                pass

#настройка Flask-Login
login_manager = LoginManager()  # создаем менеджер входа
login_manager.init_app(app) # подключаем к приложению
login_manager.login_view = 'login' # куда перенаправлять, если не вошел
login_manager.login_message = 'Для доступа к этой странице необходимо пройти процедуру аутентификации.'
login_manager.login_message_category = 'warning'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))
#user_loader - Flask-Login вызывает эту функцию, чтобы получить пользователя по id из сессии

#главная страница(список пользователей)
@app.route('/')
def index():
    users = User.query.all()
    return render_template('index.html', users=users, title='Список пользователей')

#просмотр пользователя
@app.route('/users/<int:user_id>')
@check_rights('view_user')
def view_user(user_id):
    user = User.query.get_or_404(user_id) # найти пользователя или ошибка 404
    return render_template('view_user.html', user=user, title=f'Просмотр пользователя')

#создание пользователя
@app.route('/users/create', methods=['GET', 'POST'])
@check_rights('create_user')
def create_user():
    roles = Role.query.all()

    if request.method == 'POST':
        # собираем данные из формы
        form_data = {
            'login': request.form.get('login', '').strip(),
            'password': request.form.get('password', ''),
            'last_name': request.form.get('last_name', '').strip(),
            'first_name': request.form.get('first_name', '').strip(),
            'middle_name': request.form.get('middle_name', '').strip(),
            'role_id': request.form.get('role_id', '')
        }

        #валидация
        errors = validate_user_form(form_data, is_edit=False, require_password=True)

        if errors:
            return render_template('user_form.html',
                                   form_data=form_data,
                                   errors=errors,
                                   roles=roles,
                                   is_edit=False,
                                   title='Создание пользователя')

        #создание пользователя
        try:
            user = User(
                login=form_data['login'],
                last_name=form_data['last_name'] if form_data['last_name'] else None,
                first_name=form_data['first_name'],
                middle_name=form_data['middle_name'] if form_data['middle_name'] else None,
                role_id=int(form_data['role_id']) if form_data['role_id'] else None
            )
            user.set_password(form_data['password']) #хешируем пароль

            db.session.add(user) #добавляем в бд
            db.session.commit() #сохранение

            flash('Пользователь успешно создан!', 'success')
            return redirect(url_for('index'))

        except IntegrityError:
            db.session.rollback()
            flash('Ошибка: пользователь с таким логином уже существует.', 'danger')
            return render_template('user_form.html',
                                   form_data=form_data,
                                   errors=errors,
                                   roles=roles,
                                   is_edit=False,
                                   title='Создание пользователя')
        except Exception as e:
            db.session.rollback()
            flash(f'Произошла ошибка при создании пользователя: {str(e)}', 'danger')
            return render_template('user_form.html',
                                   form_data=form_data,
                                   errors=errors,
                                   roles=roles,
                                   is_edit=False,
                                   title='Создание пользователя')
    #для get запроса
    return render_template('user_form.html',
                           form_data={},
                           errors={},
                           roles=roles,
                           is_edit=False,
                           title='Создание пользователя')

#редактирование пользователя
@app.route('/users/<int:user_id>/edit', methods=['GET', 'POST'])
@check_rights('edit_user')
def edit_user(user_id):
    user = User.query.get_or_404(user_id)
    roles = Role.query.all()

    if request.method == 'POST':
        # сбор данных
        form_data = {
            'last_name': request.form.get('last_name', '').strip(),
            'first_name': request.form.get('first_name', '').strip(),
            'middle_name': request.form.get('middle_name', '').strip(),
            'role_id': request.form.get('role_id', '')
        }

        # валидация
        errors = validate_user_form(form_data, is_edit=True, require_password=False)

        if errors:
            return render_template('user_form.html',
                                   form_data=form_data,
                                   errors=errors,
                                   roles=roles,
                                   is_edit=True,
                                   user=user,
                                   title='Редактирование пользователя')

        # обновление пользователя
        try:
            user.last_name = form_data['last_name'] if form_data['last_name'] else None
            user.first_name = form_data['first_name']
            user.middle_name = form_data['middle_name'] if form_data['middle_name'] else None

            #только администратор может изменять роль
            if current_user.is_admin():
                user.role_id = int(form_data['role_id']) if form_data['role_id'] else None

            db.session.commit()

            flash('Данные пользователя успешно обновлены!', 'success')
            return redirect(url_for('index'))

        except Exception as e:
            db.session.rollback()
            flash(f'Произошла ошибка при обновлении данных: {str(e)}', 'danger')
            return render_template('user_form.html',
                                   form_data=form_data,
                                   errors=errors,
                                   roles=roles,
                                   is_edit=True,
                                   user=user,
                                   title='Редактирование пользователя')

    #GET запрос
    form_data = {
        'last_name': user.last_name or '',
        'first_name': user.first_name or '',
        'middle_name': user.middle_name or '',
        'role_id': str(user.role_id) if user.role_id else ''
    }

    return render_template('user_form.html',
                           form_data=form_data,
                           errors={},
                           roles=roles,
                           is_edit=True,
                           user=user,
                           title='Редактирование пользователя')

#удаление пользователя
@app.route('/users/<int:user_id>/delete', methods=['POST'])
@check_rights('delete_user')
def delete_user(user_id):
    user = User.query.get_or_404(user_id)

    admin_role = Role.query.filter_by(name='Администратор').first()

    if admin_role and user.role_id == admin_role.id:
        # подсчет админов
        admins_count = User.query.filter_by(role_id=admin_role.id).count()
        if admins_count == 1:
            flash('Невозможно удалить последнего администратора системы!', 'danger')
            return redirect(url_for('index'))

    try:
        db.session.delete(user)
        db.session.commit()
        flash('Пользователь успешно удалён!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Произошла ошибка при удалении пользователя: {str(e)}', 'danger')

    return redirect(url_for('index'))

#вход в систему
@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))

    if request.method == 'POST':
        login_name = request.form.get('login')
        password = request.form.get('password')
        remember = request.form.get('remember')

        user = User.query.filter_by(login=login_name).first() #поиск в бд по логину

        if user and user.check_password(password): #проверяем пароль
            login_user(user, remember=bool(remember)) #вход

            next_page = request.args.get('next') # куда хотели попасть

            if next_page and next_page.startswith('/'):
                return redirect(next_page)

            flash('Вы успешно вошли в систему!', 'success')
            return redirect(url_for('index'))
        else:
            flash('Неверно введён логин или пароль. Попробуйте снова.', 'danger')

    return render_template('login.html', title='Вход')

#выход из системы
@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Вы вышли из системы.', 'info')
    return redirect(url_for('index'))

#изменение пароля
@app.route('/change-password', methods=['GET', 'POST'])
@login_required
def change_password():
    if request.method == 'POST':
        old_password = request.form.get('old_password', '')
        new_password = request.form.get('new_password', '')
        confirm_password = request.form.get('confirm_password', '')

        errors = {}

        #проверка старого пароля
        if not current_user.check_password(old_password):
            errors['old_password'] = ['Неверный пароль']

        #валидация нового пароля
        new_password_errors = validate_password(new_password)
        if new_password_errors:
            errors['new_password'] = new_password_errors

        #проверка совпадения паролей
        if new_password != confirm_password:
            errors['confirm_password'] = ['Пароли не совпадают']

        if errors:
            return render_template('change_password.html',
                                   errors=errors,
                                   title='Изменение пароля')

        #обновление пароля
        try:
            current_user.set_password(new_password)
            db.session.commit()
            flash('Пароль успешно изменён!', 'success')
            return redirect(url_for('index'))
        except Exception as e:
            db.session.rollback()
            flash(f'Произошла ошибка при изменении пароля: {str(e)}', 'danger')

    return render_template('change_password.html', errors={}, title='Изменение пароля')

if __name__ == '__main__':
    app.run(debug=True)

