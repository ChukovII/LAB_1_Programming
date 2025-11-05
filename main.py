# main.py
from models import (User, Movie, Genre, Director, Actor, HistoryEntry, Review, RecommendationSystem, PaymentMethod)
from data_manager import DataManager
from exceptions import DataValidationError


def main():
    print("--- 1. Создание объектов ---")
    try:
        user1 = User(user_id=1, name="John Doe")
        user2 = User(user_id=2, name="Jane Smith")
        genre_action = Genre(genre_id=1, name="Action")
        director_cameron = Director(director_id=1, full_name="James Cameron")
        actor_arnold = Actor(actor_id=1, full_name="Arnold Schwarzenegger")
        movie1 = Movie(movie_id=1, title="Terminator", genre=genre_action, director=director_cameron)
        movie2 = Movie(movie_id=2, title="True Lies", genre=genre_action, director=director_cameron)

        # Установка связей "один-ко-многим"
        movie1.actors.append(actor_arnold)
        movie2.actors.append(actor_arnold)

        history1 = HistoryEntry(history_id=1, movie=movie1, watched_at="2025-10-21")
        user1.history.append(history1)

        review1 = Review(review_id=1, text="Great movie!", rating=5.0, reviewer=user1)
        movie1.reviews.append(review1)

    except DataValidationError as e:
        print(f"Ошибка при создании объектов: {e}")
        return

    print("Объекты успешно созданы.")

    manager = DataManager()
    all_objects = [user1, user2, genre_action, director_cameron, actor_arnold, movie1, movie2, history1, review1]
    for obj in all_objects:
        manager.add(obj)

    print("\n--- 2. Сериализация в JSON и XML ---")
    json_filepath = "data.json"
    xml_filepath = "data.xml"

    manager.save_to_json(json_filepath)
    print(f" Данные сохранены в {json_filepath}")

    manager.save_to_xml(xml_filepath)
    print(f" Данные сохранены в {xml_filepath}")

    print("\n--- 3. Десериализация и проверка ---")

    # Загрузка из JSON
    manager_from_json = DataManager()
    manager_from_json.load_from_json(json_filepath)
    print("Загрузка из JSON...")
    loaded_user1_json = manager_from_json.get("User", 1)
    if loaded_user1_json and loaded_user1_json.history:
        watched_movie = loaded_user1_json.history[0].movie
        print(f"  [JSON] Пользователь '{loaded_user1_json.name}' смотрел '{watched_movie.title}'.")
        print(f"  [JSON] Режиссер: '{watched_movie.director.full_name}'.")

    # Загрузка из XML
    manager_from_xml = DataManager()
    manager_from_xml.load_from_xml(xml_filepath)  # <--- ВОТ ЗАГРУЗKA XML
    print("Загрузка из XML...")
    loaded_movie1_xml = manager_from_xml.get("Movie", 1)
    if loaded_movie1_xml and loaded_movie1_xml.reviews:
        reviewer_name = loaded_movie1_xml.reviews[0].reviewer.name
        print(f"  [XML] Отзыв на фильм '{loaded_movie1_xml.title}' оставил пользователь '{reviewer_name}'.")

    print("\n--- 4. Демонстрация рекомендательной системы ---")
    all_movies = [
        manager_from_json.get("Movie", 1),
        manager_from_json.get("Movie", 2)
    ]

    recommendations = RecommendationSystem.recommend_movies(loaded_user1_json, all_movies)

    if recommendations:
        print(f"Рекомендации для {loaded_user1_json.name}:")
        for movie in recommendations:
            print(f"  - '{movie.title}' (реж. {movie.director.full_name})")
    else:
        print(f"Нет рекомендаций для {loaded_user1_json.name}.")


if __name__ == "__main__":
    main()