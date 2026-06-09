"""Логика заполнения базы данных (роли, пользователь-администратор, ключи и т.д.)."""
from sqlalchemy.orm import Session
from .config import (
    DEFAULT_ROLES,
    DEFAULT_ADMIN_LOGIN,
    DEFAULT_ADMIN_PASSWORD,
    DEFAULT_ADMIN_NAME,
    DEFAULT_ADMIN_SURNAME,
    DEFAULT_ADMIN_EMAIL,
)
from server.scripts.security import PasswordHasher
from server.models import (
    Role, User, UserRole, Key, KeyAllowedRole, Room, Menu, Subject, Class,
    Student, MealAccount, Teacher, Parent, Book
)


def seed_database(session: Session) -> None:
    """Заполнение базы данных начальными данными."""

    # ========== 1. РОЛИ ==========
    roles = {}
    for role_name in DEFAULT_ROLES:
        role = session.query(Role).filter_by(name=role_name).first()
        if not role:
            role = Role(name=role_name)
            session.add(role)
            session.flush()
        roles[role_name] = role
        print(f"✅ Роль '{role_name}'")

    # ========== 2. АДМИНИСТРАТОР ==========
    admin = session.query(User).filter_by(login=DEFAULT_ADMIN_LOGIN).first()
    if not admin:
        admin = User(
            login=DEFAULT_ADMIN_LOGIN,
            password=PasswordHasher.hash_password(DEFAULT_ADMIN_PASSWORD),
            surname=DEFAULT_ADMIN_SURNAME,
            name=DEFAULT_ADMIN_NAME,
            email=DEFAULT_ADMIN_EMAIL,
            is_active=True
        )
        session.add(admin)
        session.flush()

        admin_role = session.query(Role).filter_by(name="admin").first()
        if admin_role:
            user_role = UserRole(user_id=admin.id, role_id=admin_role.id)
            session.add(user_role)
        print(f"✅ Администратор '{DEFAULT_ADMIN_LOGIN}' создан")
    else:
        print(f"⏭️ Администратор уже существует")

    # ========== 3. КОМНАТЫ ==========
    rooms = {}
    room_data = [
        ("101", "CLASSROOM"),
        ("102", "CLASSROOM"),
        ("201", "CLASSROOM"),
        ("LIB", "LIBRARY"),
        ("GYM", "OTHER"),
    ]

    for room_number, room_desc in room_data:
        room = session.query(Room).filter_by(number=room_number).first()
        if not room:
            room = Room(number=room_number, description=room_desc)
            session.add(room)
            session.flush()
        rooms[room_number] = room

    # ========== 4. КЛЮЧИ ==========
    keys_data = [
        ("KEY-101-001", rooms["101"], "Ключ от кабинета 101"),
        ("KEY-102-001", rooms["102"], "Ключ от кабинета 102"),
        ("KEY-201-001", rooms["201"], "Ключ от кабинета 201"),
        ("KEY-LIB-001", rooms["LIB"], "Ключ от библиотеки"),
        ("KEY-GYM-001", rooms["GYM"], "Ключ от спортзала"),
    ]

    for key_number, room, key_desc in keys_data:
        existing_key = session.query(Key).filter_by(number=key_number).first()
        if not existing_key:
            key = Key(
                number=key_number,
                room_id=room.id,
                description=key_desc,
                status="available"
            )
            session.add(key)
            session.flush()

            for role_name in ["admin", "staff", "security"]:
                role = roles.get(role_name)
                if role:
                    perm = session.query(KeyAllowedRole).filter_by(
                        key_id=key.id, role_id=role.id
                    ).first()
                    if not perm:
                        session.add(KeyAllowedRole(key_id=key.id, role_id=role.id))

    # ========== 5. МЕНЮ ==========
    default_menus = [
        {"day_of_week": 1, "breakfast": "Каша рисовая с маслом, чай, булочка",
         "lunch": "Салат овощной, борщ, котлета с пюре, компот",
         "snack": "Йогурт, яблоко, печенье"},
        {"day_of_week": 2, "breakfast": "Омлет с сыром, какао, булочка",
         "lunch": "Салат из свеклы, суп куриный, рыба с рисом, компот",
         "snack": "Кефир, банан, вафли"},
        {"day_of_week": 3, "breakfast": "Каша гречневая с молоком, чай, сырник",
         "lunch": "Винегрет, щи, макароны с мясом, кисель",
         "snack": "Ряженка, печенье, яблоко"},
        {"day_of_week": 4, "breakfast": "Сырники со сметаной, кофейный напиток",
         "lunch": "Салат из капусты, рассольник, плов, компот",
         "snack": "Молоко, пряник, груша"},
        {"day_of_week": 5, "breakfast": "Каша манная, какао, масло с сыром",
         "lunch": "Салат из моркови, суп с фрикадельками, пюре с котлетой, сок",
         "snack": "Йогурт, кекс, апельсин"},
        {"day_of_week": 6, "breakfast": "Блины со сгущенкой, чай",
         "lunch": "Салат оливье, суп харчо, гречка с гуляшом, компот",
         "snack": "Снежок, печенье, банан"},
    ]

    for day_data in default_menus:
        existing = session.query(Menu).filter_by(day_of_week=day_data["day_of_week"]).first()
        if not existing:
            menu = Menu(**day_data, is_active=1)
            session.add(menu)

    # ========== 6. ПРЕДМЕТЫ ==========
    subjects_data = [
        "Математика", "Русский язык", "Литература", "Физика", "Химия",
        "Биология", "История", "Обществознание", "Английский язык",
        "Информатика", "Физкультура", "География"
    ]

    for subject_name in subjects_data:
        existing = session.query(Subject).filter_by(name=subject_name).first()
        if not existing:
            subject = Subject(name=subject_name)
            session.add(subject)

    # ========== 7. КЛАССЫ ==========
    classes_data = ["5А", "5Б", "6А", "6Б", "7А", "7Б", "8А", "8Б", "9А", "9Б", "10А", "11А"]
    classes = {}

    for class_name in classes_data:
        existing = session.query(Class).filter_by(name=class_name).first()
        if not existing:
            class_obj = Class(name=class_name)
            session.add(class_obj)
            session.flush()
            classes[class_name] = class_obj
        else:
            classes[class_name] = existing

    # ========== 8. УЧИТЕЛЯ ==========
    teachers_data = [
        {"login": "ivanova", "surname": "Иванова", "name": "Мария", "qualification": "Высшая", "experience": 15},
        {"login": "petrov", "surname": "Петров", "name": "Сергей", "qualification": "Первая", "experience": 8},
        {"login": "sidorova", "surname": "Сидорова", "name": "Ольга", "qualification": "Высшая", "experience": 12},
    ]

    for t_data in teachers_data:
        existing = session.query(User).filter_by(login=t_data["login"]).first()
        if not existing:
            teacher_user = User(
                login=t_data["login"],
                password=PasswordHasher.hash_password("teacher123"),
                surname=t_data["surname"],
                name=t_data["name"],
                email=f"{t_data['login']}@school.ru",
                is_active=True
            )
            session.add(teacher_user)
            session.flush()

            teacher_role = roles.get("teacher")
            if teacher_role:
                session.add(UserRole(user_id=teacher_user.id, role_id=teacher_role.id))

            teacher = Teacher(
                user_id=teacher_user.id,
                qualification=t_data["qualification"],
                experience=t_data["experience"]
            )
            session.add(teacher)
            print(f"✅ Учитель {t_data['login']} создан")

    # ========== 9. УЧЕНИКИ ==========
    students_data = [
        {"login": "ivanov_a", "surname": "Иванов", "name": "Алексей", "class": "5А"},
        {"login": "petrova_m", "surname": "Петрова", "name": "Мария", "class": "5А"},
        {"login": "sidorov_d", "surname": "Сидоров", "name": "Дмитрий", "class": "5Б"},
    ]

    for s_data in students_data:
        existing = session.query(User).filter_by(login=s_data["login"]).first()
        if not existing:
            student_user = User(
                login=s_data["login"],
                password=PasswordHasher.hash_password("student123"),
                surname=s_data["surname"],
                name=s_data["name"],
                email=f"{s_data['login']}@school.ru",
                is_active=True
            )
            session.add(student_user)
            session.flush()

            student_role = roles.get("student")
            if student_role:
                session.add(UserRole(user_id=student_user.id, role_id=student_role.id))

            class_obj = classes.get(s_data["class"])
            if class_obj:
                student = Student(user_id=student_user.id, class_id=class_obj.id)
                session.add(student)
                session.flush()

                meal_account = MealAccount(user_id=student.user_id, balance=500.0)
                session.add(meal_account)
                print(f"✅ Ученик {s_data['login']} создан в классе {s_data['class']}")

    # ========== 10. РОДИТЕЛИ ==========
    parents_data = [
        {"login": "ivanov_p", "surname": "Иванов", "name": "Павел", "child": "ivanov_a"},
        {"login": "petrova_e", "surname": "Петрова", "name": "Елена", "child": "petrova_m"},
    ]

    for p_data in parents_data:
        existing = session.query(User).filter_by(login=p_data["login"]).first()
        if not existing:
            parent_user = User(
                login=p_data["login"],
                password=PasswordHasher.hash_password("parent123"),
                surname=p_data["surname"],
                name=p_data["name"],
                email=f"{p_data['login']}@school.ru",
                is_active=True
            )
            session.add(parent_user)
            session.flush()

            parent_role = roles.get("parent")
            if parent_role:
                session.add(UserRole(user_id=parent_user.id, role_id=parent_role.id))

            parent = Parent(user_id=parent_user.id)
            session.add(parent)
            session.flush()

            child = session.query(Student).filter(
                Student.user.has(login=p_data["child"])
            ).first()
            if child:
                parent.students.append(child)
                print(f"✅ Родитель {p_data['login']} создан")

    # ========== 11. КНИГИ ==========
    books_data = [
        {"title": "Мастер и Маргарита", "author": "М.А. Булгаков", "isbn": "978-5-17-118-1", "quantity": 5},
        {"title": "Преступление и наказание", "author": "Ф.М. Достоевский", "isbn": "978-5-17-118-2", "quantity": 4},
        {"title": "Война и мир", "author": "Л.Н. Толстой", "isbn": "978-5-17-118-3", "quantity": 6},
    ]

    for b_data in books_data:
        existing = session.query(Book).filter_by(title=b_data["title"]).first()
        if not existing:
            book = Book(
                title=b_data["title"],
                author=b_data["author"],
                isbn=b_data["isbn"],
                quantity_total=b_data["quantity"],
                quantity_available=b_data["quantity"]
            )
            session.add(book)
            print(f"✅ Книга '{b_data['title']}' добавлена")

    session.commit()
    print("\n" + "=" * 50)
    print("✅ БАЗА ДАННЫХ УСПЕШНО ЗАПОЛНЕНА!")
    print("=" * 50)