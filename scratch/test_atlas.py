import certifi
import pymongo
import sys

def test_connection():
    uri = "mongodb+srv://lalitofficial9773_db_user:HdoNjwQJKD6ykBJ5@cluster0.qyeyvnv.mongodb.net/"
    print("Trying connection without certifi...")
    try:
        client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=5000)
        client.admin.command('ping')
        print("✅ Connected without certifi!")
    except Exception as e:
        print(f"❌ Failed without certifi: {e}")
        
    print("\nTrying connection WITH certifi...")
    try:
        client = pymongo.MongoClient(uri, tlsCAFile=certifi.where(), serverSelectionTimeoutMS=5000)
        client.admin.command('ping')
        print("✅ Connected WITH certifi!")
    except Exception as e:
        print(f"❌ Failed WITH certifi: {e}")

if __name__ == "__main__":
    test_connection()
