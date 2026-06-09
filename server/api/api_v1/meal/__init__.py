from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, date

from server.core import get_db
from server.schemas import (MealBalanceResponse, MealTopupRequest, MealWithdrawRequest,
                            MealTransactionResponse, MenuCreate, MenuUpdate, MenuResponse, TodayMenuResponse)
from server.crud.update_methods import update_meal_balance, get_meal_balance, get_meal_transactions
from server.api.api_v1.auth.dependencies import get_current_user, require_roles
from server.models import User, Student, Menu, Parent, MealTransaction, MealAccount, TransactionType
from server.crud.notification_utils import notify_parents_of_student
from server.models import NotificationType

router = APIRouter()


def can_view_balance(current_user: User, target_user_id: int, db: Session) -> bool:
    """Проверка права на просмотр баланса"""
    user_roles = [role.name for role in current_user.roles]
    if current_user.id == target_user_id:
        return True

    # Родитель может видеть баланс детей
    if "parent" in user_roles:
        parent = db.query(Parent).filter_by(user_id=current_user.id).first()
        if parent:
            child_ids = [student.user_id for student in parent.students]
            return target_user_id in child_ids

    # Админ, директор, завуч, кассир могут видеть баланс любого
    if any(role in user_roles for role in ["admin", "director", "deputy", "cashier"]):
        return True

    return False


def can_topup_balance(current_user: User, target_user_id: int, db: Session) -> bool:
    """Проверка права на пополнение баланса"""
    user_roles = [role.name for role in current_user.roles]

    # Админ, кассир, директор могут пополнять баланс любого
    if any(role in user_roles for role in ["admin", "cashier", "director"]):
        return True

    if current_user.id == target_user_id:
        return True

    # Родитель может пополнять баланс детей
    if "parent" in user_roles:
        parent = db.query(Parent).filter_by(user_id=current_user.id).first()
        if parent:
            child_ids = [student.user_id for student in parent.students]
            return target_user_id in child_ids

    return False


def can_withdraw_balance(current_user: User, target_user_id: int) -> bool:
    """Проверка права на списание средств (оплата по талону)"""
    user_roles = [role.name for role in current_user.roles]

    # Кассир может списывать с ЛЮБОГО баланса
    if "cashier" in user_roles:
        return True

    if current_user.id == target_user_id:
        return True

    return False


def can_view_transactions(current_user: User, target_user_id: int, db: Session) -> bool:
    """Проверка права на просмотр истории транзакций"""
    user_roles = [role.name for role in current_user.roles]

    # Кассир может видеть ВСЕ транзакции (для контроля продаж)
    if "cashier" in user_roles:
        return True

    if current_user.id == target_user_id:
        return True

    # Родитель может видеть транзакции детей
    if "parent" in user_roles:
        parent = db.query(Parent).filter_by(user_id=current_user.id).first()
        if parent:
            child_ids = [student.user_id for student in parent.students]
            return target_user_id in child_ids

    return False


