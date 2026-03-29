from app import app
from models import db, User, Role

def init_database():

    # Создаем контекст приложения (Flask требует это для работы с БД)
    with app.app_context():
        print("Удаление существующих таблиц...")
        db.drop_all()

        print("Создание таблиц...")
        db.create_all()

        print("Создание ролей...")
        roles_data = [
            {'name': 'Администратор', 'description': 'Полный доступ к системе'},
            {'name': 'Пользователь', 'description': 'Базовый доступ к системе'},
        ]

        roles = {}
        for role_data in roles_data:
            role = Role(**role_data) # создаем объект Role с данными
            db.session.add(role) # добавляем в сессию
            roles[role_data['name']] = role # сохраняем в словарь для использования позже

        db.session.commit() # сохраняем все в БД
        print(f"Создано ролей: {len(roles)}")

        print("Создание пользователей...")
        users_data = [
            {
                'login': 'admin',
                'password': 'Admin123',
                'last_name': 'Кленечева',
                'first_name': 'Анастасия',
                'middle_name': 'Владимировна',
                'role': roles['Администратор']
            },
            {
                'login': 'tanya',
                'password': 'Useer123',
                'last_name': 'Иванова',
                'first_name': 'Татьяна',
                'middle_name': 'Петровна',
                'role': roles['Пользователь']
            },
            {
                'login': 'user1',
                'password': 'User1234',
                'last_name': 'Воронин',
                'first_name': 'Александр',
                'middle_name': None,
                'role': roles['Пользователь']
            },
            {
                'login': 'user2',
                'password': 'Password1',
                'last_name': 'Мишин',
                'first_name': 'Михаил',
                'middle_name': 'Александрович',
                'role': None
            },
            {
                'login': 'testuser',
                'password': 'Test1234',
                'last_name': None,
                'first_name': 'Карл',
                'middle_name': 'Геннадьевич',
                'role': roles['Пользователь']
            },
        ]

        for user_data in users_data:
            password = user_data.pop('password') # забираем пароль из словаря
            role = user_data.pop('role') # забираем роль из словаря

            user = User(**user_data) # создаем пользователя (без пароля и роли)
            user.set_password(password) #хешируем пароль
            user.role = role # привязываем роль

            db.session.add(user) #добавляем в сессию

        db.session.commit()
        print(f"Создано пользователей: {len(users_data)}")

        print("\nБаза данных успешно инициализирована!")

if __name__ == '__main__':
    init_database()
