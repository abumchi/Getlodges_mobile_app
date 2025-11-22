from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional
from datetime import datetime
from bson import ObjectId

class PyObjectId(ObjectId):
    @classmethod
    def __get_validators__(cls):
        yield cls.validate

    @classmethod
    def validate(cls, v):
        if not ObjectId.is_valid(v):
            raise ValueError("Invalid ObjectId")
        return ObjectId(v)

    @classmethod
    def __get_pydantic_json_schema__(cls, field_schema):
        field_schema.update(type="string")


# User Models
class UserRegister(BaseModel):
    email: EmailStr
    password: str
    name: str
    phone: str
    userType: str  # "landlord" or "tenant"

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserUpdate(BaseModel):
    name: Optional[str] = None
    phone: Optional[str] = None
    profilePhoto: Optional[str] = None
    bio: Optional[str] = None

class UserResponse(BaseModel):
    id: str
    email: str
    name: str
    phone: str
    userType: str
    profilePhoto: Optional[str] = None
    bio: Optional[str] = None
    createdAt: datetime


# Property Models
class PropertyCreate(BaseModel):
    title: str
    description: str
    price: float
    location: str
    city: str
    roomType: str  # "single", "double", "studio", "flat"
    amenities: List[str] = []
    images: List[str] = []  # base64 images
    availableFrom: str
    furnished: bool = True
    billsIncluded: bool = False
    deposit: Optional[float] = None
    minimumStay: Optional[str] = None

class PropertyUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = None
    location: Optional[str] = None
    city: Optional[str] = None
    roomType: Optional[str] = None
    amenities: Optional[List[str]] = None
    images: Optional[List[str]] = None
    availableFrom: Optional[str] = None
    furnished: Optional[bool] = None
    billsIncluded: Optional[bool] = None
    deposit: Optional[float] = None
    minimumStay: Optional[str] = None
    status: Optional[str] = None

class PropertyResponse(BaseModel):
    id: str
    ownerId: str
    ownerName: str
    ownerPhone: str
    ownerPhoto: Optional[str] = None
    title: str
    description: str
    price: float
    location: str
    city: str
    roomType: str
    amenities: List[str]
    images: List[str]
    availableFrom: str
    furnished: bool
    billsIncluded: bool
    deposit: Optional[float] = None
    minimumStay: Optional[str] = None
    status: str  # "available", "rented"
    createdAt: datetime
    isFavorite: bool = False


# Favorite Models
class FavoriteCreate(BaseModel):
    propertyId: str

class FavoriteResponse(BaseModel):
    id: str
    userId: str
    propertyId: str
    createdAt: datetime


# Message Models
class MessageCreate(BaseModel):
    receiverId: str
    propertyId: str
    message: str

class MessageResponse(BaseModel):
    id: str
    propertyId: str
    senderId: str
    senderName: str
    receiverId: str
    receiverName: str
    message: str
    timestamp: datetime
    read: bool

class ConversationResponse(BaseModel):
    userId: str
    userName: str
    userPhoto: Optional[str] = None
    propertyId: str
    propertyTitle: str
    lastMessage: str
    lastMessageTime: datetime
    unreadCount: int