@router.get("/balance/{user_id}", response_model=MealBalanceResponse)
async def get_meal_balance_endpoint(
        user_id: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """Получить баланс питания пользователя"""
    if not can_view_balance(current_user, user_id, db):
        raise HTTPException(status_code=403, detail="Нет доступа к балансу этого пользователя")

    balance = get_meal_balance(db, user_id)
    return MealBalanceResponse(student_id=user_id, balance=balance)


@router.post("/topup", response_model=MealBalanceResponse)
async def topup_meal_balance(
        request: MealTopupRequest,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """Пополнить баланс питания"""
    if not can_topup_balance(current_user, request.student_id, db):
        raise HTTPException(status_code=403, detail="Нет прав для пополнения баланса")

    if request.amount <= 0:
        raise HTTPException(status_code=400, detail="Сумма пополнения должна быть положительной")

    description = request.description or f"Пополнение на {request.amount} руб. от {current_user.surname} {current_user.name}"
    new_balance = update_meal_balance(db, request.student_id, request.amount, description)

    # ИСПРАВЛЕНО: Правильное сообщение для пополнения
    message = f"Пополнение баланса питания на {request.amount:.2f} руб. Новый баланс: {new_balance:.2f} руб."
    notify_parents_of_student(db, request.student_id, NotificationType.MEAL, message)

    return MealBalanceResponse(
        student_id=request.student_id,
        balance=new_balance or 0.0
    )


@router.post("/withdraw", response_model=MealBalanceResponse)
async def withdraw_meal_balance(
        request: MealWithdrawRequest,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """Списать средства с баланса питания (оплата по талону)"""
    if not can_withdraw_balance(current_user, request.student_id):
        raise HTTPException(status_code=403, detail="Нет прав для списания средств")

    if request.amount <= 0:
        raise HTTPException(status_code=400, detail="Сумма списания должна быть положительной")

    current_balance = get_meal_balance(db, request.student_id)
    if current_balance < request.amount:
        raise HTTPException(status_code=400, detail=f"Недостаточно средств. Баланс: {current_balance} руб.")

    description = request.description or f"Оплата по талону: {request.amount} руб. (кассир: {current_user.surname} {current_user.name})"
    new_balance = update_meal_balance(db, request.student_id, -request.amount, description)

    message = f"Списание {request.amount:.2f} руб. за питание. Остаток: {new_balance:.2f} руб."
    notify_parents_of_student(db, request.student_id, NotificationType.MEAL, message)

    return MealBalanceResponse(
        student_id=request.student_id,
        balance=new_balance or 0.0
    )


@router.get("/transactions/{user_id}", response_model=List[MealTransactionResponse])
async def get_meal_transactions_endpoint(
        user_id: int,
        limit: int = 50,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """Получить историю транзакций питания"""
    if not can_view_transactions(current_user, user_id, db):
        raise HTTPException(status_code=403, detail="Нет доступа к транзакциям этого пользователя")

    transactions = get_meal_transactions(db, user_id, limit)

    result = []
    for trans in transactions:
        result.append(MealTransactionResponse(
            id=trans.id,
            amount=trans.amount,
            transaction_type=trans.transaction_type.value,
            timestamp=trans.timestamp,
            description=trans.description
        ))
    return result


@router.get("/stats")
async def get_meal_statistics(
        from_date: Optional[str] = None,
        to_date: Optional[str] = None,
        db: Session = Depends(get_db),
        current_user: User = Depends(require_roles(["admin", "director", "cashier"]))
):
    """Получить статистику по питанию (общая выручка, количество операций и т.д.)"""

    # Парсим даты
    start_date = None
    end_date = None

    if from_date:
        try:
            start_date = datetime.fromisoformat(from_date)
        except:
            pass

    if to_date:
        try:
            end_date = datetime.fromisoformat(to_date)
        except:
            pass

    # Формируем запрос
    query = db.query(MealTransaction)

    if start_date:
        query = query.filter(MealTransaction.timestamp >= start_date)
    if end_date:
        query = query.filter(MealTransaction.timestamp <= end_date)

    transactions = query.all()

    # Считаем статистику
    total_deposit = 0.0
    total_withdraw = 0.0
    deposit_count = 0
    withdraw_count = 0

    for trans in transactions:
        if trans.transaction_type == TransactionType.DEPOSIT:
            total_deposit += trans.amount
            deposit_count += 1
        else:
            total_withdraw += trans.amount
            withdraw_count += 1

    # Уникальные ученики
    unique_students = set()
    for trans in transactions:
        if trans.account and trans.account.student:
            unique_students.add(trans.account.student.user_id)

    return {
        "total_deposit": round(total_deposit, 2),
        "total_withdraw": round(total_withdraw, 2),
        "turnover": round(total_deposit + total_withdraw, 2),
        "deposit_count": deposit_count,
        "withdraw_count": withdraw_count,
        "total_transactions": len(transactions),
        "unique_students": len(unique_students),
        "period": {
            "from_date": start_date.isoformat() if start_date else None,
            "to_date": end_date.isoformat() if end_date else None
        }
    }

# ========== Меню питания (все пользователи могут смотреть) ==========
@router.get("/menu/today", response_model=TodayMenuResponse)
async def get_today_menu(
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """Получить меню на сегодня - доступно всем авторизованным пользователям"""
    today_weekday = date.today().isoweekday()
    if today_weekday == 7:
        today_weekday = 6

    menu = db.query(Menu).filter(
        Menu.day_of_week == today_weekday,
        Menu.is_active == 1
    ).first()

    if not menu:
        default_menus = {
            1: {"breakfast": "🥣 Каша рисовая с маслом, чай, булочка",
                "lunch": "🥗 Салат овощной, борщ, котлета с пюре, компот",
                "snack": "🍎 Йогурт, яблоко, печенье"},
            2: {"breakfast": "🍳 Омлет с сыром, какао, булочка",
                "lunch": "🥗 Салат из свеклы, суп куриный, рыба с рисом, компот",
                "snack": "🍌 Кефир, банан, вафли"},
            3: {"breakfast": "🥣 Каша гречневая с молоком, чай, сырник",
                "lunch": "🥗 Винегрет, щи, макароны с мясом, кисель",
                "snack": "🍎 Ряженка, печенье, яблоко"},
            4: {"breakfast": "🥞 Сырники со сметаной, кофейный напиток",
                "lunch": "🥗 Салат из капусты, рассольник, плов, компот",
                "snack": "🍐 Молоко, пряник, груша"},
            5: {"breakfast": "🥣 Каша манная, какао, масло с сыром",
                "lunch": "🥗 Салат из моркови, суп с фрикадельками, пюре с котлетой, сок",
                "snack": "🍊 Йогурт, кекс, апельсин"},
            6: {"breakfast": "🥞 Блины со сгущенкой, чай",
                "lunch": "🥗 Салат оливье, суп харчо, гречка с гуляшом, компот",
                "snack": "🍌 Снежок, печенье, банан"},
        }
        default = default_menus.get(today_weekday, default_menus[1])
        return TodayMenuResponse(
            breakfast=default["breakfast"],
            lunch=default["lunch"],
            snack=default["snack"]
        )

    return TodayMenuResponse(
        breakfast=menu.breakfast or "Не указано",
        lunch=menu.lunch or "Не указано",
        snack=menu.snack or "Не указано"
    )


# ========== Управление меню (только для кассира) ==========
@router.get("/menu", response_model=List[MenuResponse])
async def get_all_menus(
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """Получить всё меню - только кассир"""
    user_roles = [role.name for role in current_user.roles]
    if "cashier" not in user_roles:
        raise HTTPException(status_code=403, detail="Только кассир может управлять меню")

    menus = db.query(Menu).order_by(Menu.day_of_week).all()
    return menus


@router.get("/menu/{day_of_week}", response_model=MenuResponse)
async def get_menu_by_day(
        day_of_week: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """Получить меню на конкретный день - только кассир"""
    user_roles = [role.name for role in current_user.roles]
    if "cashier" not in user_roles:
        raise HTTPException(status_code=403, detail="Только кассир может управлять меню")

    if day_of_week < 1 or day_of_week > 7:
        raise HTTPException(status_code=400, detail="День недели должен быть от 1 до 7")

    menu = db.query(Menu).filter(
        Menu.day_of_week == day_of_week,
        Menu.is_active == 1
    ).first()

    if not menu:
        raise HTTPException(status_code=404, detail="Меню на этот день не найдено")

    return menu


@router.post("/menu", response_model=MenuResponse, status_code=status.HTTP_201_CREATED)
async def create_menu(
        menu_data: MenuCreate,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """Создать меню - только кассир"""
    user_roles = [role.name for role in current_user.roles]
    if "cashier" not in user_roles:
        raise HTTPException(status_code=403, detail="Только кассир может управлять меню")

    if menu_data.day_of_week < 1 or menu_data.day_of_week > 7:
        raise HTTPException(status_code=400, detail="День недели должен быть от 1 до 7")

    existing = db.query(Menu).filter(
        Menu.day_of_week == menu_data.day_of_week,
        Menu.is_active == 1
    ).first()

    if existing:
        raise HTTPException(status_code=400, detail=f"Меню для дня {menu_data.day_of_week} уже существует")

    new_menu = Menu(
        day_of_week=menu_data.day_of_week,
        breakfast=menu_data.breakfast,
        lunch=menu_data.lunch,
        snack=menu_data.snack,
        is_active=1
    )

    db.add(new_menu)
    db.commit()
    db.refresh(new_menu)

    return new_menu


@router.put("/menu/{menu_id}", response_model=MenuResponse)
async def update_menu(
        menu_id: int,
        menu_data: MenuUpdate,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """Обновить меню - только кассир"""
    user_roles = [role.name for role in current_user.roles]
    if "cashier" not in user_roles:
        raise HTTPException(status_code=403, detail="Только кассир может управлять меню")

    menu = db.query(Menu).get(menu_id)
    if not menu:
        raise HTTPException(status_code=404, detail="Меню не найдено")

    if menu_data.breakfast is not None:
        menu.breakfast = menu_data.breakfast
    if menu_data.lunch is not None:
        menu.lunch = menu_data.lunch
    if menu_data.snack is not None:
        menu.snack = menu_data.snack
    if menu_data.is_active is not None:
        menu.is_active = menu_data.is_active

    db.commit()
    db.refresh(menu)

    return menu


@router.delete("/menu/{menu_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_menu(
        menu_id: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """Удалить меню - только кассир"""
    user_roles = [role.name for role in current_user.roles]
    if "cashier" not in user_roles:
        raise HTTPException(status_code=403, detail="Только кассир может управлять меню")

    menu = db.query(Menu).get(menu_id)
    if not menu:
        raise HTTPException(status_code=404, detail="Меню не найдено")

    db.delete(menu)
    db.commit()

    return None