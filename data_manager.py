# data_manager.py
import json
import xml.etree.ElementTree as ET
from xml.dom import minidom
from typing import Dict, Optional, List

# Импорты на верхнем уровне - АБСОЛЮТНЫЕ
# Импортируем сам модуль models, а не из него
import models
from exceptions import DataValidationError


class DataManager:
    def __init__(self):
        self.storage: Dict[str, Dict[int, object]] = {}

    def add(self, obj: object):
        """Добавляет объект в хранилище, используя его ID, с учетом именований."""
        class_name = obj.__class__.__name__

        # Определяем имя ID атрибута, учитывая многословные имена классов
        if class_name == 'HistoryEntry':
            id_attr_name = 'history_id'
        elif class_name == 'PaymentMethod':
            id_attr_name = 'method_id'
        elif class_name == 'SubscriptionPlan':
            id_attr_name = 'plan_id'  # Также исправляем для SubscriptionPlan
        else:
            # Для остальных: User, Movie, Genre, Actor, etc.
            id_attr_name = f"{class_name.lower()}_id"

        # Пытаемся получить ID по определенному имени
        try:
            obj_id = getattr(obj, id_attr_name)
        except AttributeError:
            raise AttributeError(
                f"Класс {class_name} не имеет ожидаемого ID атрибута '{id_attr_name}'. "
                f"Проверьте определение класса."
            )

        if class_name not in self.storage:
            self.storage[class_name] = {}
        self.storage[class_name][obj_id] = obj

    def get(self, class_name: str, obj_id: int) -> Optional[object]:
        """Получает объект по имени класса и ID."""
        return self.storage.get(class_name, {}).get(obj_id)

    def _get_all_objects(self) -> List[object]:
        """Возвращает плоский список всех объектов из хранилища."""
        all_objs = []
        for class_storage in self.storage.values():
            all_objs.extend(list(class_storage.values()))
        return all_objs

    # Поскольку to_dict теперь в BaseModel, мы его здесь не дублируем

    def _relink_objects(self, obj: object, obj_data: dict):
        """Восстанавливает связи между объектами после десериализации."""

        for key, value in obj_data.items():
            if key.endswith('_id') and key != f"{obj.__class__.__name__.lower()}_id":
                # Одиночная связь (например, movie.director_id)
                # target_class_name должен быть в единственном числе и с заглавной буквы
                target_class_name = key.replace('_id', '').title()
                linked_obj = self.get(target_class_name, value)

                if linked_obj:
                    setattr(obj, key.replace('_id', ''), linked_obj)

            elif key.endswith('_ids'):
                # Множественная связь (например, movie.actor_ids)
                target_class_name = key.replace('_ids', '').title()
                linked_list = []
                for item_id in value:
                    linked_obj = self.get(target_class_name, item_id)
                    if linked_obj:
                        linked_list.append(linked_obj)

                if linked_list:
                    setattr(obj, key.replace('_ids', ''), linked_list)

    # --- JSON СЕРИАЛИЗАЦИЯ/ДЕСЕРИАЛИЗАЦИЯ ---
    def save_to_json(self, filepath: str):
        """Сохраняет все объекты в JSON файл, используя метод to_dict() модели."""
        # Убедитесь, что все объекты унаследованы от BaseModel с методом to_dict
        all_objects_data = [obj.to_dict() for obj in self._get_all_objects()]
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(all_objects_data, f, ensure_ascii=False, indent=4)

    def load_from_json(self, filepath: str):
        """Загружает объекты из JSON файла и восстанавливает связи."""
        self.storage.clear()

        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)

        self._load_data(data)

    # --- XML СЕРИАЛИЗАЦИЯ/ДЕСЕРИАЛИЗАЦИЯ ---
    def save_to_xml(self, filepath: str):
        """Сохраняет все объекты в XML файл."""
        root = ET.Element("data")
        all_objects_data = [obj.to_dict() for obj in self._get_all_objects()]

        for obj_data in all_objects_data:
            class_name = obj_data.pop('__class__')
            element = ET.Element(class_name)
            for key, val in obj_data.items():
                child = ET.SubElement(element, key)
                child.text = str(val) if not isinstance(val, list) else json.dumps(val)
            root.append(element)

        xml_str = minidom.parseString(ET.tostring(root)).toprettyxml(indent="   ")
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(xml_str)

    def load_from_xml(self, filepath: str):
        """Загружает объекты из XML файла и восстанавливает связи."""
        self.storage.clear()
        tree = ET.parse(filepath)
        root = tree.getroot()

        data = []
        for element in root:
            item = {'__class__': element.tag}
            for child in element:
                try:
                    if child.text and child.text.startswith('[') and child.text.endswith(']'):
                        item[child.tag] = json.loads(child.text.replace("'", '"'))
                    else:
                        item[child.tag] = float(child.text) if '.' in child.text else int(child.text)
                except (ValueError, TypeError, AttributeError, json.JSONDecodeError):
                    item[child.tag] = child.text
            data.append(item)

        self._load_data(data)

    def _load_data(self, data: list):
        # Шаг 1: Создаем все объекты без связей
        for item in data:
            class_name = item.get('__class__')
            if not class_name: continue

            cls = getattr(models, class_name, None)
            if not cls: continue

            # Определяем имя первичного ID для этого класса
            primary_id_name = f"{class_name.lower()}_id"
            if class_name == 'HistoryEntry':
                primary_id_name = 'history_id'
            elif class_name == 'PaymentMethod':
                primary_id_name = 'method_id'
            elif class_name == 'SubscriptionPlan':
                primary_id_name = 'plan_id'

            init_args = {}
            for k, v in item.items():
                # 1. Если ключ является первичным ID (например, user_id), добавляем его.
                if k == primary_id_name:
                    init_args[k] = v

                # 2. Если ключ не является ID или списком ID и присутствует в конструкторе, добавляем его.
                elif not k.endswith('_id') and not k.endswith('_ids') and k in cls.__init__.__code__.co_varnames:
                    init_args[k] = v

            try:
                obj = cls(**init_args)
                self.add(obj)
            except DataValidationError as e:
                print(f"Пропуск неверных данных: {e}")

        # Шаг 2: Восстанавливаем связи (остается без изменений)
        for item in data:
            class_name = item.get('__class__')
            if not class_name: continue

            # Повторно определяем primary_id_name для поиска объекта
            primary_id_name = f"{class_name.lower()}_id"
            if class_name == 'HistoryEntry':
                primary_id_name = 'history_id'
            elif class_name == 'PaymentMethod':
                primary_id_name = 'method_id'
            elif class_name == 'SubscriptionPlan':
                primary_id_name = 'plan_id'

            obj_id = item.get(primary_id_name)
            if obj_id is None: continue

            obj = self.get(class_name, obj_id)
            if obj:
                self._relink_objects(obj, item)