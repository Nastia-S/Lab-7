import pymongo
from pymongo import MongoClient
from pprint import pprint
import datetime

class MongoDBManager:
    #класс для управления операциями с MongoDB
    def __init__(self, host='localhost', port=27017, db_name='animal_farm'):
        #подключение к БД db_name
        try:
            self.client = MongoClient(host, port)
            self.client.admin.command('ping')
            print(f"Connection to MongoDB success on {host}:{port}")
            self.db = self.client[db_name]
            print(f"DB '{db_name}' is ready")
        except Exception as e:
            print(f"Connection error: {e}")
            exit(1)
    
    #создать и заполненить коллекцию Animals
    def create_animals_collection(self):
        self.db.animals.drop() #drop if exists
        animals_data = [
            {"_id": 1, "name": "Бараны", "district": "Балашов", "feed_cost_rub": 20000, "count_num": 560},
            {"_id": 2, "name": "Овцы", "district": "Красный Кут", "feed_cost_rub": 15000, "count_num": 790},
            {"_id": 3, "name": "Коровы", "district": "Новые Бурасы", "feed_cost_rub": 32000, "count_num": 140},
            {"_id": 4, "name": "Утки", "district": "Мокроус", "feed_cost_rub": 5000, "count_num": 900},
            {"_id": 5, "name": "Лошади", "district": "Романовка", "feed_cost_rub": 18000, "count_num": 70},
            {"_id": 6, "name": "Буйволы", "district": "Базарный", "feed_cost_rub": 22000, "count_num": 40},
            {"_id": 7, "name": "Гуси", "district": "Турки", "feed_cost_rub": 7000, "count_num": 860}
        ]
        result = self.db.animals.insert_many(animals_data)
        print(f"Inserted: {len(result.inserted_ids)}")        
        return result
    
    #вывести коллекцию в консоль (SELECT * FROM...)
    def display_collection(self, collection_name, filter_query={}, limit=10):        
        collection = self.db[collection_name]
        #получить все документы
        cursor = collection.find(filter_query).limit(limit)
        documents = list(cursor)
        if not documents:
            print("This collection is empty")
            return
        print(f"Find documents: {collection.count_documents(filter_query)}")
        for i, doc in enumerate(documents, 1):
            print(f"Document №{i}:")
            pprint(doc)
            print()
    
    #обновить документ (UPDATE... WHERE...)
    def update_document(self, collection_name, filter_query, update_data):
        collection = self.db[collection_name]
        old_doc = collection.find_one(filter_query) #найти документ
        if not old_doc:
            print(f"Document not found: {filter_query}")
            return
        print("Old document:")
        pprint(old_doc)
        #обновить первый найденный документ
        result = collection.update_one(filter_query, {"$set": update_data})
        new_doc = collection.find_one(filter_query)
        print()
        print("New document:")
        pprint(new_doc)
        print(f"Updated {result.modified_count} document/s")
        return result
    
    #(DELETE... WHERE...)
    def delete_document(self, collection_name, filter_query):
        collection = self.db[collection_name]
        doc_to_delete = collection.find_one(filter_query)
        if not doc_to_delete:
            print(f"Document not found: {filter_query}")
            return
        print("Delete document:")
        pprint(doc_to_delete)
        #удалить первый найденный документ
        result = collection.delete_one(filter_query)
        check = collection.find_one(filter_query)
        if not check:
            print("\This document deleted successfully")
        
        print(f"Deleted documents: {result.deleted_count}")
        return result
    
    #очистить коллекцию
    def clear_collection(self, collection_name):
        collection = self.db[collection_name]
        #документов до очистки:
        count_before = collection.count_documents({})
        print(f"Number of documents: {count_before}")
        result = collection.delete_many({})
        count_after = collection.count_documents({})
        print(f"Deleted documents: {result.deleted_count}")
        if count_after == 0:
            print("Collection cleared successfully")
        return result
    
    #остальные коллекции
    def create_supporting_collections(self):
        #пастухи
        shepherds_data = [
            {"_id": 1, "name": "Соболев", "district": "Балашов", "benefits_percent": 2.00},
            {"_id": 2, "name": "Иванов", "district": "Красный Кут", "benefits_percent": 2.00},
            {"_id": 3, "name": "Мордвинов", "district": "Романовка", "benefits_percent": 2.00},
            {"_id": 4, "name": "Тупицын", "district": "Новые Бурасы", "benefits_percent": 0.00},
            {"_id": 5, "name": "Гольцов", "district": "Романовка", "benefits_percent": 0.00}
        ]
        self.db.shepherds.drop()
        self.db.shepherds.insert_many(shepherds_data)
        
        #кормушки
        feeders_data = [
            {"_id": 1, "name": "На опушке", "district": "Базарный", "payment_percent": 12},
            {"_id": 2, "name": "Привольное", "district": "Балашов", "payment_percent": 7},
            {"_id": 3, "name": "Карагач", "district": "Турки", "payment_percent": 8},
            {"_id": 4, "name": "Озеро", "district": "Мокроус", "payment_percent": 7},
            {"_id": 5, "name": "Гульбище", "district": "Турки", "payment_percent": 8},
            {"_id": 6, "name": "У Семеныча", "district": "Красный Кут", "payment_percent": 8}
        ]
        self.db.feeders.drop()
        self.db.feeders.insert_many(feeders_data)
        
        #кормления
        feedings_data = [
            {"_id": 1, "feed_date": "Понедельник", "shepherd_id": 1, "feeder_id": 6, "animal_id": 7, "count_feed": 10, "expenditure_rub": 70000},
            {"_id": 2, "feed_date": "Понедельник", "shepherd_id": 1, "feeder_id": 5, "animal_id": 4, "count_feed": 5, "expenditure_rub": 25000},
            {"_id": 3, "feed_date": "Понедельник", "shepherd_id": 2, "feeder_id": 6, "animal_id": 7, "count_feed": 7, "expenditure_rub": 49000},
            {"_id": 4, "feed_date": "Понедельник", "shepherd_id": 3, "feeder_id": 1, "animal_id": 2, "count_feed": 2, "expenditure_rub": 30000},
            {"_id": 5, "feed_date": "Понедельник", "shepherd_id": 5, "feeder_id": 5, "animal_id": 7, "count_feed": 1, "expenditure_rub": 7000},
            {"_id": 6, "feed_date": "Вторник", "shepherd_id": 3, "feeder_id": 4, "animal_id": 1, "count_feed": 12, "expenditure_rub": 240000},
            {"_id": 7, "feed_date": "Вторник", "shepherd_id": 4, "feeder_id": 3, "animal_id": 1, "count_feed": 10, "expenditure_rub": 200000},
            {"_id": 8, "feed_date": "Среда", "shepherd_id": 2, "feeder_id": 2, "animal_id": 6, "count_feed": 10, "expenditure_rub": 220000},
            {"_id": 9, "feed_date": "Среда", "shepherd_id": 4, "feeder_id": 6, "animal_id": 2, "count_feed": 6, "expenditure_rub": 90000},
            {"_id": 10, "feed_date": "Среда", "shepherd_id": 5, "feeder_id": 4, "animal_id": 2, "count_feed": 7, "expenditure_rub": 105000},
            {"_id": 11, "feed_date": "Четверг", "shepherd_id": 1, "feeder_id": 3, "animal_id": 3, "count_feed": 3, "expenditure_rub": 96000},
            {"_id": 12, "feed_date": "Четверг", "shepherd_id": 3, "feeder_id": 5, "animal_id": 2, "count_feed": 8, "expenditure_rub": 120000},
            {"_id": 13, "feed_date": "Четверг", "shepherd_id": 3, "feeder_id": 1, "animal_id": 4, "count_feed": 11, "expenditure_rub": 55000},
            {"_id": 14, "feed_date": "Пятница", "shepherd_id": 5, "feeder_id": 1, "animal_id": 3, "count_feed": 3, "expenditure_rub": 96000},
            {"_id": 15, "feed_date": "Суббота", "shepherd_id": 3, "feeder_id": 4, "animal_id": 2, "count_feed": 2, "expenditure_rub": 30000},
            {"_id": 16, "feed_date": "Воскресенье", "shepherd_id": 2, "feeder_id": 2, "animal_id": 6, "count_feed": 5, "expenditure_rub": 110000},
            {"_id": 17, "feed_date": "Воскресенье", "shepherd_id": 1, "feeder_id": 4, "animal_id": 5, "count_feed": 12, "expenditure_rub": 216000}
        ]
        self.db.feedings.drop()
        self.db.feedings.insert_many(feedings_data)
    
    #отключение от сервера
    def close(self):
        self.client.close()
        print("Connection to MongoDB server closed")


def main():
    db = MongoDBManager()
    
    try:
        db.create_animals_collection() #создать коллекцию животных
        db.create_supporting_collections() #создать остальные коллекции
        db.display_collection('animals') #вывести таблицу животных
        
        #обновить данные для гусей
        db.update_document('animals', {"_id": 7}, {"count_num": 900, "feed_cost_rub": 7500})
        
        #удалить лошадей
        db.delete_document('animals', {"_id": 5})
        
        #проверить, были ли удалены лошади
        horse = db.db.animals.find_one({"_id": 5})
        if not horse:
            print("Success")
        
        #очистить "таблицу"
        db.clear_collection('animals')
        #проверить, была ли очищена "таблица" животных
        count = db.db.animals.count_documents({})
        print(f"{count} dociments in 'animals'")
        
    except Exception as e:
        print(f"Error during operations: {e}")
    finally:
        #прервать соединение
        db.close()

if __name__ == "__main__":
    main()