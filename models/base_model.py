# models/base_model.py
class BaseModel:
    """Базовый класс для всех моделей, содержащий логику конвертации в словарь."""

    @staticmethod
    def _get_primary_id_name(cls_name: str) -> str:
        """
        Возвращает правильное имя первичного ID, обрабатывая классы-исключения.
        (Эта логика должна быть идентична той, что в DataManager)
        """
        if cls_name == 'HistoryEntry':
            return 'history_id'
        elif cls_name == 'PaymentMethod':
            return 'method_id'
        elif cls_name == 'SubscriptionPlan':
            return 'plan_id'
        # Для всех остальных: User, Movie, Genre, Actor, Review...
        return f"{cls_name.lower()}_id"

    def to_dict(self):
        """Преобразут атрибуты объекта в словарь для сериализации."""
        data = vars(self).copy()
        data['__class__'] = self.__class__.__name__

        # Обход атрибутов для обработки связей (замена объектов на ID)
        for key, value in list(data.items()):

            # 1. Обработка одиночных связей (One-to-One)
            # ФИКС: Проверяем, что это наша модель (отфильтровываем int, str, None)
            if isinstance(value, BaseModel):

                cls_name = value.__class__.__name__
                # Используем helper-метод для получения ПРАВИЛЬНОГО имени ID
                ref_id_name = BaseModel._get_primary_id_name(cls_name)

                if hasattr(value, ref_id_name):
                    data[f"{key}_id"] = getattr(value, ref_id_name)
                    del data[key]

            # 2. Обработка списков (One-to-Many)
            elif isinstance(value, list):
                new_list = []
                for item in value:
                    # ФИКС: Проверяем, что элемент списка — это наша модель
                    if isinstance(item, BaseModel):

                        cls_name = item.__class__.__name__
                        # Используем helper-метод для получения ПРАВИЛЬНОГО имени ID
                        ref_id_name = BaseModel._get_primary_id_name(cls_name)

                        # (HistoryEntry, 'history_id') -> True
                        if hasattr(item, ref_id_name):
                            new_list.append(getattr(item, ref_id_name))

                if new_list:
                    data[f"{key}_ids"] = new_list  # -> "history_ids": [1]

                del data[key]

        return data