from fastapi import FastAPI, APIRouter, HTTPException, Query
from fastapi.responses import JSONResponse
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from typing import List, Optional
from datetime import datetime
from bson import ObjectId
import bcrypt

from models import (
    UserRegister, UserLogin, UserUpdate, UserResponse,
    PropertyCreate, PropertyUpdate, PropertyResponse,
    FavoriteCreate, FavoriteResponse,
    MessageCreate, MessageResponse, ConversationResponse
)

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# Helper functions
def object_id_to_str(obj):
    """Convert ObjectId to string in MongoDB documents"""
    if isinstance(obj, dict):
        return {k: object_id_to_str(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [object_id_to_str(item) for item in obj]
    elif isinstance(obj, ObjectId):
        return str(obj)
    return obj


# ==================== AUTH ROUTES ====================

@api_router.post("/auth/register")
async def register(user: UserRegister):
    """Register a new user"""
    try:
        # Check if user already exists
        existing_user = await db.users.find_one({"email": user.email})
        if existing_user:
            raise HTTPException(status_code=400, detail="Email already registered")
        
        # Hash password
        hashed_password = bcrypt.hashpw(user.password.encode('utf-8'), bcrypt.gensalt())
        
        # Create user document
        user_doc = {
            "email": user.email,
            "password": hashed_password.decode('utf-8'),
            "name": user.name,
            "phone": user.phone,
            "userType": user.userType,
            "profilePhoto": None,
            "bio": None,
            "createdAt": datetime.utcnow()
        }
        
        result = await db.users.insert_one(user_doc)
        user_doc["_id"] = result.inserted_id
        
        return {
            "message": "User registered successfully",
            "user": {
                "id": str(result.inserted_id),
                "email": user.email,
                "name": user.name,
                "phone": user.phone,
                "userType": user.userType,
                "profilePhoto": None,
                "bio": None,
                "createdAt": user_doc["createdAt"]
            }
        }
    except HTTPException as e:
        raise e
    except Exception as e:
        logger.error(f"Registration error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@api_router.post("/auth/login")
async def login(credentials: UserLogin):
    """Login user"""
    try:
        # Find user
        user = await db.users.find_one({"email": credentials.email})
        if not user:
            raise HTTPException(status_code=401, detail="Invalid credentials")
        
        # Verify password
        if not bcrypt.checkpw(credentials.password.encode('utf-8'), user["password"].encode('utf-8')):
            raise HTTPException(status_code=401, detail="Invalid credentials")
        
        return {
            "message": "Login successful",
            "user": {
                "id": str(user["_id"]),
                "email": user["email"],
                "name": user["name"],
                "phone": user["phone"],
                "userType": user["userType"],
                "profilePhoto": user.get("profilePhoto"),
                "bio": user.get("bio"),
                "createdAt": user["createdAt"]
            }
        }
    except HTTPException as e:
        raise e
    except Exception as e:
        logger.error(f"Login error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# ==================== USER ROUTES ====================

@api_router.get("/users/{user_id}")
async def get_user(user_id: str):
    """Get user profile"""
    try:
        user = await db.users.find_one({"_id": ObjectId(user_id)})
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        return {
            "id": str(user["_id"]),
            "email": user["email"],
            "name": user["name"],
            "phone": user["phone"],
            "userType": user["userType"],
            "profilePhoto": user.get("profilePhoto"),
            "bio": user.get("bio"),
            "createdAt": user["createdAt"]
        }
    except HTTPException as e:
        raise e
    except Exception as e:
        logger.error(f"Get user error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@api_router.put("/users/{user_id}")
async def update_user(user_id: str, user_update: UserUpdate):
    """Update user profile"""
    try:
        update_data = {k: v for k, v in user_update.dict().items() if v is not None}
        
        if not update_data:
            raise HTTPException(status_code=400, detail="No data to update")
        
        result = await db.users.update_one(
            {"_id": ObjectId(user_id)},
            {"$set": update_data}
        )
        
        if result.matched_count == 0:
            raise HTTPException(status_code=404, detail="User not found")
        
        user = await db.users.find_one({"_id": ObjectId(user_id)})
        
        return {
            "message": "Profile updated successfully",
            "user": {
                "id": str(user["_id"]),
                "email": user["email"],
                "name": user["name"],
                "phone": user["phone"],
                "userType": user["userType"],
                "profilePhoto": user.get("profilePhoto"),
                "bio": user.get("bio"),
                "createdAt": user["createdAt"]
            }
        }
    except HTTPException as e:
        raise e
    except Exception as e:
        logger.error(f"Update user error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# ==================== PROPERTY ROUTES ====================

@api_router.post("/properties")
async def create_property(property_data: PropertyCreate, owner_id: str = Query(...)):
    """Create a new property listing"""
    try:
        # Verify owner exists
        owner = await db.users.find_one({"_id": ObjectId(owner_id)})
        if not owner:
            raise HTTPException(status_code=404, detail="Owner not found")
        
        property_doc = {
            **property_data.dict(),
            "ownerId": owner_id,
            "status": "available",
            "createdAt": datetime.utcnow()
        }
        
        result = await db.properties.insert_one(property_doc)
        
        return {
            "message": "Property created successfully",
            "propertyId": str(result.inserted_id)
        }
    except HTTPException as e:
        raise e
    except Exception as e:
        logger.error(f"Create property error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@api_router.get("/properties")
async def get_properties(
    user_id: Optional[str] = Query(None),
    city: Optional[str] = Query(None),
    min_price: Optional[float] = Query(None),
    max_price: Optional[float] = Query(None),
    room_type: Optional[str] = Query(None),
    owner_id: Optional[str] = Query(None)
):
    """Get all properties with optional filters"""
    try:
        query = {"status": "available"}
        
        if city:
            query["city"] = {"$regex": city, "$options": "i"}
        if min_price is not None:
            query["price"] = {"$gte": min_price}
        if max_price is not None:
            query.setdefault("price", {})["$lte"] = max_price
        if room_type:
            query["roomType"] = room_type
        if owner_id:
            query["ownerId"] = owner_id
        
        properties = await db.properties.find(query).sort("createdAt", -1).to_list(1000)
        
        result = []
        for prop in properties:
            # Get owner details
            owner = await db.users.find_one({"_id": ObjectId(prop["ownerId"])})
            
            # Check if favorite
            is_favorite = False
            if user_id:
                favorite = await db.favorites.find_one({
                    "userId": user_id,
                    "propertyId": str(prop["_id"])
                })
                is_favorite = favorite is not None
            
            result.append({
                "id": str(prop["_id"]),
                "ownerId": prop["ownerId"],
                "ownerName": owner["name"] if owner else "Unknown",
                "ownerPhone": owner["phone"] if owner else "",
                "ownerPhoto": owner.get("profilePhoto") if owner else None,
                "title": prop["title"],
                "description": prop["description"],
                "price": prop["price"],
                "location": prop["location"],
                "city": prop["city"],
                "roomType": prop["roomType"],
                "amenities": prop["amenities"],
                "images": prop["images"],
                "availableFrom": prop["availableFrom"],
                "furnished": prop["furnished"],
                "billsIncluded": prop["billsIncluded"],
                "deposit": prop.get("deposit"),
                "minimumStay": prop.get("minimumStay"),
                "status": prop["status"],
                "createdAt": prop["createdAt"],
                "isFavorite": is_favorite
            })
        
        return {"properties": result}
    except Exception as e:
        logger.error(f"Get properties error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@api_router.get("/properties/{property_id}")
async def get_property(property_id: str, user_id: Optional[str] = Query(None)):
    """Get single property details"""
    try:
        prop = await db.properties.find_one({"_id": ObjectId(property_id)})
        if not prop:
            raise HTTPException(status_code=404, detail="Property not found")
        
        # Get owner details
        owner = await db.users.find_one({"_id": ObjectId(prop["ownerId"])})
        
        # Check if favorite
        is_favorite = False
        if user_id:
            favorite = await db.favorites.find_one({
                "userId": user_id,
                "propertyId": property_id
            })
            is_favorite = favorite is not None
        
        return {
            "id": str(prop["_id"]),
            "ownerId": prop["ownerId"],
            "ownerName": owner["name"] if owner else "Unknown",
            "ownerPhone": owner["phone"] if owner else "",
            "ownerPhoto": owner.get("profilePhoto") if owner else None,
            "title": prop["title"],
            "description": prop["description"],
            "price": prop["price"],
            "location": prop["location"],
            "city": prop["city"],
            "roomType": prop["roomType"],
            "amenities": prop["amenities"],
            "images": prop["images"],
            "availableFrom": prop["availableFrom"],
            "furnished": prop["furnished"],
            "billsIncluded": prop["billsIncluded"],
            "deposit": prop.get("deposit"),
            "minimumStay": prop.get("minimumStay"),
            "status": prop["status"],
            "createdAt": prop["createdAt"],
            "isFavorite": is_favorite
        }
    except HTTPException as e:
        raise e
    except Exception as e:
        logger.error(f"Get property error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@api_router.put("/properties/{property_id}")
async def update_property(property_id: str, property_update: PropertyUpdate):
    """Update property listing"""
    try:
        update_data = {k: v for k, v in property_update.dict().items() if v is not None}
        
        if not update_data:
            raise HTTPException(status_code=400, detail="No data to update")
        
        result = await db.properties.update_one(
            {"_id": ObjectId(property_id)},
            {"$set": update_data}
        )
        
        if result.matched_count == 0:
            raise HTTPException(status_code=404, detail="Property not found")
        
        return {"message": "Property updated successfully"}
    except HTTPException as e:
        raise e
    except Exception as e:
        logger.error(f"Update property error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@api_router.delete("/properties/{property_id}")
async def delete_property(property_id: str):
    """Delete property listing"""
    try:
        result = await db.properties.delete_one({"_id": ObjectId(property_id)})
        
        if result.deleted_count == 0:
            raise HTTPException(status_code=404, detail="Property not found")
        
        return {"message": "Property deleted successfully"}
    except HTTPException as e:
        raise e
    except Exception as e:
        logger.error(f"Delete property error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# ==================== FAVORITE ROUTES ====================

@api_router.post("/favorites")
async def add_favorite(favorite: FavoriteCreate, user_id: str = Query(...)):
    """Add property to favorites"""
    try:
        # Check if already favorited
        existing = await db.favorites.find_one({
            "userId": user_id,
            "propertyId": favorite.propertyId
        })
        
        if existing:
            raise HTTPException(status_code=400, detail="Already in favorites")
        
        favorite_doc = {
            "userId": user_id,
            "propertyId": favorite.propertyId,
            "createdAt": datetime.utcnow()
        }
        
        result = await db.favorites.insert_one(favorite_doc)
        
        return {
            "message": "Added to favorites",
            "favoriteId": str(result.inserted_id)
        }
    except HTTPException as e:
        raise e
    except Exception as e:
        logger.error(f"Add favorite error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@api_router.get("/favorites")
async def get_favorites(user_id: str = Query(...)):
    """Get user's favorite properties"""
    try:
        favorites = await db.favorites.find({"userId": user_id}).to_list(1000)
        
        result = []
        for fav in favorites:
            prop = await db.properties.find_one({"_id": ObjectId(fav["propertyId"])})
            if prop:
                owner = await db.users.find_one({"_id": ObjectId(prop["ownerId"])})
                
                result.append({
                    "id": str(prop["_id"]),
                    "ownerId": prop["ownerId"],
                    "ownerName": owner["name"] if owner else "Unknown",
                    "ownerPhone": owner["phone"] if owner else "",
                    "ownerPhoto": owner.get("profilePhoto") if owner else None,
                    "title": prop["title"],
                    "description": prop["description"],
                    "price": prop["price"],
                    "location": prop["location"],
                    "city": prop["city"],
                    "roomType": prop["roomType"],
                    "amenities": prop["amenities"],
                    "images": prop["images"],
                    "availableFrom": prop["availableFrom"],
                    "furnished": prop["furnished"],
                    "billsIncluded": prop["billsIncluded"],
                    "deposit": prop.get("deposit"),
                    "minimumStay": prop.get("minimumStay"),
                    "status": prop["status"],
                    "createdAt": prop["createdAt"],
                    "isFavorite": True
                })
        
        return {"favorites": result}
    except Exception as e:
        logger.error(f"Get favorites error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@api_router.delete("/favorites/{property_id}")
async def remove_favorite(property_id: str, user_id: str = Query(...)):
    """Remove property from favorites"""
    try:
        result = await db.favorites.delete_one({
            "userId": user_id,
            "propertyId": property_id
        })
        
        if result.deleted_count == 0:
            raise HTTPException(status_code=404, detail="Favorite not found")
        
        return {"message": "Removed from favorites"}
    except HTTPException as e:
        raise e
    except Exception as e:
        logger.error(f"Remove favorite error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# ==================== MESSAGE ROUTES ====================

@api_router.post("/messages")
async def send_message(message_data: MessageCreate, sender_id: str = Query(...)):
    """Send a message"""
    try:
        message_doc = {
            "senderId": sender_id,
            "receiverId": message_data.receiverId,
            "propertyId": message_data.propertyId,
            "message": message_data.message,
            "timestamp": datetime.utcnow(),
            "read": False
        }
        
        result = await db.messages.insert_one(message_doc)
        
        return {
            "message": "Message sent",
            "messageId": str(result.inserted_id)
        }
    except Exception as e:
        logger.error(f"Send message error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@api_router.get("/messages")
async def get_messages(
    user_id: str = Query(...),
    other_user_id: str = Query(...),
    property_id: str = Query(...)
):
    """Get messages between two users for a property"""
    try:
        messages = await db.messages.find({
            "$or": [
                {"senderId": user_id, "receiverId": other_user_id, "propertyId": property_id},
                {"senderId": other_user_id, "receiverId": user_id, "propertyId": property_id}
            ]
        }).sort("timestamp", 1).to_list(1000)
        
        result = []
        for msg in messages:
            sender = await db.users.find_one({"_id": ObjectId(msg["senderId"])})
            receiver = await db.users.find_one({"_id": ObjectId(msg["receiverId"])})
            
            result.append({
                "id": str(msg["_id"]),
                "propertyId": msg["propertyId"],
                "senderId": msg["senderId"],
                "senderName": sender["name"] if sender else "Unknown",
                "receiverId": msg["receiverId"],
                "receiverName": receiver["name"] if receiver else "Unknown",
                "message": msg["message"],
                "timestamp": msg["timestamp"],
                "read": msg["read"]
            })
        
        return {"messages": result}
    except Exception as e:
        logger.error(f"Get messages error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@api_router.get("/messages/conversations")
async def get_conversations(user_id: str = Query(...)):
    """Get all conversations for a user"""
    try:
        # Get all messages where user is sender or receiver
        messages = await db.messages.find({
            "$or": [
                {"senderId": user_id},
                {"receiverId": user_id}
            ]
        }).sort("timestamp", -1).to_list(10000)
        
        # Group by conversation (property + other user)
        conversations = {}
        for msg in messages:
            other_user_id = msg["receiverId"] if msg["senderId"] == user_id else msg["senderId"]
            conv_key = f"{msg['propertyId']}_{other_user_id}"
            
            if conv_key not in conversations:
                conversations[conv_key] = {
                    "userId": other_user_id,
                    "propertyId": msg["propertyId"],
                    "lastMessage": msg["message"],
                    "lastMessageTime": msg["timestamp"],
                    "unreadCount": 0
                }
            
            # Count unread messages
            if msg["receiverId"] == user_id and not msg["read"]:
                conversations[conv_key]["unreadCount"] += 1
        
        # Enrich with user and property data
        result = []
        for conv in conversations.values():
            user = await db.users.find_one({"_id": ObjectId(conv["userId"])})
            prop = await db.properties.find_one({"_id": ObjectId(conv["propertyId"])})
            
            if user and prop:
                result.append({
                    "userId": conv["userId"],
                    "userName": user["name"],
                    "userPhoto": user.get("profilePhoto"),
                    "propertyId": conv["propertyId"],
                    "propertyTitle": prop["title"],
                    "lastMessage": conv["lastMessage"],
                    "lastMessageTime": conv["lastMessageTime"],
                    "unreadCount": conv["unreadCount"]
                })
        
        # Sort by last message time
        result.sort(key=lambda x: x["lastMessageTime"], reverse=True)
        
        return {"conversations": result}
    except Exception as e:
        logger.error(f"Get conversations error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@api_router.put("/messages/mark-read")
async def mark_messages_read(
    user_id: str = Query(...),
    other_user_id: str = Query(...),
    property_id: str = Query(...)
):
    """Mark messages as read"""
    try:
        await db.messages.update_many(
            {
                "senderId": other_user_id,
                "receiverId": user_id,
                "propertyId": property_id,
                "read": False
            },
            {"$set": {"read": True}}
        )
        
        return {"message": "Messages marked as read"}
    except Exception as e:
        logger.error(f"Mark read error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
