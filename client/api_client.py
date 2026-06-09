"""API клиент для связи с FastAPI сервером"""

import time
import requests
from typing import Optional, Dict, Any, List
from PyQt6.QtWidgets import QFileDialog


class APIClient:
    """Клиент для взаимодействия с REST API сервера"""

    def __init__(self, base_url: str = "http://127.0.0.1:8085"):
        """
        Инициализация API клиента

        Args:
            base_url: Базовый URL сервера
        """
        self.base_url = base_url
        self.access_token: Optional[str] = None
        self.timeout = 60

    def set_token(self, token: str) -> None:
        """Установка JWT токена для авторизации"""
        self.access_token = token

    def _get_headers(self) -> Dict[str, str]:
        """Формирование HTTP заголовков с токеном авторизации"""
        headers = {"Content-Type": "application/json"}
        if self.access_token:
            headers["Authorization"] = f"Bearer {self.access_token}"
        return headers

    # ==================== Аутентификация ====================

    def login(self, login: str, password: str) -> Optional[Dict]:
        """Аутентификация пользователя на сервере"""
        try:
            response = requests.post(
                f"{self.base_url}/auth/login",
                json={"login": login, "password": password},
                timeout=self.timeout
            )
            if response.status_code == 200:
                data = response.json()
                self.set_token(data.get("access_token"))
                return data
            return None
        except Exception as e:
            print(f"Login error: {e}")
            return None

    def logout(self) -> bool:
        """Выход из системы, инвалидация токена"""
        try:
            response = requests.post(f"{self.base_url}/auth/logout", headers=self._get_headers(), timeout=self.timeout)
            self.access_token = None
            return response.status_code == 200
        except:
            return False

    def get_current_user(self) -> Optional[Dict]:
        """Получение информации о текущем авторизованном пользователе"""
        try:
            response = requests.get(
                f"{self.base_url}/auth/session/me",
                headers=self._get_headers(),
                timeout=self.timeout
            )
            if response.status_code == 200:
                return response.json()
            return None
        except Exception as e:
            print(f"Get current user error: {e}")
            return None

    def change_password(self, old_password: str, new_password: str) -> bool:
        """Смена пароля текущего пользователя"""
        try:
            response = requests.post(
                f"{self.base_url}/auth/session/change-password",
                params={"old_password": old_password, "new_password": new_password},
                headers=self._get_headers(),
                timeout=self.timeout
            )
            return response.status_code == 200
        except:
            return False

    # ==================== Пользователи ====================

    def get_users(self) -> List[Dict]:
        """Получение списка всех пользователей"""
        try:
            response = requests.get(
                f"{self.base_url}/users/",
                headers=self._get_headers(),
                timeout=self.timeout
            )
            if response.status_code == 200:
                return response.json()
            return []
        except Exception as e:
            print(f"Get users error: {e}")
            return []

    def get_user(self, user_id: int) -> Optional[Dict]:
        """Получение информации о конкретном пользователе по ID"""
        try:
            response = requests.get(
                f"{self.base_url}/users/{user_id}",
                headers=self._get_headers(),
                timeout=self.timeout
            )
            if response.status_code == 200:
                return response.json()
            return None
        except Exception as e:
            print(f"Get user error: {e}")
            return None

    def create_user(self, user_data: Dict) -> Optional[Dict]:
        """Создание нового пользователя (требует прав администратора)"""
        try:
            response = requests.post(f"{self.base_url}/users/", json=user_data, headers=self._get_headers(), timeout=self.timeout)
            if response.status_code == 201:
                return response.json()
            return None
        except Exception as e:
            print(f"Create user error: {e}")
            return None

    def update_user(self, user_id: int, user_data: Dict) -> Optional[Dict]:
        """Обновление данных пользователя"""
        try:
            update_data = user_data.copy()
            if 'password' in update_data and not update_data['password']:
                del update_data['password']
            if 'confirm_password' in update_data:
                del update_data['confirm_password']
            if 'old_password' in update_data:
                del update_data['old_password']

            response = requests.put(f"{self.base_url}/users/{user_id}", json=update_data, headers=self._get_headers(), timeout=self.timeout)
            if response.status_code == 200:
                return response.json()
            return None
        except Exception as e:
            print(f"Update user error: {e}")
            return None

    def update_own_profile(self, user_data: Dict) -> Optional[Dict]:
        """Обновление собственного профиля (без прав администратора)"""
        try:
            update_data = user_data.copy()
            update_data.pop('role_names', None)
            update_data.pop('is_active', None)
            update_data.pop('login', None)
            if 'password' in update_data and not update_data['password']:
                del update_data['password']

            response = requests.put(f"{self.base_url}/users/profile/me", json=update_data, headers=self._get_headers(), timeout=self.timeout)
            if response.status_code == 200:
                return response.json()
            return None
        except Exception as e:
            print(f"Update own profile error: {e}")
            return None

    def delete_user(self, user_id: int) -> bool:
        """Удаление пользователя (требует прав администратора)"""
        try:
            response = requests.delete(f"{self.base_url}/users/{user_id}", headers=self._get_headers(), timeout=self.timeout)
            return response.status_code == 204
        except Exception as e:
            print(f"Delete user error: {e}")
            return False

    # ==================== Ключи ====================

    def get_keys(self) -> List[Dict]:
        """Получение списка всех ключей"""
        try:
            response = requests.get(f"{self.base_url}/keys/", headers=self._get_headers(), timeout=self.timeout)
            if response.status_code == 200:
                return response.json()
            return []
        except:
            return []

    def get_key_history(self, key_id: int) -> List[Dict]:
        """Получение истории операций с ключом"""
        try:
            response = requests.get(f"{self.base_url}/keys/{key_id}/history", headers=self._get_headers(), timeout=self.timeout)
            if response.status_code == 200:
                return response.json()
            return []
        except:
            return []

    def issue_key(self, key_id: int) -> bool:
        """Выдача ключа пользователю"""
        try:
            response = requests.post(f"{self.base_url}/keys/{key_id}/issue", headers=self._get_headers(), timeout=self.timeout)
            return response.status_code == 200
        except:
            return False

    def return_key(self, key_id: int) -> bool:
        """Возврат ключа"""
        try:
            response = requests.post(f"{self.base_url}/keys/{key_id}/return", headers=self._get_headers(), timeout=self.timeout)
            return response.status_code == 200
        except:
            return False

    # ==================== Питание ====================

    def get_meal_balance(self, user_id: int) -> float:
        """Получение баланса питания пользователя"""
        try:
            response = requests.get(f"{self.base_url}/meal/balance/{user_id}", headers=self._get_headers(), timeout=self.timeout)
            if response.status_code == 200:
                return response.json().get("balance", 0)
            return 0
        except Exception as e:
            print(f"Get meal balance error: {e}")
            return 0

    def topup_meal(self, user_id: int, amount: float, description: str = None) -> bool:
        """Пополнение баланса питания"""
        data = {"student_id": user_id, "amount": amount}
        if description:
            data["description"] = description
        try:
            response = requests.post(f"{self.base_url}/meal/topup", json=data, headers=self._get_headers(), timeout=self.timeout)
            return response.status_code == 200
        except:
            return False

    def withdraw_meal(self, user_id: int, amount: float, description: str = None) -> bool:
        """Списание средств с баланса питания"""
        data = {"student_id": user_id, "amount": amount}
        if description:
            data["description"] = description
        try:
            response = requests.post(f"{self.base_url}/meal/withdraw", json=data, headers=self._get_headers(), timeout=self.timeout)
            return response.status_code == 200
        except:
            return False

    def get_meal_transactions(self, user_id: int, limit: int = 50) -> List[Dict]:
        """Получение истории транзакций питания пользователя"""
        try:
            response = requests.get(f"{self.base_url}/meal/transactions/{user_id}", params={"limit": limit}, headers=self._get_headers(), timeout=self.timeout)
            if response.status_code == 200:
                return response.json()
            return []
        except:
            return []

    def get_today_menu(self) -> Dict:
        """Получение меню на сегодня"""
        try:
            response = requests.get(f"{self.base_url}/meal/menu/today", headers=self._get_headers(), timeout=self.timeout)
            if response.status_code == 200:
                return response.json()
            return {}
        except:
            return {}

    def get_all_menus(self) -> List[Dict]:
        """Получение всего меню питания на неделю"""
        try:
            response = requests.get(f"{self.base_url}/meal/menu", headers=self._get_headers(), timeout=self.timeout)
            if response.status_code == 200:
                return response.json()
            return []
        except Exception as e:
            print(f"Get all menus error: {e}")
            return []

    def update_menu(self, day_of_week: int, menu_data: Dict) -> Optional[Dict]:
        """Обновление меню на указанный день недели"""
        try:
            menus = self.get_all_menus()
            existing = next((m for m in menus if m.get("day_of_week") == day_of_week), None)

            if existing:
                response = requests.put(f"{self.base_url}/meal/menu/{existing.get('id')}", json=menu_data, headers=self._get_headers(), timeout=self.timeout)
            else:
                response = requests.post(f"{self.base_url}/meal/menu", json=menu_data, headers=self._get_headers(), timeout=self.timeout)

            if response.status_code in [200, 201]:
                return response.json()
            return None
        except Exception as e:
            print(f"Update menu error: {e}")
            return None

    # ==================== Библиотека ====================

    def get_books(self) -> List[Dict]:
        """Получение списка всех книг в библиотеке"""
        try:
            response = requests.get(f"{self.base_url}/library/books", headers=self._get_headers(), timeout=self.timeout)
            if response.status_code == 200:
                return response.json()
            return []
        except:
            return []

    def get_my_books(self, user_id: int) -> List[Dict]:
        """Получение списка книг, выданных пользователю"""
        try:
            response = requests.get(f"{self.base_url}/library/loans/user/{user_id}", headers=self._get_headers(), timeout=self.timeout)
            if response.status_code == 200:
                return response.json()
            return []
        except:
            return []

    def issue_book(self, book_id: int, user_id: int, deadline: str = None) -> Optional[Dict]:
        """Выдача книги пользователю"""
        data = {"book_id": book_id, "user_id": user_id}
        if deadline:
            data["deadline"] = deadline
        try:
            response = requests.post(f"{self.base_url}/library/loans", json=data, headers=self._get_headers(), timeout=self.timeout)
            if response.status_code == 200:
                return response.json()
            return None
        except:
            return None

    def return_book(self, loan_id: int) -> bool:
        """Возврат книги в библиотеку"""
        try:
            response = requests.post(f"{self.base_url}/library/loans/return", json={"loan_id": loan_id}, headers=self._get_headers(), timeout=self.timeout)
            return response.status_code == 200
        except:
            return False

    def add_book(self, book_data: Dict) -> Optional[Dict]:
        """Добавление новой книги в библиотеку"""
        try:
            response = requests.post(f"{self.base_url}/library/books", json=book_data, headers=self._get_headers(), timeout=self.timeout)
            if response.status_code == 201:
                return response.json()
            return None
        except:
            return None

    # ==================== QR-коды ====================

    def generate_qr(self, purpose: str = "attendance") -> Optional[Dict]:
        """Генерация QR-кода для указанной цели"""
        try:
            response = requests.post(f"{self.base_url}/qrcode/generate", json={"purpose": purpose}, headers=self._get_headers(), timeout=self.timeout)
            if response.status_code == 200:
                return response.json()
            return None
        except Exception as e:
            print(f"Generate QR error: {e}")
            return None

    def scan_qr(self, qr_data: str, purpose: str = "attendance") -> Optional[Dict]:
        """Сканирование QR-кода и обработка результата"""
        try:
            response = requests.post(f"{self.base_url}/qrcode/scan", json={"qr_data": qr_data, "purpose": purpose}, headers=self._get_headers(), timeout=self.timeout)
            if response.status_code == 200:
                return response.json()
            return None
        except:
            return None

    # ==================== Уведомления ====================

    def get_notifications(self, unread_only: bool = False) -> List[Dict]:
        """Получение уведомлений текущего пользователя"""
        try:
            response = requests.get(f"{self.base_url}/notifications/me", params={"unread_only": unread_only} if unread_only else None, headers=self._get_headers(), timeout=self.timeout)
            if response.status_code == 200:
                return response.json()
            return []
        except Exception as e:
            print(f"Get notifications error: {e}")
            return []

    def mark_notification_read(self, notification_id: int) -> bool:
        """Отметка уведомления как прочитанного"""
        try:
            response = requests.patch(f"{self.base_url}/notifications/{notification_id}/read", headers=self._get_headers(), timeout=self.timeout)
            return response.status_code == 200
        except:
            return False

    def mark_all_notifications_read(self) -> bool:
        """Отметка всех уведомлений как прочитанных"""
        try:
            response = requests.post(f"{self.base_url}/notifications/me/mark-all-read", headers=self._get_headers(), timeout=self.timeout)
            return response.status_code == 200
        except:
            return False

    def create_notification(self, user_id: int, notif_type: str, message: str) -> Optional[Dict]:
        """Создать уведомление для пользователя"""
        try:
            response = requests.post(
                f"{self.base_url}/notifications",
                json={
                    "user_id": user_id,
                    "type": notif_type,
                    "message": message
                },
                headers=self._get_headers(),
                timeout=self.timeout
            )
            print(f"POST /notifications -> {response.status_code}")
            if response.status_code == 200:
                return response.json()
            else:
                print(f"Ошибка: {response.status_code} - {response.text}")
                return None
        except Exception as e:
            print(f"Ошибка создания уведомления: {e}")
            return None

    # ==================== Классы ====================

    def get_classes_list(self) -> List[Dict]:
        """Получение списка всех классов"""
        try:
            response = requests.get(f"{self.base_url}/classes/list", headers=self._get_headers(), timeout=self.timeout)
            if response.status_code == 200:
                return response.json()
            return []
        except Exception as e:
            print(f"Get classes list error: {e}")
            return []

    def get_class_students(self, class_id: int) -> List[Dict]:
        """Получение списка учеников класса"""
        try:
            response = requests.get(f"{self.base_url}/classes/{class_id}/students", headers=self._get_headers(), timeout=self.timeout)
            if response.status_code == 200:
                return response.json()
            return []
        except:
            return []

    def create_class(self, class_data: Dict) -> Optional[Dict]:
        """Создание нового класса"""
        try:
            response = requests.post(f"{self.base_url}/classes", json=class_data, headers=self._get_headers(), timeout=self.timeout)
            if response.status_code == 201:
                return response.json()
            return None
        except:
            return None

    def update_class(self, class_id: int, class_data: Dict) -> Optional[Dict]:
        """Обновление информации о классе"""
        try:
            response = requests.put(f"{self.base_url}/classes/{class_id}", json=class_data, headers=self._get_headers(), timeout=self.timeout)
            if response.status_code == 200:
                return response.json()
            return None
        except:
            return None

    def delete_class(self, class_id: int) -> bool:
        """Удаление класса по ID"""
        try:
            response = requests.delete(
                f"{self.base_url}/classes/{class_id}",
                headers=self._get_headers(),
                timeout=self.timeout
            )
            print(f"DELETE /classes/{class_id} -> {response.status_code}")
            return response.status_code == 204
        except Exception as e:
            print(f"Delete class error: {e}")
            return False

    # ==================== Предметы ====================

    def get_subjects(self) -> List[Dict]:
        """Получение списка всех учебных предметов"""
        try:
            response = requests.get(f"{self.base_url}/subjects/", headers=self._get_headers(), timeout=self.timeout)
            if response.status_code == 200:
                return response.json()
            return []
        except Exception as e:
            print(f"Get subjects error: {e}")
            return []

    # ==================== Кабинеты ====================

    def get_rooms(self) -> List[Dict]:
        """Получение списка всех кабинетов"""
        try:
            response = requests.get(f"{self.base_url}/rooms/", headers=self._get_headers(), timeout=self.timeout)
            if response.status_code == 200:
                return response.json()
            return []
        except Exception as e:
            print(f"Get rooms error: {e}")
            return []

    # ==================== Расписание ====================

    def get_schedule(self, class_id: int = None, teacher_id: int = None, day_of_week: int = None) -> List[Dict]:
        """Получение расписания для класса или учителя"""
        try:
            if class_id:
                url = f"{self.base_url}/schedule/schedule/class/{class_id}"
                params = {}
                if day_of_week:
                    params["day_of_week"] = day_of_week
                response = requests.get(url, params=params, headers=self._get_headers(), timeout=self.timeout)
                if response.status_code == 200:
                    return response.json() if isinstance(response.json(), list) else []
                return []
            elif teacher_id:
                url = f"{self.base_url}/schedule/schedule/teacher/{teacher_id}"
                params = {}
                if day_of_week:
                    params["day_of_week"] = day_of_week
                response = requests.get(url, params=params, headers=self._get_headers(), timeout=self.timeout)
                if response.status_code == 200:
                    return response.json() if isinstance(response.json(), list) else []
                return []
            return []
        except Exception as e:
            print(f"Get schedule error: {e}")
            return []

    def create_schedule(self, schedule_data: Dict) -> Optional[Dict]:
        """Создание нового урока в расписании"""
        try:
            response = requests.post(f"{self.base_url}/schedule/schedule/", json=schedule_data, headers=self._get_headers(), timeout=self.timeout)
            if response.status_code == 201:
                return response.json()
            return None
        except:
            return None

    def update_schedule(self, schedule_id: int, schedule_data: Dict) -> Optional[Dict]:
        """Обновление существующего урока"""
        try:
            response = requests.put(f"{self.base_url}/schedule/schedule/{schedule_id}", json=schedule_data, headers=self._get_headers(), timeout=self.timeout)
            if response.status_code == 200:
                return response.json()
            return None
        except:
            return None

    def delete_schedule(self, schedule_id: int) -> bool:
        """Удаление урока из расписания"""
        try:
            response = requests.delete(f"{self.base_url}/schedule/schedule/{schedule_id}", headers=self._get_headers(), timeout=self.timeout)
            return response.status_code == 204
        except:
            return False

    def check_schedule_conflicts(self, schedule_data: Dict) -> Dict:
        """Проверка конфликтов в расписании"""
        try:
            response = requests.post(f"{self.base_url}/schedule/schedule/check-conflicts", json=schedule_data, headers=self._get_headers(), timeout=self.timeout)
            if response.status_code == 200:
                return response.json()
            return {"has_conflicts": False, "conflicts": []}
        except Exception as e:
            print(f"Check schedule conflicts error: {e}")
            return {"has_conflicts": False, "conflicts": []}

    # ==================== Учителя и предметы ====================

    def get_teacher_subjects(self, teacher_id: int) -> List[int]:
        """Получение ID предметов, которые ведет учитель"""
        try:
            response = requests.get(f"{self.base_url}/teachers/{teacher_id}/subjects", headers=self._get_headers(), timeout=self.timeout)
            if response.status_code == 200:
                return response.json()
            return []
        except Exception as e:
            print(f"Get teacher subjects error: {e}")
            return []

    def get_teachers_by_subject(self, subject_id: int) -> List[Dict]:
        """Получение списка учителей, ведущих указанный предмет"""
        try:
            response = requests.get(f"{self.base_url}/subjects/{subject_id}/teachers", headers=self._get_headers(), timeout=self.timeout)
            if response.status_code == 200:
                return response.json()
            return []
        except Exception as e:
            print(f"Get teachers by subject error: {e}")
            return []

    # ==================== Отчеты ====================

    def get_progress_report(self, class_id: int = None) -> List[Dict]:
        """Получение отчета по успеваемости"""
        try:
            params = {}
            if class_id:
                params["class_id"] = class_id
            response = requests.get(f"{self.base_url}/reports/progress", params=params, headers=self._get_headers(), timeout=self.timeout)
            if response.status_code == 200:
                return response.json()
            return []
        except:
            return []

    def get_attendance_report(self, class_id: int = None, period: int = 0) -> List[Dict]:
        """Получение отчета по посещаемости"""
        try:
            params = {}
            if class_id:
                params["class_id"] = class_id
            params["period"] = period
            response = requests.get(f"{self.base_url}/reports/attendance", params=params, headers=self._get_headers(), timeout=self.timeout)
            if response.status_code == 200:
                return response.json()
            return []
        except:
            return []

    # ==================== Документы ====================

    def get_documents(self) -> List[Dict]:
        """Получение списка документов"""
        try:
            response = requests.get(f"{self.base_url}/documents/", headers=self._get_headers(), timeout=self.timeout)
            if response.status_code == 200:
                return response.json()
            return []
        except:
            return []

    def upload_document(self, file_path: str, description: str = "") -> Optional[Dict]:
        """Загрузка документа на сервер"""
        try:
            from pathlib import Path
            with open(file_path, 'rb') as f:
                filename = Path(file_path).name
                files = {'file': (filename, f, 'application/octet-stream')}
                data = {'description': description}
                response = requests.post(f"{self.base_url}/documents/upload", files=files, data=data, headers={"Authorization": f"Bearer {self.access_token}"}, timeout=self.timeout)
                if response.status_code == 200:
                    return response.json()
                return None
        except:
            return None

    def delete_document(self, document_id: int) -> bool:
        """Удаление документа по ID"""
        try:
            response = requests.delete(f"{self.base_url}/documents/{document_id}", headers=self._get_headers(), timeout=self.timeout)
            return response.status_code == 200
        except:
            return False

    def download_document(self, document_id: int, save_path: str = None) -> Optional[str]:
        """Скачивание документа с сервера"""
        try:
            response = requests.get(f"{self.base_url}/documents/download/{document_id}", headers={"Authorization": f"Bearer {self.access_token}"}, stream=True, timeout=self.timeout)
            if response.status_code == 200:
                if save_path is None:
                    save_path, _ = QFileDialog.getSaveFileName(None, "Save file", f"document_{document_id}", "All files (*.*)")
                    if not save_path:
                        return None
                with open(save_path, 'wb') as f:
                    for chunk in response.iter_content(chunk_size=8192):
                        f.write(chunk)
                return save_path
            return None
        except:
            return None

    # ==================== Оценки ====================

    def get_grades(self, student_id: int) -> List[Dict]:
        """Получение оценок ученика"""
        try:
            response = requests.get(f"{self.base_url}/grades/grades/student/{student_id}", headers=self._get_headers(), timeout=self.timeout)
            if response.status_code == 200:
                return response.json()
            return []
        except:
            return []

    # ==================== Посещаемость ====================

    def get_today_attendance_stats(self) -> Dict:
        """Получение статистики посещаемости за сегодня"""
        try:
            response = requests.get(f"{self.base_url}/attendance/today-stats", headers=self._get_headers(), timeout=self.timeout)
            if response.status_code == 200:
                return response.json()
            print(f"get_today_attendance_stats вернул {response.status_code}")
            return {"total": 0, "entered": 0, "exited": 0, "currently_inside": 0}
        except Exception as e:
            print(f"Get attendance stats error: {e}")
            return {"total": 0, "entered": 0, "exited": 0, "currently_inside": 0}

    def get_attendance_history(self, user_id: int = None, limit: int = 50) -> List[Dict]:
        """Получение истории посещаемости пользователя"""
        try:
            params = {"limit": limit}
            if user_id:
                params["user_id"] = user_id
            response = requests.get(f"{self.base_url}/attendance/history", params=params, headers=self._get_headers(), timeout=self.timeout)
            if response.status_code == 200:
                return response.json()
            return []
        except:
            return []

    # ==================== Дополнительная информация ====================

    def get_student_info(self, user_id: int) -> Optional[Dict]:
        """Получение информации об ученике"""
        try:
            response = requests.get(f"{self.base_url}/students/{user_id}", headers=self._get_headers(), timeout=self.timeout)
            if response.status_code == 200:
                return response.json()
            return None
        except:
            return None

    def get_teacher_info(self, user_id: int) -> Optional[Dict]:
        """Получение информации об учителе"""
        try:
            response = requests.get(f"{self.base_url}/teachers/{user_id}", headers=self._get_headers(), timeout=self.timeout)
            if response.status_code == 200:
                return response.json()
            return None
        except:
            return None

    def get_my_class(self, teacher_id: int) -> Optional[Dict]:
        """Получение информации о классе, где учитель - классный руководитель"""
        try:
            response = requests.get(f"{self.base_url}/teachers/{teacher_id}/class", headers=self._get_headers(), timeout=self.timeout)
            if response.status_code == 200:
                return response.json()
            return None
        except:
            return None

    def get_parent_children(self, user_id: int) -> List[Dict]:
        """Получение списка детей родителя"""
        try:
            response = requests.get(f"{self.base_url}/parents/{user_id}/children", headers=self._get_headers(), timeout=self.timeout)
            if response.status_code == 200:
                return response.json()
            return []
        except:
            return []

    # ==================== Домашние задания ====================

    def get_homeworks(self, class_id: int = None, student_id: int = None) -> List[Dict]:
        """Получение домашних заданий для класса или ученика"""
        # TODO: Добавить эндпоинт на сервере
        return []


api_client = APIClient()