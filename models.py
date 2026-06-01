from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class Blocks(Base):
    __tablename__ = "blocks"

    id = Column(Integer, primary_key=True, autoincrement=True)
    blocker_id = Column(Integer)
    blocked_id = Column(Integer)
    created_at = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Comments(Base):
    __tablename__ = "comments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    post_id = Column(Integer)
    text = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Conversations(Base):
    __tablename__ = "conversations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    created_at = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    user1_id = Column(Integer, nullable=True)
    user2_id = Column(Integer, nullable=True)


class DirectMessages(Base):
    __tablename__ = "direct_messages"

    id = Column(Integer, primary_key=True, autoincrement=True)
    sender_id = Column(Integer)
    receiver_id = Column(Integer)
    content = Column(String)
    created_at = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    read_at = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    conversation_id = Column(Integer, nullable=True)


class Follows(Base):
    __tablename__ = "follows"

    id = Column(Integer, primary_key=True, autoincrement=True)
    follower_id = Column(Integer)
    following_id = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Hashtags(Base):
    __tablename__ = "hashtags"

    id = Column(Integer, primary_key=True, autoincrement=True)
    tag = Column(String)
    usage_count = Column(Integer, nullable=True)
    created_at = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    last_used_at = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Likes(Base):
    __tablename__ = "likes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    post_id = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Mentions(Base):
    __tablename__ = "mentions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    mentioned_by_user_id = Column(Integer)
    target_type = Column(String)
    target_id = Column(Integer)
    created_at = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Mutes(Base):
    __tablename__ = "mutes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    muted_by = Column(Integer)
    created_at = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    expires_at = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Notifications(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    actor_id = Column(Integer)
    type = Column(String)
    reference_type = Column(String, nullable=True)
    reference_id = Column(Integer, nullable=True)
    is_read = Column(Integer, nullable=True)
    created_at = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PostHashtags(Base):
    __tablename__ = "post_hashtags"

    id = Column(Integer, primary_key=True, autoincrement=True)
    post_id = Column(Integer)
    hashtag_id = Column(Integer)
    created_at = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PostImages(Base):
    __tablename__ = "post_images"

    id = Column(Integer, primary_key=True, autoincrement=True)
    post_id = Column(Integer)
    image_url = Column(String)
    display_order = Column(Integer, nullable=True)
    caption = Column(String, nullable=True)
    created_at = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Posts(Base):
    __tablename__ = "posts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    image_url = Column(String)
    caption = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class SavedPosts(Base):
    __tablename__ = "saved_posts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    post_id = Column(Integer)
    created_at = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Stories(Base):
    __tablename__ = "stories"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    media_url = Column(String)
    media_type = Column(String)
    caption = Column(String, nullable=True)
    location = Column(String, nullable=True)
    view_count = Column(Integer, nullable=True)
    created_at = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    expires_at = Column(DateTime, server_default=text_sql("now()"))


class StoryViews(Base):
    __tablename__ = "story_views"

    id = Column(Integer, primary_key=True, autoincrement=True)
    story_id = Column(Integer)
    user_id = Column(Integer)
    viewed_at = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    username = Column(String, nullable=True)
    full_name = Column(String, nullable=True)
    bio = Column(String, nullable=True)
    avatar_url = Column(String, nullable=True)
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    is_private = Column(Boolean)


