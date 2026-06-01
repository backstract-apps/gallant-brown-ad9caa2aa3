from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class Blocks(BaseModel):
    blocker_id: int
    blocked_id: int
    created_at: Optional[Any]=None


class ReadBlocks(BaseModel):
    blocker_id: int
    blocked_id: int
    created_at: Optional[Any]=None
    class Config:
        from_attributes = True


class Comments(BaseModel):
    user_id: int
    post_id: int
    text: str
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadComments(BaseModel):
    user_id: int
    post_id: int
    text: str
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Conversations(BaseModel):
    created_at: Optional[Any]=None
    updated_at: Optional[Any]=None
    user1_id: Optional[Union[int, float]]=None
    user2_id: Optional[Union[int, float]]=None


class ReadConversations(BaseModel):
    created_at: Optional[Any]=None
    updated_at: Optional[Any]=None
    user1_id: Optional[Union[int, float]]=None
    user2_id: Optional[Union[int, float]]=None
    class Config:
        from_attributes = True


class DirectMessages(BaseModel):
    sender_id: int
    receiver_id: int
    content: str
    created_at: Optional[Any]=None
    read_at: Optional[Any]=None
    conversation_id: Optional[Union[int, float]]=None


class ReadDirectMessages(BaseModel):
    sender_id: int
    receiver_id: int
    content: str
    created_at: Optional[Any]=None
    read_at: Optional[Any]=None
    conversation_id: Optional[Union[int, float]]=None
    class Config:
        from_attributes = True


class Follows(BaseModel):
    follower_id: int
    following_id: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadFollows(BaseModel):
    follower_id: int
    following_id: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Hashtags(BaseModel):
    tag: str
    usage_count: Optional[Union[int, float]]=None
    created_at: Optional[Any]=None
    last_used_at: Optional[Any]=None


class ReadHashtags(BaseModel):
    tag: str
    usage_count: Optional[Union[int, float]]=None
    created_at: Optional[Any]=None
    last_used_at: Optional[Any]=None
    class Config:
        from_attributes = True


class Likes(BaseModel):
    user_id: int
    post_id: int
    created_at_dt: Optional[Any]=None


class ReadLikes(BaseModel):
    user_id: int
    post_id: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Mentions(BaseModel):
    user_id: int
    mentioned_by_user_id: int
    target_type: str
    target_id: int
    created_at: Optional[Any]=None


class ReadMentions(BaseModel):
    user_id: int
    mentioned_by_user_id: int
    target_type: str
    target_id: int
    created_at: Optional[Any]=None
    class Config:
        from_attributes = True


class Mutes(BaseModel):
    user_id: int
    muted_by: int
    created_at: Optional[Any]=None
    expires_at: Optional[Any]=None


class ReadMutes(BaseModel):
    user_id: int
    muted_by: int
    created_at: Optional[Any]=None
    expires_at: Optional[Any]=None
    class Config:
        from_attributes = True


class Notifications(BaseModel):
    user_id: int
    actor_id: int
    type: str
    reference_type: Optional[str]=None
    reference_id: Optional[Union[int, float]]=None
    is_read: Optional[Union[int, float]]=None
    created_at: Optional[Any]=None


class ReadNotifications(BaseModel):
    user_id: int
    actor_id: int
    type: str
    reference_type: Optional[str]=None
    reference_id: Optional[Union[int, float]]=None
    is_read: Optional[Union[int, float]]=None
    created_at: Optional[Any]=None
    class Config:
        from_attributes = True


class PostHashtags(BaseModel):
    post_id: int
    hashtag_id: int
    created_at: Optional[Any]=None


class ReadPostHashtags(BaseModel):
    post_id: int
    hashtag_id: int
    created_at: Optional[Any]=None
    class Config:
        from_attributes = True


class PostImages(BaseModel):
    post_id: int
    image_url: str
    display_order: Optional[Union[int, float]]=None
    caption: Optional[str]=None
    created_at: Optional[Any]=None


class ReadPostImages(BaseModel):
    post_id: int
    image_url: str
    display_order: Optional[Union[int, float]]=None
    caption: Optional[str]=None
    created_at: Optional[Any]=None
    class Config:
        from_attributes = True


class Posts(BaseModel):
    user_id: int
    image_url: str
    caption: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadPosts(BaseModel):
    user_id: int
    image_url: str
    caption: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SavedPosts(BaseModel):
    user_id: int
    post_id: int
    created_at: Optional[Any]=None


class ReadSavedPosts(BaseModel):
    user_id: int
    post_id: int
    created_at: Optional[Any]=None
    class Config:
        from_attributes = True


