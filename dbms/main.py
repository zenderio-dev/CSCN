GRAPH = {
    "structured": (
        "Данные структурированы?",
        {"да": "large_structured", "нет": "mean"},
    ),
    "large_structured": (
        "Данных много?",
        {"да": "mixed_workload", "нет": "serverless"},
    ),
    "mixed_workload": (
        "Нагрузка смешанная?",
        {"да": "MongoDB", "нет": "independent_stack"},
    ),
    "serverless": (
        "Используются бессерверные вычисления?",
        {"да": "Yandex Database", "нет": "rapid_development"},
    ),
    "independent_stack": (
        "Нужен технологически независимый стек?",
        {"да": "rapid_development", "нет": "microsoft"},
    ),
    "microsoft": (
        "Используются технологии Microsoft?",
        {"да": "MS SQL", "нет": "Yandex Database"},
    ),
    "rapid_development": (
        "Нужна быстрая разработка?",
        {"да": "php", "нет": "complex_operations"},
    ),
    "php": (
        "Используется PHP?",
        {"да": "MySQL", "нет": "PostgreSQL"},
    ),
    "complex_operations": (
        "Есть сложные операции с данными?",
        {"да": "administrator", "нет": "MySQL"},
    ),
    "administrator": (
        "Есть администратор баз данных?",
        {"да": "PostgreSQL", "нет": "MySQL"},
    ),
    "mean": (
        "Используется стек MEAN?",
        {"да": "analytics", "нет": "update_data"},
    ),
    "analytics": (
        "Основная цель — аналитические запросы?",
        {"да": "full_text_search", "нет": "large_unstructured"},
    ),
    "full_text_search": (
        "Нужен ли полнотекстовый поиск?",
        {"да": "Elasticsearch", "нет": "update_data"},
    ),
    "update_data": (
        "Нужно изменять данные?",
        {"да": "Elasticsearch", "нет": "ClickHouse"},
    ),
    "large_unstructured": (
        "Данных много?",
        {"да": "MongoDB", "нет": "Redis"},
    ),
}


def recommend_database():
    node = "structured"

    # В графе хранятся вопросы. У рекомендаций нет исходящих переходов.
    while node in GRAPH:
        question, transitions = GRAPH[node]
        answer = input(f"{question} (да/нет) ").strip().casefold()
        if answer not in transitions:
            print("Введите «да» или «нет».")
            continue
        node = transitions[answer]

    return node


def main():
    print("Какую базу данных выбрать?")
    database = recommend_database()
    print(f"Рекомендуемая СУБД: {database}")


if __name__ == "__main__":
    main()
