from pydantic import BaseModel, EmailStr
from typing import List, Optional
from datetime import datetime


class UserAddress(BaseModel):
    """User's saved address"""
    id: Optional[str] = None
    full_name: str
    street_address: str
    city: str
    state: str
    postal_code: str
    country: str
    phone_number: str
    is_default: bool = False

class User(BaseModel):
    username: str
    email: EmailStr
    password: str
    addresses: Optional[List[UserAddress]] = []

class ProfileUpdate(BaseModel):
    username: Optional[str] = None
    email: Optional[EmailStr] = None

class Login(BaseModel):
    email: EmailStr
    password: str


class OrderItem(BaseModel):
    """Item in an order"""
    product_id: str
    product_name: str
    quantity: int
    price: float  # Price at time of order
    image: str


class ShippingAddress(BaseModel):
    """Shipping address for the order"""
    full_name: str
    street_address: str
    city: str
    state: str
    postal_code: str
    country: str
    phone_number: str


class Order(BaseModel):
    """Order model for handling customer orders"""
    order_number: str
    user_id: Optional[str] = None  # User ID from auth
    user_email: EmailStr
    items: List[OrderItem]
    subtotal: float
    tax: float
    shipping_cost: float
    total: float
    status: str = "pending"  # pending, processing, shipped, delivered, cancelled
    payment_method: str  # credit_card, debit_card, paypal, etc.
    payment_status: str = "pending"  # pending, completed, failed
    shipping_address: ShippingAddress
    order_date: Optional[datetime] = None
    estimated_delivery: Optional[str] = None
    tracking_number: Optional[str] = None
    notes: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


class Product(BaseModel):
    """Product model for the e-commerce store"""
    id: Optional[str] = None
    name: str
    description: str
    price: float
    category: str
    image: str
    stock: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


class OrderUpdate(BaseModel):
    """Model for updating order status"""
    status: Optional[str] = None
    tracking_number: Optional[str] = None
    payment_status: Optional[str] = None
    notes: Optional[str] = None