class Stories(BaseModel):
    user_id: int
    media_url: str
    media_type: str
    caption: Optional[str]=None
    location: Optional[str]=None
    view_count: Optional[Union[int, float]]=None
    created_at: Optional[Any]=None
    expires_at: Any


class ReadStories(BaseModel):
    user_id: int
    media_url: str
    media_type: str
    caption: Optional[str]=None
    location: Optional[str]=None
    view_count: Optional[Union[int, float]]=None
    created_at: Optional[Any]=None
    expires_at: Any
    class Config:
        from_attributes = True


class StoryViews(BaseModel):
    story_id: int
    user_id: int
    viewed_at: Optional[Any]=None


class ReadStoryViews(BaseModel):
    story_id: int
    user_id: int
    viewed_at: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    username: Optional[str]=None
    full_name: Optional[str]=None
    bio: Optional[str]=None
    avatar_url: Optional[str]=None
    updated_at_dt: Optional[Any]=None
    is_private: bool


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    username: Optional[str]=None
    full_name: Optional[str]=None
    bio: Optional[str]=None
    avatar_url: Optional[str]=None
    updated_at_dt: Optional[Any]=None
    is_private: bool
    class Config:
        from_attributes = True




class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    username: str = Field(..., max_length=100)
    full_name: str = Field(..., max_length=100)
    bio: str = Field(..., max_length=100)
    avatar_url: str = Field(..., max_length=100)
    updated_at_dt: str = Field(..., max_length=100)
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostPosts(BaseModel):
    image_url: str = Field(..., max_length=2000)
    caption: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersProfile(BaseModel):
    full_name: Optional[str]=None
    bio: Optional[str]=None
    avatar_url: Optional[str]=None

    class Config:
        from_attributes = True



class PostFollows(BaseModel):
    following_id: int = Field(...)

    class Config:
        from_attributes = True



class PostLikes(BaseModel):
    post_id: int = Field(...)

    class Config:
        from_attributes = True



class PostComments(BaseModel):
    post_id: int = Field(...)
    text: str = Field(..., max_length=2000)

    class Config:
        from_attributes = True



class PostSavedPosts(BaseModel):
    post_id: int = Field(...)

    class Config:
        from_attributes = True



class PostBlocks(BaseModel):
    blocked_id: int = Field(...)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class DeletePostsIdQueryParams(BaseModel):
    """Query parameter validation for delete_posts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPostsIdQueryParams(BaseModel):
    """Query parameter validation for get_posts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPostsUserQueryParams(BaseModel):
    """Query parameter validation for get_posts_user"""
    user_id: int = Field(..., ge=1, description="User Id")
    page: Optional[Union[int, float]] = Field(None)
    limit: Optional[Union[int, float]] = Field(None)

    class Config:
        populate_by_name = True


class GetFollowsFollowersQueryParams(BaseModel):
    """Query parameter validation for get_follows_followers"""
    user_id: int = Field(..., ge=1, description="User Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCommentsIdQueryParams(BaseModel):
    """Query parameter validation for delete_comments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetFollowsFollowingQueryParams(BaseModel):
    """Query parameter validation for get_follows_following"""
    user_id: int = Field(..., ge=1, description="User Id")

    class Config:
        populate_by_name = True


class GetLikesQueryParams(BaseModel):
    """Query parameter validation for get_likes"""
    post_id: Optional[Union[int, float]] = Field(None)

    class Config:
        populate_by_name = True


class GetCommentsQueryParams(BaseModel):
    """Query parameter validation for get_comments"""
    post_id: Optional[Union[int, float]] = Field(None)
    page: Optional[Union[int, float]] = Field(None)
    limit: Optional[Union[int, float]] = Field(None)

    class Config:
        populate_by_name = True


class DeleteSavedPostsQueryParams(BaseModel):
    """Query parameter validation for delete_saved_posts"""
    post_id: Optional[Union[int, float]] = Field(None)

    class Config:
        populate_by_name = True


class GetSavedPostsQueryParams(BaseModel):
    """Query parameter validation for get_saved_posts"""
    page: Optional[Union[int, float]] = Field(None)
    limit: Optional[Union[int, float]] = Field(None)

    class Config:
        populate_by_name = True


class GetNotificationsQueryParams(BaseModel):
    """Query parameter validation for get_notifications"""
    page: Optional[Union[int, float]] = Field(None)
    limit: Optional[Union[int, float]] = Field(None)
    unreadOnly: Optional[str] = Field(None)

    class Config:
        populate_by_name = True


class DeleteBlocksQueryParams(BaseModel):
    """Query parameter validation for delete_blocks"""
    blocked_id: Optional[Union[int, float]] = Field(None)

    class Config:
        populate_by_name = True
