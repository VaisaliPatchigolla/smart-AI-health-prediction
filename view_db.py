import sqlite3

def check_db():
    print("--- User Profiles in Database ---")
    conn = sqlite3.connect("database/smartcheck.db")
    cursor = conn.cursor()
    
    cursor.execute("SELECT id, email, name, age, gender, budget, created_at FROM users")
    users = cursor.fetchall()
    
    if not users:
        print("No users found in the database yet.")
    else:
        for user in users:
            print(f"ID: {user[0]} | Email: {user[1]} | Name: {user[2]} | Age: {user[3]} | Gender: {user[4]} | Budget: ₹{user[5]} | Created: {user[6]}")
            
    conn.close()

if __name__ == "__main__":
    check_db()
