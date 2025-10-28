# models/base_model.py
class BaseModel:
    """Базовый класс для всех моделей, содержащий логику конвертации в словарь."""

    def to_dict(self):
        """Преобразует атрибуты объекта в словарь для сериализации."""
        data = vars(self).copy()
        data['__class__'] = self.__class__.__name__

        # Обход атрибутов для обработки связей (замена объектов на ID)
        for key, value in list(data.items()):
            # 1. Обработка одиночных связей (один-к-одному)
            if hasattr(value, '__class__') and hasattr(value, f"{value.__class__.__name__.lower()}_id"):
                ref_id_name = f"{value.__class__.__name__.lower()}_id"
                data[f"{key}_id"] = getattr(value, ref_id_name)
                del data[key]

            # 2. Обработка списков (один-ко-многим)
            elif isinstance(value, list):
                new_list = []
                for item in value:
                    if hasattr(item, '__class__') and hasattr(item, f"{item.__class__.__name__.lower()}_id"):
                        ref_id_name = f"{item.__class__.__name__.lower()}_id"
                        new_list.append(getattr(item, ref_id_name))

                if new_list:
                    data[f"{key}_ids"] = new_list

                del data[key]

        return data