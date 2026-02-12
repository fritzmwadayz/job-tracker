#!/usr/bin/env python3
import psycopg2
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

def create_database():
    """Create database if it doesn't exist"""
    try:
        # Connect to default postgres database using Unix socket
        conn = psycopg2.connect(
            host="",
            port="",
            user="",
            password="",
            database=""
        )
        conn.autocommit = True
        cursor = conn.cursor()
        
        # Check if database exists
        #cursor.execute("SELECT 1 FROM pg_database WHERE datname='jobtracker'")
        #exists = cursor.fetchone()
        
        query = text("SELECT 1 FROM pg_database WHERE datname='jobtracker'")
        cursor.execute(query)
        exists = cursor.fetchone()

        if not exists:
            print("Creating database 'jobtracker'...")
            cursor.execute("CREATE DATABASE jobtracker")
            print("Database created successfully!")
        else:
            print("Database 'jobtracker' already exists")
        
        cursor.close()
        conn.close()
        
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    create_database()