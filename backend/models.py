from pydantic import BaseModel, Field, EmailStr
from typing import Optional, List
from datetime import datetime
from enum import Enum

# Enums
class UserRole(str, Enum):
    CUSTOMER = "customer"
    ADMIN = "admin"

class CylinderType(str, Enum):
    KG_5 = "5KG"
    KG_14 = "14KG"
    KG_19 = "19KG"

class OrderStatus(str, Enum):
    RECEIVED = "received"
    DISPATCHED = "dispatched"
    ON_THE_WAY = "on_the_way"
    DELIVERED = "delivered"

class PaymentMethod(str, Enum):
    UPI = "upi"
    CARD = "card"
    NET_BANKING = "net_banking"
    COD = "cod"

class PaymentStatus(str, Enum):
    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"

# User Models
class UserRegister(BaseModel):
    full_name: str
    email: EmailStr
    phone: str
    password: str
    address: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id: str
    full_name: str
    email: str
    phone: str
    address: str
    role: UserRole
    created_at: datetime

class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None

class PasswordChange(BaseModel):
    old_password: str
    new_password: str

# Cylinder Price Models
class CylinderPrice(BaseModel):
    id: Optional[str] = None
    cylinder_type: CylinderType
    price: float
    updated_at: datetime
    updated_by: Optional[str] = None

class CylinderPriceUpdate(BaseModel):
    price: float

# Order Models
class OrderCreate(BaseModel):
    customer_name: str
    contact_number: str
    delivery_address: str
    cylinder_type: CylinderType
    quantity: int
    coupon_code: Optional[str] = None

class OrderResponse(BaseModel):
    id: str
    user_id: str
    customer_name: str
    contact_number: str
    delivery_address: str
    cylinder_type: CylinderType
    quantity: int
    price_per_unit: float
    discount: float
    total_amount: float
    payment_method: Optional[PaymentMethod] = None
    payment_status: PaymentStatus
    order_status: OrderStatus
    coupon_code: Optional[str] = None
    created_at: datetime
    updated_at: datetime

class OrderStatusUpdate(BaseModel):
    order_status: OrderStatus

class PaymentComplete(BaseModel):
    order_id: str
    payment_method: PaymentMethod
    transaction_id: Optional[str] = None

# Coupon Models
class CouponCreate(BaseModel):
    code: str
    discount_amount: float
    discount_type: str  # "fixed" or "percentage"
    expiry_date: datetime
    usage_limit: int
    is_active: bool = True
    customer_specific: bool = False
    customer_id: Optional[str] = None

class CouponResponse(BaseModel):
    id: str
    code: str
    discount_amount: float
    discount_type: str
    expiry_date: datetime
    usage_limit: int
    used_count: int
    is_active: bool
    customer_specific: bool
    customer_id: Optional[str] = None
    created_by: str
    created_at: datetime

class CouponValidate(BaseModel):
    code: str
    order_amount: float

# Offer Models
class OfferCreate(BaseModel):
    title: str
    description: str
    discount_percentage: float
    banner_image: str  # base64
    is_active: bool = True
    valid_from: datetime
    valid_to: datetime

class OfferResponse(BaseModel):
    id: str
    title: str
    description: str
    discount_percentage: float
    banner_image: str
    is_active: bool
    valid_from: datetime
    valid_to: datetime
    created_by: str
    created_at: datetime

class OfferUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    discount_percentage: Optional[float] = None
    banner_image: Optional[str] = None
    is_active: Optional[bool] = None
    valid_from: Optional[datetime] = None
    valid_to: Optional[datetime] = None

# Auth Models
class Token(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse
