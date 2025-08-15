from app.repos.role_repo import RoleRepository
from app.repos.business_element_repo import BusinessElementRepository
from app.repos.access_rule_repo import AccessRuleRepository
from app.repos.user_repo import UserRepository
from app.core.security import get_password_hash


async def seed_data(session):
    """
    Заполняет базу данных тестовыми данными, если они отсутствуют:
    - Роли: admin, user
    - Бизнес-объекты: users, products, orders, access_rules
    - Правила доступа для ролей
    - Тестовые пользователи
    """
    role_repo = RoleRepository(session)
    be_repo = BusinessElementRepository(session)
    rule_repo = AccessRuleRepository(session)
    user_repo = UserRepository(session)

    # --- 1. Создание бизнес-объектов ---
    business_elements = [
        {"name": "users", "description": "Управление пользователями"},
        {"name": "products", "description": "Товары и каталог"},
        {"name": "orders", "description": "Заказы пользователей"},
        {"name": "access_rules", "description": "Правила доступа к системе"},
    ]

    for el_data in business_elements:
        existing = await be_repo.get_by_field("name", el_data["name"])
        if not existing:
            await be_repo.create(**el_data)
            print(f"Создан бизнес-объект: {el_data['name']}")

    # --- 2. Создание ролей ---
    roles = [
        {"name": "admin", "description": "Полный доступ ко всем ресурсам"},
        {"name": "user", "description": "Ограниченный доступ: свои заказы, товары"},
    ]

    for role_data in roles:
        existing = await role_repo.get_by_field("name", role_data["name"])
        if not existing:
            await role_repo.create(**role_data)
            print(f"Создана роль: {role_data['name']}")

    # Получаем ID для использования в правилах
    admin = await role_repo.get_by_field("name", "admin")
    user = await role_repo.get_by_field("name", "user")
    users_el = await be_repo.get_by_field("name", "users")
    products_el = await be_repo.get_by_field("name", "products")
    orders_el = await be_repo.get_by_field("name", "orders")
    rules_el = await be_repo.get_by_field("name", "access_rules")

    # Проверяем, что все сущности существуют
    if not all([admin, user, users_el, products_el, orders_el, rules_el]):
        raise RuntimeError("Не удалось загрузить одну из сущностей из БД")

    # --- 3. Создание тестовых пользователей ---
    users = [
        {
            "first_name": "Admin",
            "last_name": "Adminov",
            "email": "admin@example.com",
            "hashed_password": get_password_hash("admin123"),
            "is_active": True,
            "role_id": admin.id,
        },
        {
            "first_name": "User",
            "last_name": "Userov",
            "email": "user@example.com",
            "hashed_password": get_password_hash("user123"),
            "is_active": True,
            "role_id": user.id,
        },
    ]

    for user_data in users:
        existing = await user_repo.get_by_email(user_data["email"])
        if not existing:
            await user_repo.create_user(user_data)
            print(f"Создан пользователь: {user_data['email']}")

    # --- 4. Правила для роли 'admin' ---
    admin_rules = [
        {
            "role_id": admin.id,
            "element_id": users_el.id,
            "read_all_permission": True,
            "create_permission": True,
            "update_all_permission": True,
            "delete_all_permission": True,
        },
        {
            "role_id": admin.id,
            "element_id": products_el.id,
            "read_all_permission": True,
            "create_permission": True,
            "update_all_permission": True,
            "delete_all_permission": True,
        },
        {
            "role_id": admin.id,
            "element_id": orders_el.id,
            "read_all_permission": True,
            "update_all_permission": True,
        },
        {
            "role_id": admin.id,
            "element_id": rules_el.id,
            "read_all_permission": True,
            "create_permission": True,
            "update_all_permission": True,
        },
    ]

    for rule_data in admin_rules:
        existing = await rule_repo.get_by_role_and_element(
            rule_data["role_id"], rule_data["element_id"]
        )
        if not existing:
            await rule_repo.create(**rule_data)

    # --- 5. Правила для роли 'user' ---
    user_rules = [
        {
            "role_id": user.id,
            "element_id": products_el.id,
            "read_permission": True,
        },
        {
            "role_id": user.id,
            "element_id": orders_el.id,
            "read_permission": True,
            "create_permission": True,
            "update_permission": True,
        },
    ]

    for rule_data in user_rules:
        existing = await rule_repo.get_by_role_and_element(
            rule_data["role_id"], rule_data["element_id"]
        )
        if not existing:
            await rule_repo.create(**rule_data)

    # Фиксируем изменения
    await session.commit()
