class BaseModel:

    @staticmethod
    def _get_primary_id_name(cls_name: str) -> str:
        if cls_name == 'HistoryEntry':
            return 'history_id'
        elif cls_name == 'PaymentMethod':
            return 'method_id'
        elif cls_name == 'SubscriptionPlan':
            return 'plan_id'
        return f"{cls_name.lower()}_id"

    def to_dict(self):
        data = vars(self).copy()
        data['__class__'] = self.__class__.__name__

        for key, value in list(data.items()):

            #Обработка одиночных связей (One-to-One)
            if isinstance(value, BaseModel):

                cls_name = value.__class__.__name__
                ref_id_name = BaseModel._get_primary_id_name(cls_name)

                if hasattr(value, ref_id_name):
                    data[f"{key}_id"] = getattr(value, ref_id_name)
                    del data[key]

            #Обработка списков (One-to-Many)
            elif isinstance(value, list):
                new_list = []
                for item in value:
                    if isinstance(item, BaseModel):
                        cls_name = item.__class__.__name__
                        ref_id_name = BaseModel._get_primary_id_name(cls_name)

                        if hasattr(item, ref_id_name): # (HistoryEntry, 'history_id') -> True
                            new_list.append(getattr(item, ref_id_name))

                if new_list:
                    data[f"{key}_ids"] = new_list  # -> "history_ids": [1]

                del data[key]

        return data