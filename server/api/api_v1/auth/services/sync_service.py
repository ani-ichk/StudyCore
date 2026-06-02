"""Сервис для синхронизации данных между клиентом и сервером"""
# ЗАЧЕМ ЭТО НУЖНО
from PyQt6.QtCore import QThread, pyqtSignal
from client.api_client import api_client


class SyncWorker(QThread):
    """Фоновый поток для синхронизации данных"""
    finished = pyqtSignal(object)
    error = pyqtSignal(str)

    def __init__(self, sync_type: str, data: dict = None):
        super().__init__()
        self.sync_type = sync_type
        self.data = data

    def run(self):
        try:
            if self.sync_type == "grades":
                result = api_client.get_grades(self.data.get("student_id"))
            elif self.sync_type == "schedule":
                result = api_client.get_schedule(
                    self.data.get("class_id"),
                    self.data.get("day_of_week")
                )
            elif self.sync_type == "notifications":
                result = api_client.get_notifications()
            elif self.sync_type == "meal_balance":
                result = api_client.get_meal_balance(self.data.get("student_id"))
            else:
                result = None

            self.finished.emit(result)
        except Exception as e:
            self.error.emit(str(e))


class SyncService:
    """Сервис синхронизации"""

    @staticmethod
    def sync_grades(student_id, callback):
        worker = SyncWorker("grades", {"student_id": student_id})
        worker.finished.connect(callback)
        worker.start()
        return worker

    @staticmethod
    def sync_schedule(class_id, day_of_week, callback):
        worker = SyncWorker("schedule", {"class_id": class_id, "day_of_week": day_of_week})
        worker.finished.connect(callback)
        worker.start()
        return worker

    @staticmethod
    def sync_notifications(callback):
        worker = SyncWorker("notifications")
        worker.finished.connect(callback)
        worker.start()
        return worker