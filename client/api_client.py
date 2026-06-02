"""API клиент для связи с FastAPI сервером"""
import requests
from typing import Optional, Dict, Any, List

from PyQt6.QtWidgets import QMessageBox


class APIClient:
    """Клиент для взаимодействия с сервером"""

    def __init__(self, base_url: str = "http://127.0.0.1:8085/api/v1"):  # <- базовый URL без /api/v1
        self.base_url = base_url
        self.access_token: Optional[str] = None

    def set_token(self, token: str):
        """Установка токена"""
        self.access_token = token

    def _get_headers(self) -> Dict[str, str]:
        """Получение заголовков для запроса"""
        headers = {"Content-Type": "application/json"}
        if self.access_token:
            headers["Authorization"] = f"Bearer {self.access_token}"
        return headers

    # ========== Аутентификация ==========
    def login(self, login: str, password: str) -> Optional[Dict]:
        """Вход в систему - POST /login"""
        import time

        for attempt in range(5):  # 5 попыток
            try:
                print(f"Попытка {attempt + 1}: подключение к {self.base_url}/login")
                response = requests.post(
                    f"{self.base_url}/login",
                    json={"login": login, "password": password},
                    headers={"Content-Type": "application/json"},
                    timeout=60  # увеличен таймаут до 60 секунд
                )
                if response.status_code == 200:
                    data = response.json()
                    self.set_token(data.get("access_token"))
                    print(f"✅ Успешный вход")
                    return data
                else:
                    print(f"❌ Ошибка {response.status_code}: {response.text}")
                    return None
            except requests.exceptions.Timeout:
                print(f"❌ Таймаут (попытка {attempt + 1})")
                if attempt == 4:
                    QMessageBox.critical(None, "Ошибка",
                                         "Сервер не отвечает. Проверьте:\n"
                                         "1. Запущен ли сервер\n"
                                         "2. Правильный ли порт (8085)\n"
                                         "3. Не блокирует ли брандмауэр")
                time.sleep(3)
            except requests.exceptions.ConnectionError as e:
                print(f"❌ Ошибка подключения: {e}")
                if attempt == 4:
                    QMessageBox.critical(None, "Ошибка",
                                         f"Не удалось подключиться к серверу:\n{str(e)}")
                time.sleep(3)
            except Exception as e:
                print(f"❌ Исключение: {e}")
                if attempt == 4:
                    QMessageBox.critical(None, "Ошибка", f"Ошибка: {str(e)}")
                time.sleep(3)

        return None

    def logout(self) -> bool:
        """Выход из системы - POST /logout"""
        try:
            response = requests.post(
                f"{self.base_url}/logout",
                headers=self._get_headers()
            )
            self.access_token = None
            return response.status_code == 200
        except:
            return False

    # ========== Регистрация ==========
    def create_user(self, user_data: Dict) -> Optional[Dict]:
        """Создание пользователя - POST /register"""
        try:
            response = requests.post(
                f"{self.base_url}/register",
                json=user_data,
                headers=self._get_headers(),
                timeout=30
            )
            print(f"POST /register - Статус: {response.status_code}")
            print(f"Ответ: {response.text}")

            if response.status_code == 201:
                return response.json()
            elif response.status_code == 400:
                error_data = response.json()
                detail = error_data.get("detail", "Ошибка валидации")
                raise Exception(detail)
            elif response.status_code == 422:
                error_data = response.json()
                detail = error_data.get("detail", "Неверный формат данных")
                # Проверяем ошибки валидации
                if "email" in str(detail).lower():
                    raise Exception("Неверный формат email. Пример: user@example.com")
                raise Exception(detail)
            else:
                return None
        except Exception as e:
            raise e

    # ========== Пользователи ==========
    def get_user(self, user_id: int) -> Optional[Dict]:
        """Получение пользователя по ID - GET /users/{user_id}"""
        try:
            response = requests.get(
                f"{self.base_url}/users/{user_id}",
                headers=self._get_headers()
            )
            print(f"GET /users/{user_id} - Статус: {response.status_code}")  # Отладка
            if response.status_code == 200:
                return response.json()
            else:
                print(f"Ошибка: {response.text}")
                return None
        except Exception as e:
            print(f"Ошибка получения пользователя: {e}")
            return None

    def get_users(self) -> List[Dict]:
        """Получение списка пользователей - GET /users"""
        try:
            response = requests.get(
                f"{self.base_url}/users/",
                headers=self._get_headers()
            )
            if response.status_code == 200:
                return response.json()
            elif response.status_code == 404:
                print("Эндпоинт /users не найден. Убедитесь, что сервер настроен правильно.")
                return []
            else:
                print(f"Ошибка получения пользователей: {response.status_code}")
                return []
        except Exception as e:
            print(f"Ошибка: {e}")
            return []

    def update_user(self, user_id: int, user_data: Dict) -> Optional[Dict]:
        """Обновление пользователя - PUT /users/{user_id}"""
        try:
            response = requests.put(
                f"{self.base_url}/users/{user_id}",
                json=user_data,
                headers=self._get_headers()
            )
            print(f"PUT /users/{user_id} - Статус: {response.status_code}")
            if response.status_code == 200:
                return response.json()
            elif response.status_code == 400:
                error_data = response.json()
                raise Exception(error_data.get("detail", "Ошибка валидации"))
            elif response.status_code == 409:
                raise Exception("Пользователь с таким логином уже существует")
            else:
                print(f"Ошибка: {response.text}")
                return None
        except Exception as e:
            raise e

    def delete_user(self, user_id: int) -> bool:
        """Удаление пользователя - DELETE /users/{user_id}"""
        try:
            response = requests.delete(
                f"{self.base_url}/users/{user_id}",
                headers=self._get_headers()
            )
            return response.status_code == 204
        except Exception as e:
            print(f"Ошибка удаления: {e}")
            return False

    # ========== Оценки ==========
    def get_grades(self, student_id: int) -> List[Dict]:
        """Получение оценок студента - GET /grades/student/{student_id}"""
        try:
            response = requests.get(
                f"{self.base_url}/grades/student/{student_id}",
                headers=self._get_headers()
            )
            if response.status_code == 200:
                return response.json()
            return []
        except:
            return []

    def add_grade(self, grade_data: Dict) -> Optional[Dict]:
        """Добавление оценки - POST /grades/"""
        try:
            response = requests.post(
                f"{self.base_url}/grades/",
                json=grade_data,
                headers=self._get_headers()
            )
            if response.status_code == 201:
                return response.json()
            return None
        except:
            return None

    # ========== Ключница ==========
    def get_keys(self) -> List[Dict]:
        """Получение списка всех ключей - GET /keys/"""
        try:
            response = requests.get(
                f"{self.base_url}/keys/",
                headers=self._get_headers()
            )
            if response.status_code == 200:
                return response.json()
            return []
        except Exception as e:
            print(f"Ошибка получения ключей: {e}")
            return []

    def get_key_history(self, key_id: int) -> List[Dict]:
        """Получение истории ключа - GET /keys/{key_id}/history"""
        try:
            response = requests.get(
                f"{self.base_url}/keys/{key_id}/history",
                headers=self._get_headers()
            )
            if response.status_code == 200:
                return response.json()
            return []
        except Exception as e:
            print(f"Ошибка получения истории ключа: {e}")
            return []

    def issue_key(self, key_id: int) -> bool:
        """Выдача ключа - POST /keys/{key_id}/issue"""
        try:
            response = requests.post(
                f"{self.base_url}/keys/{key_id}/issue",
                headers=self._get_headers()
            )
            return response.status_code == 200
        except Exception as e:
            print(f"Ошибка выдачи ключа: {e}")
            return False

    def return_key(self, key_id: int) -> bool:
        """Возврат ключа - POST /keys/{key_id}/return"""
        try:
            response = requests.post(
                f"{self.base_url}/keys/{key_id}/return",
                headers=self._get_headers()
            )
            return response.status_code == 200
        except Exception as e:
            print(f"Ошибка возврата ключа: {e}")
            return False

    # ========== Питание ==========
    def get_meal_balance(self, user_id: int) -> float:
        """Получение баланса питания - GET /meal/balance/{user_id}"""
        try:
            response = requests.get(
                f"{self.base_url}/meal/balance/{user_id}",
                headers=self._get_headers()
            )
            print(f"GET баланс - Статус: {response.status_code}")
            if response.status_code == 200:
                return response.json().get("balance", 0)
            return 0
        except Exception as e:
            print(f"Ошибка получения баланса: {e}")
            return 0

    def topup_meal(self, user_id: int, amount: float, description: str = None) -> bool:
        """Пополнение баланса питания - POST /meal/topup"""
        data = {"student_id": user_id, "amount": amount}
        if description:
            data["description"] = description

        try:
            response = requests.post(
                f"{self.base_url}/meal/topup",
                json=data,
                headers=self._get_headers()
            )
            print(f"POST пополнение - Статус: {response.status_code}")
            print(f"Ответ: {response.text}")
            return response.status_code == 200
        except Exception as e:
            print(f"Ошибка пополнения: {e}")
            return False

    def withdraw_meal(self, user_id: int, amount: float, description: str = None) -> bool:
        """Списание средств - POST /meal/withdraw"""
        data = {"student_id": user_id, "amount": amount}
        if description:
            data["description"] = description

        try:
            response = requests.post(
                f"{self.base_url}/meal/withdraw",
                json=data,
                headers=self._get_headers()
            )
            print(f"POST списание - Статус: {response.status_code}")
            return response.status_code == 200
        except Exception as e:
            print(f"Ошибка списания: {e}")
            return False

    def get_meal_transactions(self, user_id: int, limit: int = 50) -> List[Dict]:
        """Получение истории транзакций - GET /meal/transactions/{user_id}"""
        try:
            response = requests.get(
                f"{self.base_url}/meal/transactions/{user_id}",
                params={"limit": limit},
                headers=self._get_headers()
            )
            print(f"GET транзакции - Статус: {response.status_code}")
            if response.status_code == 200:
                return response.json()
            return []
        except Exception as e:
            print(f"Ошибка получения транзакций: {e}")
            return []

    def get_today_menu(self) -> Dict:
        """Получение меню на сегодня - GET /meal/menu/today"""
        try:
            response = requests.get(
                f"{self.base_url}/meal/menu/today",
                headers=self._get_headers()
            )
            print(f"GET меню - Статус: {response.status_code}")
            if response.status_code == 200:
                return response.json()
            return {}
        except Exception as e:
            print(f"Ошибка получения меню: {e}")
            return {}

    # ========== Библиотека ==========
    def get_books(self) -> List[Dict]:
        """Получение списка книг - GET /books"""
        try:
            response = requests.get(
                f"{self.base_url}/books",
                headers=self._get_headers()
            )
            if response.status_code == 200:
                return response.json()
            return []
        except:
            return []

    def get_my_books(self, user_id: int) -> List[Dict]:
        """Получение книг на руках - GET /loans/user/{user_id}"""
        try:
            response = requests.get(
                f"{self.base_url}/loans/user/{user_id}",
                headers=self._get_headers()
            )
            if response.status_code == 200:
                return response.json()
            return []
        except:
            return []

    def issue_book(self, book_id: int, user_id: int, deadline: str = None) -> bool:
        """Выдача книги - POST /loans"""
        try:
            data = {"book_id": book_id, "user_id": user_id}
            if deadline:
                data["deadline"] = deadline
            response = requests.post(
                f"{self.base_url}/loans",
                json=data,
                headers=self._get_headers()
            )
            return response.status_code == 200
        except:
            return False

    def return_book(self, book_id: int, user_id: int) -> bool:
        """Возврат книги - POST /loans/return"""
        try:
            response = requests.post(
                f"{self.base_url}/loans/return",
                json={"book_id": book_id, "user_id": user_id},
                headers=self._get_headers()
            )
            return response.status_code == 200
        except:
            return False

    # ========== QR-коды ==========
    def generate_qr(self, purpose: str = "attendance") -> Optional[Dict]:
        """Генерация QR-кода - POST /qrcode/generate"""
        try:
            response = requests.post(
                f"{self.base_url}/qrcode/generate",  # <- ИСПРАВЛЕНО: добавлен /qrcode
                json={"purpose": purpose},
                headers=self._get_headers()
            )
            print(f"QR генерация - Статус: {response.status_code}")
            if response.status_code == 200:
                return response.json()
            else:
                print(f"Ошибка: {response.text}")
                return None
        except Exception as e:
            print(f"Ошибка генерации QR: {e}")
            return None

    def scan_qr(self, qr_data: str) -> Optional[Dict]:
        """Сканирование QR-кода - POST /qrcode/scan"""
        try:
            response = requests.post(
                f"{self.base_url}/qrcode/scan",
                json={"qr_data": qr_data},
                headers=self._get_headers()
            )
            if response.status_code == 200:
                return response.json()
            return None
        except:
            return None

    def get_my_history(self, limit: int = 50) -> List[Dict]:
        """Моя история посещений - GET /qrcode/history/me"""
        try:
            response = requests.get(
                f"{self.base_url}/qrcode/history/me",
                params={"limit": limit},
                headers=self._get_headers()
            )
            if response.status_code == 200:
                return response.json()
            return []
        except:
            return []

    # ========== Уведомления ==========
    def get_notifications(self) -> List[Dict]:
        """Получение уведомлений - GET /notifications"""
        try:
            response = requests.get(
                f"{self.base_url}/notifications",
                headers=self._get_headers()
            )
            if response.status_code == 200:
                return response.json()
            return []
        except:
            return []

    def mark_notification_read(self, notification_id: int) -> bool:
        """Отметить уведомление как прочитанное - POST /notifications/{notification_id}/read"""
        try:
            response = requests.post(
                f"{self.base_url}/notifications/{notification_id}/read",
                headers=self._get_headers()
            )
            return response.status_code == 200
        except:
            return False

    def mark_all_notifications_read(self) -> bool:
        """Отметить все уведомления как прочитанные - POST /notifications/mark-all-read"""
        try:
            response = requests.post(
                f"{self.base_url}/notifications/mark-all-read",
                headers=self._get_headers()
            )
            return response.status_code == 200
        except:
            return False

    # ========== Сессия ==========
    def get_current_user(self) -> Optional[Dict]:
        """Получение текущего пользователя - GET /session/me"""
        try:
            response = requests.get(
                f"{self.base_url}/session/me",
                headers=self._get_headers()
            )
            if response.status_code == 200:
                return response.json()
            return None
        except:
            return None

    def verify_session(self) -> Optional[Dict]:
        """Проверка сессии - GET /session/verify"""
        try:
            response = requests.get(
                f"{self.base_url}/session/verify",
                headers=self._get_headers()
            )
            if response.status_code == 200:
                return response.json()
            return None
        except:
            return None

    def change_password(self, old_password: str, new_password: str) -> bool:
        """Смена пароля - POST /session/change-password"""
        try:
            response = requests.post(
                f"{self.base_url}/session/change-password",
                json={"old_password": old_password, "new_password": new_password},
                headers=self._get_headers()
            )
            return response.status_code == 200
        except:
            return False

    def get_permissions(self) -> Optional[Dict]:
        """Получение прав - GET /session/permissions"""
        try:
            response = requests.get(
                f"{self.base_url}/session/permissions",
                headers=self._get_headers()
            )
            if response.status_code == 200:
                return response.json()
            return None
        except:
            return None

    # ========== Расписание ==========
    def get_schedule_by_class(self, class_id: int, day_of_week: int = None) -> List[Dict]:
        """Расписание класса - GET /schedule/class/{class_id}"""
        try:
            params = {}
            if day_of_week:
                params["day_of_week"] = day_of_week
            response = requests.get(
                f"{self.base_url}/schedule/class/{class_id}",
                params=params,
                headers=self._get_headers()
            )
            if response.status_code == 200:
                return response.json()
            return []
        except:
            return []

    def get_schedule_by_teacher(self, teacher_id: int, day_of_week: int = None) -> List[Dict]:
        """Расписание учителя - GET /schedule/teacher/{teacher_id}"""
        try:
            params = {}
            if day_of_week:
                params["day_of_week"] = day_of_week
            response = requests.get(
                f"{self.base_url}/schedule/teacher/{teacher_id}",
                params=params,
                headers=self._get_headers()
            )
            if response.status_code == 200:
                return response.json()
            return []
        except:
            return []

    def get_schedule_by_room(self, room_id: int, day_of_week: int = None) -> List[Dict]:
        """Расписание кабинета - GET /schedule/room/{room_id}"""
        try:
            params = {}
            if day_of_week:
                params["day_of_week"] = day_of_week
            response = requests.get(
                f"{self.base_url}/schedule/room/{room_id}",
                params=params,
                headers=self._get_headers()
            )
            if response.status_code == 200:
                return response.json()
            return []
        except:
            return []


# Глобальный экземпляр клиента
api_client = APIClient()