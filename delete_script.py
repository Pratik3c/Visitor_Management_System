import sqlite3

def delete_documents(ids_to_delete):
    try:
        # Connect to your SQLite database
        conn = sqlite3.connect("instance/visitor_management.db")
        cursor = conn.cursor()

        # Use placeholders to prevent SQL injection
        query = "DELETE FROM visitors WHERE id = ?"
        
        for doc_id in ids_to_delete:
            cursor.execute(query, (doc_id,))
            print(f"Deleted document with id={doc_id}")

        # Commit changes
        conn.commit()
        conn.close()
        print("✅ Records deleted successfully!")

    except Exception as e:
        print("❌ Error:", e)


if __name__ == "__main__":
    # Example: delete documents with ids 3 and 5
    delete_documents([1])
