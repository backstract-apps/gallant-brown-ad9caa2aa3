from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJrZXNoYXYuc2hhcm1hQG5vdm9zdGFjay5jb20iLCAidXNlcl9pZCI6ICI0NGFjNTA2NmRiODE0ZWZjYmI2ZDJlZDY1ZDRiYjk2OCIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTAxIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIwIiwgInVzZXJfbmFtZSI6ICI0NGFjNTA2NmRiODE0ZWZjYmI2ZDJlZDY1ZDRiYjk2OCIsICJzaWdudXBfcXVlc3Rpb24iOiAzLCAidG9rZW5fbGltaXQiOiBudWxsLCAidG9rZW5fdHlwZSI6ICJhY2Nlc3MiLCAiZXhwIjogMTc4MDQ5MDI5MywgImV4cGlyeV90aW1lIjogMTc4MDQ5MDI5M30XIEW6j0QcZZ9zmZpbNL3LFhn9e2uBZKnLFKffVZCM_X--BQRdkcOA5ZCOdpiNk1l-2ukiLISEEIfqXN2zqKgD",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://api-release.beemerbenzbentley.site/sigma/api/v1/sso/auth/google/login?collection_id=coll_0439f2c6e8ff413d94551b2c687edd9d",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """tLLBzdB3U4VOd7Cw7B5o-LWqNnr8w1VvDYK_8Hn3BqqR_gEf9BiX6cFlU9sl2j6U""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """tLLBzdB3U4VOd7Cw7B5o-LWqNnr8w1VvDYK_8Hn3BqqR_gEf9BiX6cFlU9sl2j6U"""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    username: str = raw_data.username
    full_name: str = raw_data.full_name
    bio: str = raw_data.bio
    avatar_url: str = raw_data.avatar_url
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {
        "bio": bio,
        "email": email,
        "password": encrypt_pass,
        "username": username,
        "full_name": full_name,
        "avatar_url": avatar_url,
        "updated_at_dt": updated_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """tLLBzdB3U4VOd7Cw7B5o-LWqNnr8w1VvDYK_8Hn3BqqR_gEf9BiX6cFlU9sl2j6U"""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def post_posts(
    request: Request,
    db: Session,
    raw_data: schemas.PostPosts,
):
    image_url: str = raw_data.image_url
    caption: str = raw_data.caption

    # Return 400 if image_url is missing or empty
    if image_url is None:

        # image_url is a required field
        raise HTTPException(status_code=400, detail="image_url is required")
    else:
        pass

    # Get authenticated user ID from request state set by JWT middleware

    try:
        current_user_id = request.state.token_user_data["id"]
        if not current_user_id:
            raise Exception("User ID not found in token")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    record_to_be_added = {
        "caption": caption,
        "user_id": current_user_id,
        "image_url": image_url,
    }
    new_posts = models.Posts(**record_to_be_added)
    db.add(new_posts)
    db.commit()
    db.refresh(new_posts)
    created_post = new_posts.to_dict()

    res = {
        "status": 201,
        "message": "Post created successfully",
        "data": {"data": current_user_id, "result_1": created_post},
    }
    return res


async def delete_posts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Posts)
    query = query.filter(and_(models.Posts.id == id))

    post_record = query.first()

    post_record = (
        (
            post_record.to_dict()
            if hasattr(post_record, "to_dict")
            else vars(post_record)
        )
        if post_record
        else post_record
    )

    # Return 404 if post not found
    if post_record is None:

        # Post not found error
        raise HTTPException(status_code=404, detail="Post not found")
    else:
        pass

    # Get authenticated user ID from JWT token data

    try:
        current_user_id = request.state.token_user_data["id"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    # Return 403 if authenticated user does not own this post
    if post_record.user_id != current_user_id:

        # User does not own this post
        raise HTTPException(
            status_code=403, detail="Forbidden: You do not own this post"
        )
    else:
        pass

    query = db.query(models.Posts)
    query = query.filter(and_(models.Posts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        deleted_post = record_to_delete.to_dict()
    else:
        deleted_post = record_to_delete

    res = {
        "status": 200,
        "message": "Success",
        "data": {
            "data": post_record,
            "result_1": current_user_id,
            "result_2": deleted_post,
        },
    }
    return res


async def get_posts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Posts)
    query = query.filter(and_(models.Posts.id == id))

    post_record_1 = query.first()

    post_record_1 = (
        (
            post_record_1.to_dict()
            if hasattr(post_record_1, "to_dict")
            else vars(post_record_1)
        )
        if post_record_1
        else post_record_1
    )

    # Return 404 if post not found
    if post_record is None:

        # Post does not exist
        raise HTTPException(status_code=404, detail="Post not found")
    else:
        pass

    # Get user_id from post record for user lookup
    author_id: int = post_record["user_id"]

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.author_id == id))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    query = db.query(models.Likes)
    query = query.filter(and_(models.Likes.id == post_id))

    likes_list = query.all()
    likes_list = (
        [new_data.to_dict() for new_data in likes_list] if likes_list else likes_list
    )

    query = db.query(models.Comments)
    query = query.filter(and_(models.Comments.id == post_id))

    comments_list = query.all()
    comments_list = (
        [new_data.to_dict() for new_data in comments_list]
        if comments_list
        else comments_list
    )

    # Count likes and comments, construct final response object with post, user, and counts

    try:
        likes_count = len(likes_list) if likes_list else 0
        comments_count = len(comments_list) if comments_list else 0
        final_response = {
            "post": post_record,
            "user": user_record,
            "likes_count": likes_count,
            "comments_count": comments_count,
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "Success",
        "data": {
            "data": post_record_1,
            "result_1": user_record,
            "result_2": likes_list,
            "result_3": comments_list,
            "result_4": likes_count,
            "result_5": comments_count,
            "result_6": final_response,
        },
    }
    return res


async def get_posts_user(
    request: Request,
    db: Session,
    user_id: Union[int, float],
    page: Union[int, float],
    limit: Union[int, float],
):

    # Convert page number to database offset, apply defaults

    try:
        current_page = int(page) if page else 1
        page_limit = int(limit) if limit else 20
        if current_page < 1:
            current_page = 1
        if page_limit < 1:
            page_limit = 20
        offset = (current_page - 1) * page_limit
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.user_id == id))

    user_data = query.first()

    user_data = (
        (user_data.to_dict() if hasattr(user_data, "to_dict") else vars(user_data))
        if user_data
        else user_data
    )

    # Return 404 if user not found
    if user_record is None:

        # User not found
        raise HTTPException(status_code=404, detail="User not found")
    else:
        pass

    users = aliased(models.Users)
    query = db.query(models.Posts, users)

    query = query.join(users, and_(models.Posts.id == posts["user_id"]))
    query = query.filter(and_(models.Posts.user_id == user_id))

    query = query.order_by(models.Posts.created_at_dt.desc())

    query = query.limit(page_limit)

    posts_list = query.all()
    posts_list = (
        [
            {
                "posts_list_1": s1.to_dict() if hasattr(s1, "to_dict") else s1.__dict__,
                "posts_list_2": s2.to_dict() if hasattr(s2, "to_dict") else s2.__dict__,
            }
            for s1, s2 in posts_list
        ]
        if posts_list
        else posts_list
    )

    query = db.query(models.Posts)
    query = query.filter(and_(models.Posts.user_id == user_id))

    all_user_posts = query.all()
    all_user_posts = (
        [new_data.to_dict() for new_data in all_user_posts]
        if all_user_posts
        else all_user_posts
    )

    posts = aliased(models.Posts)
    query = db.query(models.Likes, posts)

    query = query.join(posts, and_(models.Likes.id == likes["post_id"]))
    query = query.filter(and_(models.Likes.user_id == user_id))

    user_post_likes = query.all()
    user_post_likes = (
        [
            {
                "user_post_likes_1": (
                    s1.to_dict() if hasattr(s1, "to_dict") else s1.__dict__
                ),
                "user_post_likes_2": (
                    s2.to_dict() if hasattr(s2, "to_dict") else s2.__dict__
                ),
            }
            for s1, s2 in user_post_likes
        ]
        if user_post_likes
        else user_post_likes
    )

    posts = aliased(models.Posts)
    query = db.query(models.Comments, posts)

    query = query.join(posts, and_(models.Comments.id == comments["post_id"]))
    query = query.filter(and_(models.Comments.user_id == user_id))

    user_post_comments = query.all()
    user_post_comments = (
        [
            {
                "user_post_comments_1": (
                    s1.to_dict() if hasattr(s1, "to_dict") else s1.__dict__
                ),
                "user_post_comments_2": (
                    s2.to_dict() if hasattr(s2, "to_dict") else s2.__dict__
                ),
            }
            for s1, s2 in user_post_comments
        ]
        if user_post_comments
        else user_post_comments
    )

    # Count likes and comments per post, merge user info from JOIN, build enriched response with pagination metadata
    from collections import Counter

    try:
        like_counts = Counter(l.get("post_id") for l in (user_post_likes or []))
        comment_counts = Counter(c.get("post_id") for c in (user_post_comments or []))
        enriched_posts = []
        for post in posts_list or []:
            post_id = post.get("id") or post.get("posts.id")
            enriched_posts.append(
                {
                    "id": post_id,
                    "user_id": post.get("user_id") or post.get("posts.user_id"),
                    "image_url": post.get("image_url") or post.get("posts.image_url"),
                    "caption": post.get("caption") or post.get("posts.caption"),
                    "created_at_dt": str(
                        post.get("created_at_dt") or post.get("posts.created_at_dt", "")
                    ),
                    "user": {
                        "username": post.get("username")
                        or post.get("users.username", ""),
                        "full_name": post.get("full_name")
                        or post.get("users.full_name", ""),
                        "avatar_url": post.get("avatar_url")
                        or post.get("users.avatar_url", ""),
                    },
                    "like_count": like_counts.get(post_id, 0),
                    "comment_count": comment_counts.get(post_id, 0),
                }
            )
        total_posts = len(all_user_posts or [])
        pagination_info = {
            "page": current_page,
            "limit": page_limit,
            "total": total_posts,
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "Success",
        "data": {
            "data": current_page,
            "result_1": page_limit,
            "result_2": offset,
            "result_3": user_data,
            "result_4": posts_list,
            "result_5": all_user_posts,
            "result_6": user_post_likes,
            "result_7": user_post_comments,
            "result_8": enriched_posts,
            "result_9": total_posts,
            "result_10": pagination_info,
        },
    }
    return res


async def get_posts(
    request: Request,
    db: Session,
):

    query = db.query(models.Posts)

    posts_rows = query.all()
    posts_rows = (
        [new_data.to_dict() for new_data in posts_rows] if posts_rows else posts_rows
    )

    res = {"status": 200, "message": "Success", "data": {"items": posts_rows}}
    return res


async def put_users_profile(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersProfile,
):
    full_name: str = raw_data.full_name
    bio: str = raw_data.bio
    avatar_url: str = raw_data.avatar_url

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == request.state.token_user_id))

    existing_user = query.first()

    existing_user = (
        (
            existing_user.to_dict()
            if hasattr(existing_user, "to_dict")
            else vars(existing_user)
        )
        if existing_user
        else existing_user
    )

    # Return 404 if user not found
    if existing_user is None:

        # User not found
        raise HTTPException(status_code=404, detail="User not found")
    else:
        pass

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == request.state.token_user_id))
    updated_user = query.first()

    if updated_user:
        for key, value in {
            "bio": bio,
            "full_name": full_name,
            "avatar_url": avatar_url,
            "updated_at_dt": CURRENT_TIMESTAMP,
        }.items():
            setattr(updated_user, key, value)

        db.commit()

        db.refresh(updated_user)

        updated_user = (
            updated_user.to_dict()
            if hasattr(updated_user, "to_dict")
            else vars(updated_user)
        )

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == request.state.token_user_id))

    user_profile = query.first()

    user_profile = (
        (
            user_profile.to_dict()
            if hasattr(user_profile, "to_dict")
            else vars(user_profile)
        )
        if user_profile
        else user_profile
    )

    res = {
        "status": 200,
        "message": "Profile updated successfully",
        "data": {
            "data": existing_user,
            "result_1": updated_user,
            "result_2": user_profile,
        },
    }
    return res


async def post_follows(
    request: Request,
    db: Session,
    raw_data: schemas.PostFollows,
):
    following_id: Union[int, float] = raw_data.following_id

    # Ensure follower_id != following_id
    if request.state.token_user_data.id == following_id:

        # Cannot follow yourself
        raise HTTPException(status_code=400, detail="You cannot follow yourself.")
    else:
        pass

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == following_id))

    user_to_follow = query.first()

    user_to_follow = (
        (
            user_to_follow.to_dict()
            if hasattr(user_to_follow, "to_dict")
            else vars(user_to_follow)
        )
        if user_to_follow
        else user_to_follow
    )

    # Return 404 if user does not exist
    if user_to_follow is None:

        # User to follow not found
        raise HTTPException(status_code=404, detail="User not found.")
    else:
        pass

    query = db.query(models.Follows)
    query = query.filter(
        and_(
            models.Follows.follower_id == request.state.token_user_data.id,
            models.Follows.following_id == following_id,
        )
    )
    already_following = query.count() > 0

    # Return 409 if already following
    if already_following:

        # Already following this user
        raise HTTPException(
            status_code=409, detail="You are already following this user."
        )
    else:
        pass

    record_to_be_added = {
        "follower_id": request.state.token_user_data.id,
        "following_id": following_id,
    }
    new_follows = models.Follows(**record_to_be_added)
    db.add(new_follows)
    db.commit()
    db.refresh(new_follows)
    created_follow = new_follows.to_dict()

    res = {
        "status": 201,
        "message": "Followed successfully",
        "data": {
            "data": user_to_follow,
            "result_1": already_following,
            "result_2": created_follow,
        },
    }
    return res


async def get_feed(
    request: Request,
    db: Session,
):

    query = db.query(models.Posts)

    posts_rows = query.all()
    posts_rows = (
        [new_data.to_dict() for new_data in posts_rows] if posts_rows else posts_rows
    )

    query = db.query(models.Posts)

    posts_rows = query.all()
    posts_rows = (
        [new_data.to_dict() for new_data in posts_rows] if posts_rows else posts_rows
    )

    res = {
        "status": 200,
        "message": "Feed retrieved successfully",
        "data": {"items": posts_rows},
    }
    return res


async def get_follows_followers(
    request: Request,
    db: Session,
    user_id: Union[int, float],
):

    users = aliased(models.Users)
    query = db.query(models.Follows, users)

    query = query.join(users, and_(models.Follows.id == follows["follower_id"]))
    query = query.filter(and_(models.Follows.following_id == user_id))

    query = query.order_by(models.Follows.follows.created_at_dt.desc())

    followers_list = query.all()
    followers_list = (
        [
            {
                "followers_list_1": (
                    s1.to_dict() if hasattr(s1, "to_dict") else s1.__dict__
                ),
                "followers_list_2": (
                    s2.to_dict() if hasattr(s2, "to_dict") else s2.__dict__
                ),
            }
            for s1, s2 in followers_list
        ]
        if followers_list
        else followers_list
    )

    res = {
        "status": 200,
        "message": "Followers retrieved successfully",
        "data": {"items": followers_list},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    user_info = query.first()

    user_info = (
        (user_info.to_dict() if hasattr(user_info, "to_dict") else vars(user_info))
        if user_info
        else user_info
    )

    # Return 404 if user not found
    if user_record is None:

        # User not found
        raise HTTPException(status_code=404, detail="User not found")
    else:
        pass

    query = db.query(models.Posts)
    query = query.filter(and_(models.Posts.user_id == id))

    posts_list_1 = query.all()
    posts_list_1 = (
        [new_data.to_dict() for new_data in posts_list_1]
        if posts_list_1
        else posts_list_1
    )

    query = db.query(models.Follows)
    query = query.filter(and_(models.Follows.following_id == id))

    followers_list_2 = query.all()
    followers_list_2 = (
        [new_data.to_dict() for new_data in followers_list_2]
        if followers_list_2
        else followers_list_2
    )

    query = db.query(models.Follows)
    query = query.filter(and_(models.Follows.follower_id == id))

    following_list_2 = query.all()
    following_list_2 = (
        [new_data.to_dict() for new_data in following_list_2]
        if following_list_2
        else following_list_2
    )

    query = db.query(models.Follows)
    query = query.filter(
        and_(
            models.Follows.follower_id == request.state.token_user_data.user_id,
            models.Follows.following_id == id,
        )
    )
    is_following_record = query.count() > 0

    # Construct final response with stats and follow status

    try:
        posts_count = len(posts_list) if posts_list else 0
        followers_count = len(followers_list) if followers_list else 0
        following_count = len(following_list) if following_list else 0
        is_following = bool(is_following_record)
        response_data = {
            "user": user_record,
            "stats": {
                "posts_count": posts_count,
                "followers_count": followers_count,
                "following_count": following_count,
            },
            "is_following": is_following,
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "User profile retrieved successfully",
        "data": {
            "data": user_info,
            "result_1": posts_list_1,
            "result_2": followers_list_2,
            "result_3": following_list_2,
            "result_4": is_following_record,
            "result_5": posts_count,
            "result_6": followers_count,
            "result_7": following_count,
            "result_8": is_following,
            "result_9": response_data_1,
        },
    }
    return res


async def delete_comments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Comments)
    query = query.filter(and_(models.Comments.id == id))

    comment_record = query.first()

    comment_record = (
        (
            comment_record.to_dict()
            if hasattr(comment_record, "to_dict")
            else vars(comment_record)
        )
        if comment_record
        else comment_record
    )

    # Return 404 if comment not found
    if comment_record is None:

        # Comment not found error
        raise HTTPException(status_code=404, detail="Comment not found")
    else:
        pass

    # Verify user owns the comment
    if comment_record.user_id == "request.state.token_user_data.user_id":
        pass

    else:

        # User does not own this comment
        raise HTTPException(
            status_code=403, detail="Forbidden: You do not own this comment"
        )

    query = db.query(models.Comments)
    query = query.filter(and_(models.Comments.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        deleted_comment = record_to_delete.to_dict()
    else:
        deleted_comment = record_to_delete

    res = {
        "status": 200,
        "message": "Comment deleted successfully",
        "data": {"data": comment_record, "result_1": deleted_comment},
    }
    return res


async def get_follows_following(
    request: Request,
    db: Session,
    user_id: Union[int, float],
):

    users = aliased(models.Users)
    query = db.query(models.Follows, users)

    query = query.join(users, and_(models.Follows.id == follows["following_id"]))
    query = query.filter(and_(models.Follows.follower_id == user_id))

    following_list = query.all()
    following_list = (
        [
            {
                "following_list_1": (
                    s1.to_dict() if hasattr(s1, "to_dict") else s1.__dict__
                ),
                "following_list_2": (
                    s2.to_dict() if hasattr(s2, "to_dict") else s2.__dict__
                ),
            }
            for s1, s2 in following_list
        ]
        if following_list
        else following_list
    )

    res = {
        "status": 200,
        "message": "Following retrieved successfully",
        "data": {"items": following_list},
    }
    return res


async def get_users_search(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_rows = query.all()
    users_rows = (
        [new_data.to_dict() for new_data in users_rows] if users_rows else users_rows
    )

    res = {"status": 200, "message": "Success", "data": {"items": users_rows}}
    return res


async def post_likes(
    request: Request,
    db: Session,
    raw_data: schemas.PostLikes,
):
    post_id: Union[int, float] = raw_data.post_id

    query = db.query(models.Posts)
    query = query.filter(and_(models.Posts.id == post_id))

    post_record_1 = query.first()

    post_record_1 = (
        (
            post_record_1.to_dict()
            if hasattr(post_record_1, "to_dict")
            else vars(post_record_1)
        )
        if post_record_1
        else post_record_1
    )

    # Return 404 if post not found
    if post_record is None:

        # Post not found error
        raise HTTPException(status_code=404, detail="Post not found")
    else:
        pass

    query = db.query(models.Likes)
    query = query.filter(
        and_(
            models.Likes.user_id == request.state.token_user_data.id,
            models.Likes.post_id == post_id,
        )
    )
    already_liked = query.count() > 0

    # Return 409 if already liked
    if already_liked:

        # Post already liked
        raise HTTPException(status_code=409, detail="Post already liked")
    else:
        pass

    record_to_be_added = {
        "post_id": post_id,
        "user_id": request.state.token_user_data.id,
    }
    new_likes = models.Likes(**record_to_be_added)
    db.add(new_likes)
    db.commit()
    db.refresh(new_likes)
    created_like = new_likes.to_dict()

    res = {
        "status": 201,
        "message": "Liked successfully",
        "data": {
            "data": post_record_1,
            "result_1": already_liked,
            "result_2": created_like,
        },
    }
    return res


async def get_likes(
    request: Request,
    db: Session,
    post_id: Union[int, float],
):

    users = aliased(models.Users)
    query = db.query(models.Likes, users)

    query = query.join(users, and_(models.Likes.id == likes["user_id"]))
    query = query.filter(and_(models.Likes.post_id == post_id))

    likers_list = query.all()
    likers_list = (
        [
            {
                "likers_list_1": (
                    s1.to_dict() if hasattr(s1, "to_dict") else s1.__dict__
                ),
                "likers_list_2": (
                    s2.to_dict() if hasattr(s2, "to_dict") else s2.__dict__
                ),
            }
            for s1, s2 in likers_list
        ]
        if likers_list
        else likers_list
    )

    res = {
        "status": 200,
        "message": "Likes retrieved successfully",
        "data": {"items": likers_list},
    }
    return res


async def post_comments(
    request: Request,
    db: Session,
    raw_data: schemas.PostComments,
):
    post_id: Union[int, float] = raw_data.post_id
    text: str = raw_data.text

    # Ensure text is not longer than 2000 characters
    if text > 2000:

        # Text too long
        raise HTTPException(
            status_code=400, detail="Comment text cannot exceed 2000 characters"
        )
    else:
        pass

    query = db.query(models.Posts)
    query = query.filter(and_(models.Posts.id == post_id))

    post_record_2 = query.first()

    post_record_2 = (
        (
            post_record_2.to_dict()
            if hasattr(post_record_2, "to_dict")
            else vars(post_record_2)
        )
        if post_record_2
        else post_record_2
    )

    # Return 404 if post not found
    if post_record is None:

        # Post not found
        raise HTTPException(status_code=404, detail="Post not found")
    else:
        pass

    record_to_be_added = {
        "text": text,
        "post_id": post_id,
        "user_id": request.state.token_user_data.id,
    }
    new_comments = models.Comments(**record_to_be_added)
    db.add(new_comments)
    db.commit()
    db.refresh(new_comments)
    created_comment = new_comments.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == request.state.token_user_data.id))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    # Combine comment and user data
    response_data: dict = created_comment

    res = {
        "status": 201,
        "message": "Comment added successfully",
        "data": {
            "data": post_record_2,
            "result_1": created_comment,
            "result_2": user_record,
        },
    }
    return res


async def get_comments(
    request: Request,
    db: Session,
    post_id: Union[int, float],
    page: Union[int, float],
    limit: Union[int, float],
):

    users = aliased(models.Users)
    query = db.query(models.Comments, users)

    query = query.join(users, and_(models.Comments.id == comments["user_id"]))
    query = query.filter(and_(models.Comments.post_id == post_id))

    query = query.order_by(models.Comments.created_at_dt.desc())

    query = query.limit(limit)

    comments_list_1 = query.all()
    comments_list_1 = (
        [
            {
                "comments_list_1_1": (
                    s1.to_dict() if hasattr(s1, "to_dict") else s1.__dict__
                ),
                "comments_list_1_2": (
                    s2.to_dict() if hasattr(s2, "to_dict") else s2.__dict__
                ),
            }
            for s1, s2 in comments_list_1
        ]
        if comments_list_1
        else comments_list_1
    )

    query = db.query(models.Comments)
    query = query.filter(and_(models.Comments.post_id == post_id))

    total_count = query.all()
    total_count = (
        [new_data.to_dict() for new_data in total_count] if total_count else total_count
    )

    # Calculate pagination info from inputs and total count
    pagination_meta: dict = {}

    res = {
        "status": 200,
        "message": "Comments retrieved successfully",
        "data": {"data": comments_list_1, "result_1": total_count},
    }
    return res


async def get_users_profile(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == request.state.token_user_data.id))

    user_data = query.first()

    user_data = (
        (user_data.to_dict() if hasattr(user_data, "to_dict") else vars(user_data))
        if user_data
        else user_data
    )

    query = db.query(models.Posts)
    query = query.filter(and_(models.Posts.user_id == request.state.token_user_data.id))

    articles_list = query.all()
    articles_list = (
        [new_data.to_dict() for new_data in articles_list]
        if articles_list
        else articles_list
    )

    query = db.query(models.Follows)
    query = query.filter(
        and_(models.Follows.following_id == request.state.token_user_data.id)
    )

    followers_list_1 = query.all()
    followers_list_1 = (
        [new_data.to_dict() for new_data in followers_list_1]
        if followers_list_1
        else followers_list_1
    )

    query = db.query(models.Follows)
    query = query.filter(
        and_(models.Follows.follower_id == request.state.token_user_data.id)
    )

    following_list_1 = query.all()
    following_list_1 = (
        [new_data.to_dict() for new_data in following_list_1]
        if following_list_1
        else following_list_1
    )

    # Return 404 if user not found
    if user_record is None:

        # User not found
        raise HTTPException(status_code=404, detail="User not found")
    else:
        pass

    res = {
        "status": 200,
        "message": "Profile retrieved successfully",
        "data": {
            "data": user_data,
            "result_1": articles_list,
            "result_2": followers_list_1,
            "result_3": following_list_1,
        },
    }
    return res


async def post_saved_posts(
    request: Request,
    db: Session,
    raw_data: schemas.PostSavedPosts,
):
    post_id: Union[int, float] = raw_data.post_id

    query = db.query(models.Posts)
    query = query.filter(and_(models.Posts.id == post_id))

    post_record = query.first()

    post_record = (
        (
            post_record.to_dict()
            if hasattr(post_record, "to_dict")
            else vars(post_record)
        )
        if post_record
        else post_record
    )

    # Return 400 if post does not exist
    if post_record is None:

        # Post not found error
        raise HTTPException(status_code=400, detail="Invalid post_id")
    else:
        pass

    query = db.query(models.SavedPosts)
    query = query.filter(
        and_(
            models.SavedPosts.user_id == request.state.token_user_data.id,
            models.SavedPosts.post_id == post_id,
        )
    )
    already_saved = query.count() > 0

    # Return 409 if post is already saved
    if already_saved is not None:

        # Post already saved
        raise HTTPException(status_code=409, detail="Post already saved")
    else:
        pass

    record_to_be_added = {
        "post_id": post_id,
        "user_id": request.state.token_user_data.id,
    }
    new_saved_posts = models.SavedPosts(**record_to_be_added)
    db.add(new_saved_posts)
    db.commit()
    db.refresh(new_saved_posts)
    saved_post_record = new_saved_posts.to_dict()

    res = {
        "status": 200,
        "message": "Post saved successfully",
        "data": {"saved_post": saved_post_record},
    }
    return res


async def delete_saved_posts(
    request: Request,
    db: Session,
    post_id: Union[int, float],
):

    # Check if post_id is provided in queryParams
    if post_id is None:

        # post_id is required
        raise HTTPException(status_code=400, detail="post_id is required")
    else:
        pass

    query = db.query(models.SavedPosts)
    query = query.filter(
        and_(
            models.SavedPosts.user_id == request.state.token_user_data.id,
            models.SavedPosts.post_id == post_id,
        )
    )

    saved_post_record_1 = query.first()

    saved_post_record_1 = (
        (
            saved_post_record_1.to_dict()
            if hasattr(saved_post_record_1, "to_dict")
            else vars(saved_post_record_1)
        )
        if saved_post_record_1
        else saved_post_record_1
    )

    # Return 404 if saved post not found
    if saved_post_record is None:

        # Saved post not found
        raise HTTPException(status_code=404, detail="Saved post not found")
    else:
        pass

    query = db.query(models.SavedPosts)
    query = query.filter(and_(models.SavedPosts.id == saved_post_record["id"]))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        deleted_record = record_to_delete.to_dict()
    else:
        deleted_record = record_to_delete

    res = {
        "status": 200,
        "message": "Post unsaved successfully",
        "data": {"success": True},
    }
    return res


async def get_saved_posts(
    request: Request,
    db: Session,
    page: Union[int, float],
    limit: Union[int, float],
):

    posts = aliased(models.Posts)
    query = db.query(models.SavedPosts, posts)

    query = query.join(posts, and_(models.SavedPosts.id == saved_posts["post_id"]))
    query = query.filter(
        and_(models.SavedPosts.user_id == request.state.token_user_data.id)
    )

    query = query.order_by(models.SavedPosts.saved_posts.created_at.desc())

    query = query.limit(limit)

    saved_posts_list = query.all()
    saved_posts_list = (
        [
            {
                "saved_posts_list_1": (
                    s1.to_dict() if hasattr(s1, "to_dict") else s1.__dict__
                ),
                "saved_posts_list_2": (
                    s2.to_dict() if hasattr(s2, "to_dict") else s2.__dict__
                ),
            }
            for s1, s2 in saved_posts_list
        ]
        if saved_posts_list
        else saved_posts_list
    )

    # Count likes and comments for each post in the list

    try:
        posts_with_counts = []
        for sp in saved_posts_list or []:
            post_id = sp.get("posts", {}).get("id")
            if post_id:
                likes_count = (
                    db.query(models.Likes)
                    .filter(models.Likes.post_id == post_id)
                    .count()
                )
                comments_count = (
                    db.query(models.Comments)
                    .filter(models.Comments.post_id == post_id)
                    .count()
                )
                post_data = sp.copy()
                post_data["likes_count"] = likes_count
                post_data["comments_count"] = comments_count
                posts_with_counts.append(post_data)
            else:
                posts_with_counts.append(sp)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    # Return 404 if no saved posts found
    if posts_with_counts == "":

        # No saved posts found
        raise HTTPException(status_code=404, detail="No saved posts found")
    else:
        pass

    res = {
        "status": 200,
        "message": "Saved posts retrieved successfully",
        "data": {"data": saved_posts_list, "result_1": posts_with_counts},
    }
    return res


async def post_blocks(
    request: Request,
    db: Session,
    raw_data: schemas.PostBlocks,
):
    blocked_id: Union[int, float] = raw_data.blocked_id

    # Ensure user cannot block themselves
    if request.state.token_user_data.id == blocked_id:

        # Cannot block yourself
        raise HTTPException(status_code=400, detail="You cannot block yourself.")
    else:
        pass

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == blocked_id))

    user_to_block = query.first()

    user_to_block = (
        (
            user_to_block.to_dict()
            if hasattr(user_to_block, "to_dict")
            else vars(user_to_block)
        )
        if user_to_block
        else user_to_block
    )

    # Return 404 if user does not exist
    if user_to_block is None:

        # User not found
        raise HTTPException(status_code=404, detail="User not found.")
    else:
        pass

    query = db.query(models.Blocks)
    query = query.filter(
        and_(
            models.Blocks.blocker_id == request.state.token_user_data.id,
            models.Blocks.blocked_id == blocked_id,
        )
    )
    block_already_exists = query.count() > 0

    # Return 409 if already blocked
    if block_already_exists:

        # Block already exists
        raise HTTPException(
            status_code=409, detail="You have already blocked this user."
        )
    else:
        pass

    query = db.query(models.Follows)
    query = query.filter(
        and_(
            models.Follows.follower_id == request.state.token_user_data.id,
            models.Follows.following_id == blocked_id,
        )
    )

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        deleted_follow = record_to_delete.to_dict()
    else:
        deleted_follow = record_to_delete

    record_to_be_added = {
        "blocked_id": blocked_id,
        "blocker_id": request.state.token_user_data.id,
    }
    new_blocks = models.Blocks(**record_to_be_added)
    db.add(new_blocks)
    db.commit()
    db.refresh(new_blocks)
    created_block = new_blocks.to_dict()

    res = {
        "status": 201,
        "message": "User blocked successfully",
        "data": {
            "data": user_to_block,
            "result_1": block_already_exists,
            "result_2": deleted_follow,
            "result_3": created_block,
        },
    }
    return res


async def get_notifications(
    request: Request,
    db: Session,
    page: Union[int, float],
    limit: Union[int, float],
    unreadOnly: str,
):

    from_users = aliased(models.Users)
    query = db.query(models.Notifications, from_users)

    query = query.join(
        from_users, and_(models.Notifications.id == notifications["actor_id"])
    )
    query = query.filter(
        and_(
            models.Notifications.user_id == request.state.token_user_data.id,
            models.Notifications.is_read == 0,
        )
    )

    query = query.order_by(models.Notifications.created_at.desc())

    query = query.limit(limit)

    notifications_list = query.all()
    notifications_list = (
        [
            {
                "notifications_list_1": (
                    s1.to_dict() if hasattr(s1, "to_dict") else s1.__dict__
                ),
                "notifications_list_2": (
                    s2.to_dict() if hasattr(s2, "to_dict") else s2.__dict__
                ),
            }
            for s1, s2 in notifications_list
        ]
        if notifications_list
        else notifications_list
    )

    # Return 404 if no notifications found
    if notifications_list is None:

        # No notifications found
        raise HTTPException(status_code=404, detail="No notifications found")
    else:
        pass

    res = {
        "status": 200,
        "message": "Notifications retrieved successfully",
        "data": {"items": notifications_list},
    }
    return res


async def delete_blocks(
    request: Request,
    db: Session,
    blocked_id: Union[int, float],
):

    # Check if blocked_id query param is provided
    if blocked_id is None:

        # blocked_id is required
        raise HTTPException(status_code=400, detail="blocked_id is required")
    else:
        pass

    query = db.query(models.Blocks)
    query = query.filter(
        and_(
            models.Blocks.blocker_id == request.state.token_user_data,
            models.Blocks.blocked_id == blocked_id,
        )
    )

    block_record = query.first()

    block_record = (
        (
            block_record.to_dict()
            if hasattr(block_record, "to_dict")
            else vars(block_record)
        )
        if block_record
        else block_record
    )

    # Return 404 if block record not found
    if block_record is None:

        # Block record not found
        raise HTTPException(status_code=404, detail="Block record not found")
    else:
        pass

    query = db.query(models.Blocks)
    query = query.filter(
        and_(
            models.Blocks.blocker_id == request.state.token_user_data,
            models.Blocks.blocked_id == blocked_id,
        )
    )

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        deleted_block = record_to_delete.to_dict()
    else:
        deleted_block = record_to_delete

    res = {
        "status": 200,
        "message": "User unblocked successfully",
        "data": {"success": True},
    }
    return res
