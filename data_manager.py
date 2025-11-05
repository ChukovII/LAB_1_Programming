# data_manager.py
import json
import xml.etree.ElementTree as ET
from xml.dom import minidom
from typing import Dict, Optional, List

# Импорты на верхнем уровне
import models
from exceptions import DataValidationError


class DataManager:
    def __init__(self):
        self.storage: Dict[str, Dict[int, object]] = {}

    # --- НОВЫЙ ВСПОМОГАТЕЛЬНЫЙ МЕТОД (УНИФИЦИРОВАННЫЙ) ---
    @staticmethod
    def _get_primary_id_name(cls_name: str) -> str:
        """
        Возвращает правильное имя первичного ID, обрабатывая классы-исключения.
        (Идентично методу в BaseModel)
        """
        if cls_name == 'HistoryEntry':
            return 'history_id'
        elif cls_name == 'PaymentMethod':
            return 'method_id'
        elif cls_name == 'SubscriptionPlan':
            return 'plan_id'
        # Для всех остальных: User, Movie, Genre, Actor, Review...
        return f"{cls_name.lower()}_id"

    # --- НОВЫЙ ВСПОМОГАТЕЛЬНЫЙ МЕТОД (ДЛЯ RELINK) ---
    @staticmethod
    def _get_class_name_from_id_key(key: str) -> str:
        """Определяет имя класса из ключа ID/ID-списка (например, 'history_ids' -> 'HistoryEntry')."""

        base_name = ""
        if key.endswith('_ids'):
            base_name = key[:-4]  # Удаляем '_ids'
        elif key.endswith('_id'):
            base_name = key[:-3]  # Удаляем '_id'
        else:
            return ""

        # Обработка исключений, где Title-case не работает
        if base_name == 'history':
            return 'HistoryEntry'
        if base_name == 'reviewer':  # 'reviewer_id' -> 'User'
            return 'User'

        # Стандартное преобразование: 'genre' -> 'Genre'
        return base_name.title()

    # --- ИСПРАВЛЕННЫЙ МЕТОД ADD ---
    def add(self, obj: object):
        """Добавляет объект в хранилище, используя его ID, с учетом именований."""
        class_name = obj.__class__.__name__

        # Используем новый унифицированный helper
        id_attr_name = DataManager._get_primary_id_name(class_name)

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

    # --- ИСПРАВЛЕННЫЙ МЕТОД _RELINK_OBJECTS ---
    def _relink_objects(self, obj: object, obj_data: dict):
        """Восстанавливает объектные связи (заменяет ID на объекты) на Шаге 2."""
        for key, value in obj_data.items():

            # --- 1. Восстановление одиночных связей (genre_id, director_id) ---

            # ИСПОЛЬЗУЕМ ИСПРАВЛЕННЫЙ ВЫЗОВ
            primary_id_key = DataManager._get_primary_id_name(obj.__class__.__name__)

            if key.endswith('_id') and key != primary_id_key:

                target_class_name = DataManager._get_class_name_from_id_key(key)
                if not target_class_name: continue

                linked_obj = self.get(target_class_name, value)

                if linked_obj:
                    attr_name = key.replace('_id', '')  # 'genre_id' -> 'genre'
                    setattr(obj, attr_name, linked_obj)

            # --- 2. Восстановление списков (history_ids, reviews_ids, actors_ids) ---
            elif key.endswith('_ids') and isinstance(value, list):

                attr_name = key.replace('_ids', '')  # 'history_ids' -> 'history'
                target_class_name = DataManager._get_class_name_from_id_key(key)  # 'history_ids' -> 'HistoryEntry'
                if not target_class_name: continue

                linked_list = []
                for item_id in value:
                    linked_obj = self.get(target_class_name, item_id)
                    if linked_obj:
                        linked_list.append(linked_obj)

                if hasattr(obj, attr_name):
                    setattr(obj, attr_name, linked_list)

    # --- МЕТОДЫ СЕРИАЛИЗАЦИИ (БЕЗ ИЗМЕНЕНИЙ) ---
    def save_to_json(self, filepath: str):
        all_objects_data = [obj.to_dict() for obj in self._get_all_objects()]
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(all_objects_data, f, ensure_ascii=False, indent=4)

    def load_from_json(self, filepath: str):
        self.storage.clear()
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
        self._load_data(data)

    def save_to_xml(self, filepath: str):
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

    # --- ИСПРАВЛЕННЫЙ МЕТОД _LOAD_DATA ---
    def _load_data(self, data: list):
        # Шаг 1: Создаем все объекты без связей
        for item in data:
            class_name = item.get('__class__')
            if not class_name: continue
            cls = getattr(models, class_name, None)
            if not cls: continue

            # Используем унифицированный helper
            primary_id_name = DataManager._get_primary_id_name(class_name)

            init_args = {}
            for k, v in item.items():
                if k == primary_id_name:
                    init_args[k] = v
                # ИСПРАВЛЕННАЯ ЛОГИКА ФИЛЬТРАЦИИ (оставляем 'history', 'reviews' и т.д.)
                elif not k.endswith('_id') and not k.endswith('_ids') and k in cls.__init__.__code__.co_varnames:
                    init_args[k] = v

            try:
                obj = cls(**init_args)
                self.add(obj)
            except DataValidationError as e:
                print(f"Пропуск неверных данных: {e}")

        # Шаг 2: Восстанавливаем связи
        for item in data:
            class_name = item.get('__class__')
            if not class_name: continue

            # Используем унифицированный helper
            primary_id_name = DataManager._get_primary_id_name(class_name)

            obj_id = item.get(primary_id_name)
            if obj_id is None: continue

            obj = self.get(class_name, obj_id)
            if obj:
                self._relink_objects(obj, item)