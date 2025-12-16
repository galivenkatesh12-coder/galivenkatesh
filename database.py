from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import bcrypt
import uuid
import os

# Database Setup
DATABASE_URL = "sqlite:///./users.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Models
class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    hashed_password = Column(String)

class ChatHistory(Base):
    __tablename__ = "chat_history"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, index=True)
    session_id = Column(String, index=True)   # NEW: groups messages into sessions
    role = Column(String) # "user" or "assistant"
    content = Column(Text)
    timestamp = Column(DateTime, default=datetime.utcnow)

# Create Tables
def init_db():
    Base.metadata.create_all(bind=engine)

# User Functions
def create_user(username, password):
    session = SessionLocal()
    try:
        user = session.query(User).filter(User.username == username).first()
        if user:
            return False, "User already exists"
        
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
        
        new_user = User(username=username, hashed_password=hashed.decode('utf-8'))
        session.add(new_user)
        session.commit()
        return True, "User created successfully"
    except Exception as e:
        session.rollback()
        return False, str(e)
    finally:
        session.close()

def verify_user(username, password):
    session = SessionLocal()
    try:
        user = session.query(User).filter(User.username == username).first()
        if not user:
            return False
        
        if bcrypt.checkpw(password.encode('utf-8'), user.hashed_password.encode('utf-8')):
            return True
        return False
    finally:
        session.close()

# History / Session Functions
def add_history(username, session_id, role, content):
    """
    Save a message for a given user+session.
    session_id should be a string (uuid4 recommended).
    """
    session = SessionLocal()
    try:
        item = ChatHistory(
            username=username,
            session_id=session_id,
            role=role,
            content=content
        )
        session.add(item)
        session.commit()
    finally:
        session.close()

def get_user_sessions(username):
    """
    Return list of sessions for a user with last message timestamp for display.
    Returns: list of dicts: {"session_id": str, "last_timestamp": datetime, "message_count": int}
    """
    session = SessionLocal()
    try:
        # Query distinct session_id with aggregated info
        rows = (
            session.query(ChatHistory.session_id)
            .filter(ChatHistory.username == username)
            .distinct()
            .all()
        )
        sessions = []
        for (sid,) in rows:
            last = (
                session.query(ChatHistory)
                .filter(ChatHistory.username == username, ChatHistory.session_id == sid)
                .order_by(ChatHistory.timestamp.desc())
                .first()
            )
            count = (
                session.query(ChatHistory)
                .filter(ChatHistory.username == username, ChatHistory.session_id == sid)
                .count()
            )
            sessions.append({
                "session_id": sid,
                "last_timestamp": last.timestamp if last else None,
                "message_count": count
            })
        # sort by last_timestamp desc
        sessions.sort(key=lambda x: x["last_timestamp"] or datetime.min, reverse=True)
        return sessions
    finally:
        session.close()

def get_chat_by_session(username, session_id):
    """
    Return messages belonging to a specific session (ordered).
    Returns list of {"role": ..., "content": ..., "timestamp": ...}
    """
    session = SessionLocal()
    try:
        rows = (
            session.query(ChatHistory)
            .filter(ChatHistory.username == username, ChatHistory.session_id == session_id)
            .order_by(ChatHistory.timestamp)
            .all()
        )
        return [{"role": r.role, "content": r.content, "timestamp": r.timestamp} for r in rows]
    finally:
        session.close()

def get_all_history(username):
    """
    Backwards-compatible: return all messages for a user (ordered).
    """
    session = SessionLocal()
    try:
        rows = (
            session.query(ChatHistory)
            .filter(ChatHistory.username == username)
            .order_by(ChatHistory.timestamp)
            .all()
        )
        return [{"role": r.role, "content": r.content, "timestamp": r.timestamp, "session_id": r.session_id} for r in rows]
    finally:
        session.close()

def delete_session(username, session_id):
    """
    Delete a session (all messages).
    """
    session = SessionLocal()
    try:
        session.query(ChatHistory).filter(ChatHistory.username == username, ChatHistory.session_id == session_id).delete()
        session.commit()
    finally:
        session.close()

if __name__ == "__main__":
    # For dev convenience: recreate DB (CAUTION: will not delete file here, just create tables)
    init_db()
    print("Database initialized.")
