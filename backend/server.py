from fastapi import FastAPI, APIRouter, HTTPException, Depends, status
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
from bson import ObjectId
import os
import logging
from pathlib import Path
from typing import List, Optional
from datetime import datetime, timedelta
from models import (
    UserRegister, UserLogin, UserResponse, UserUpdate, PasswordChange,
    CylinderPrice, CylinderPriceUpdate, CylinderType,
    OrderCreate, OrderResponse, OrderStatusUpdate, PaymentComplete,
    CouponCreate, CouponResponse, CouponValidate,
    OfferCreate, OfferResponse, OfferUpdate,
    Token, UserRole, OrderStatus, PaymentStatus, PaymentMethod
)
from auth import (
    get_password_hash, verify_password, create_access_token,
    get_current_user, get_current_admin, get_current_customer
)


ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI(title="Gas Cylinder Booking API")

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# ==================== AUTHENTICATION ROUTES ====================

@api_router.post("/auth/register", response_model=Token)
async def register(user_data: UserRegister):
    """Register a new user"""
    # Check if user already exists
    existing_user = await db.users.find_one({"email": user_data.email})
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Check if phone already exists
    existing_phone = await db.users.find_one({"phone": user_data.phone})
    if existing_phone:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Phone number already registered"
        )
    
    # Hash password
    hashed_password = get_password_hash(user_data.password)
    
    # Create user document
    user_doc = {
        "full_name": user_data.full_name,
        "email": user_data.email,
        "phone": user_data.phone,
        "password": hashed_password,
        "address": user_data.address,
        "role": UserRole.CUSTOMER,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }
    
    result = await db.users.insert_one(user_doc)
    user_doc["_id"] = result.inserted_id
    
    # Create access token
    access_token = create_access_token(
        data={"sub": str(result.inserted_id), "role": UserRole.CUSTOMER}
    )
    
    # Prepare user response
    user_response = UserResponse(
        id=str(result.inserted_id),
        full_name=user_doc["full_name"],
        email=user_doc["email"],
        phone=user_doc["phone"],
        address=user_doc["address"],
        role=user_doc["role"],
        created_at=user_doc["created_at"]
    )
    
    return Token(access_token=access_token, token_type="bearer", user=user_response)


@api_router.post("/auth/login", response_model=Token)
async def login(credentials: UserLogin):
    """Login user"""
    # Find user by email
    user = await db.users.find_one({"email": credentials.email})
    if not user or not verify_password(credentials.password, user["password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )
    
    # Create access token
    access_token = create_access_token(
        data={"sub": str(user["_id"]), "role": user["role"]}
    )
    
    # Prepare user response
    user_response = UserResponse(
        id=str(user["_id"]),
        full_name=user["full_name"],
        email=user["email"],
        phone=user["phone"],
        address=user["address"],
        role=user["role"],
        created_at=user["created_at"]
    )
    
    return Token(access_token=access_token, token_type="bearer", user=user_response)


@api_router.get("/auth/me", response_model=UserResponse)
async def get_me(current_user: dict = Depends(get_current_user)):
    """Get current user profile"""
    user = await db.users.find_one({"_id": ObjectId(current_user["user_id"])})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return UserResponse(
        id=str(user["_id"]),
        full_name=user["full_name"],
        email=user["email"],
        phone=user["phone"],
        address=user["address"],
        role=user["role"],
        created_at=user["created_at"]
    )


@api_router.put("/auth/profile", response_model=UserResponse)
async def update_profile(
    updates: UserUpdate,
    current_user: dict = Depends(get_current_user)
):
    """Update user profile"""
    update_data = {k: v for k, v in updates.dict(exclude_unset=True).items() if v is not None}
    
    if not update_data:
        raise HTTPException(status_code=400, detail="No data to update")
    
    update_data["updated_at"] = datetime.utcnow()
    
    await db.users.update_one(
        {"_id": ObjectId(current_user["user_id"])},
        {"$set": update_data}
    )
    
    user = await db.users.find_one({"_id": ObjectId(current_user["user_id"])})
    
    return UserResponse(
        id=str(user["_id"]),
        full_name=user["full_name"],
        email=user["email"],
        phone=user["phone"],
        address=user["address"],
        role=user["role"],
        created_at=user["created_at"]
    )


@api_router.post("/auth/change-password")
async def change_password(
    password_data: PasswordChange,
    current_user: dict = Depends(get_current_user)
):
    """Change user password"""
    user = await db.users.find_one({"_id": ObjectId(current_user["user_id"])})
    
    if not verify_password(password_data.old_password, user["password"]):
        raise HTTPException(status_code=400, detail="Incorrect old password")
    
    new_hashed_password = get_password_hash(password_data.new_password)
    
    await db.users.update_one(
        {"_id": ObjectId(current_user["user_id"])},
        {"$set": {"password": new_hashed_password, "updated_at": datetime.utcnow()}}
    )
    
    return {"message": "Password changed successfully"}


# ==================== CYLINDER PRICE ROUTES ====================

@api_router.get("/prices", response_model=List[CylinderPrice])
async def get_prices():
    """Get all cylinder prices"""
    prices = await db.cylinder_prices.find().to_list(100)
    return [
        CylinderPrice(
            id=str(p["_id"]),
            cylinder_type=p["cylinder_type"],
            price=p["price"],
            updated_at=p["updated_at"],
            updated_by=str(p.get("updated_by")) if p.get("updated_by") else None
        )
        for p in prices
    ]


@api_router.put("/prices/{cylinder_type}", response_model=CylinderPrice)
async def update_price(
    cylinder_type: CylinderType,
    price_update: CylinderPriceUpdate,
    current_user: dict = Depends(get_current_admin)
):
    """Update cylinder price (Admin only)"""
    updated_data = {
        "price": price_update.price,
        "updated_at": datetime.utcnow(),
        "updated_by": ObjectId(current_user["user_id"])
    }
    
    result = await db.cylinder_prices.update_one(
        {"cylinder_type": cylinder_type},
        {"$set": updated_data}
    )
    
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Cylinder type not found")
    
    price_doc = await db.cylinder_prices.find_one({"cylinder_type": cylinder_type})
    
    return CylinderPrice(
        id=str(price_doc["_id"]),
        cylinder_type=price_doc["cylinder_type"],
        price=price_doc["price"],
        updated_at=price_doc["updated_at"],
        updated_by=str(price_doc.get("updated_by")) if price_doc.get("updated_by") else None
    )


# ==================== ORDER ROUTES ====================

@api_router.post("/orders", response_model=OrderResponse)
async def create_order(
    order_data: OrderCreate,
    current_user: dict = Depends(get_current_customer)
):
    """Create a new order (Customer only)"""
    # Get cylinder price
    price_doc = await db.cylinder_prices.find_one({"cylinder_type": order_data.cylinder_type})
    if not price_doc:
        raise HTTPException(status_code=404, detail="Cylinder type not found")
    
    price_per_unit = price_doc["price"]
    subtotal = price_per_unit * order_data.quantity
    discount = 0.0
    
    # Apply coupon if provided
    if order_data.coupon_code:
        coupon = await db.coupons.find_one({
            "code": order_data.coupon_code,
            "is_active": True
        })
        
        if coupon:
            # Check expiry
            if coupon["expiry_date"] < datetime.utcnow():
                raise HTTPException(status_code=400, detail="Coupon has expired")
            
            # Check usage limit
            if coupon["used_count"] >= coupon["usage_limit"]:
                raise HTTPException(status_code=400, detail="Coupon usage limit reached")
            
            # Check customer specific
            if coupon.get("customer_specific") and str(coupon.get("customer_id")) != current_user["user_id"]:
                raise HTTPException(status_code=400, detail="This coupon is not valid for your account")
            
            # Calculate discount
            if coupon["discount_type"] == "fixed":
                discount = coupon["discount_amount"]
            else:  # percentage
                discount = (subtotal * coupon["discount_amount"]) / 100
            
            # Update coupon usage
            await db.coupons.update_one(
                {"_id": coupon["_id"]},
                {"$inc": {"used_count": 1}}
            )
    
    total_amount = subtotal - discount
    
    # Create order document
    order_doc = {
        "user_id": ObjectId(current_user["user_id"]),
        "customer_name": order_data.customer_name,
        "contact_number": order_data.contact_number,
        "delivery_address": order_data.delivery_address,
        "cylinder_type": order_data.cylinder_type,
        "quantity": order_data.quantity,
        "price_per_unit": price_per_unit,
        "discount": discount,
        "total_amount": total_amount,
        "payment_method": None,
        "payment_status": PaymentStatus.PENDING,
        "order_status": OrderStatus.RECEIVED,
        "coupon_code": order_data.coupon_code,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }
    
    result = await db.orders.insert_one(order_doc)
    order_doc["_id"] = result.inserted_id
    
    return OrderResponse(
        id=str(order_doc["_id"]),
        user_id=str(order_doc["user_id"]),
        customer_name=order_doc["customer_name"],
        contact_number=order_doc["contact_number"],
        delivery_address=order_doc["delivery_address"],
        cylinder_type=order_doc["cylinder_type"],
        quantity=order_doc["quantity"],
        price_per_unit=order_doc["price_per_unit"],
        discount=order_doc["discount"],
        total_amount=order_doc["total_amount"],
        payment_method=order_doc["payment_method"],
        payment_status=order_doc["payment_status"],
        order_status=order_doc["order_status"],
        coupon_code=order_doc["coupon_code"],
        created_at=order_doc["created_at"],
        updated_at=order_doc["updated_at"]
    )


@api_router.post("/orders/{order_id}/payment")
async def complete_payment(
    order_id: str,
    payment_data: PaymentComplete,
    current_user: dict = Depends(get_current_customer)
):
    """Complete payment for an order"""
    order = await db.orders.find_one({
        "_id": ObjectId(order_id),
        "user_id": ObjectId(current_user["user_id"])
    })
    
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    # Update order with payment info
    await db.orders.update_one(
        {"_id": ObjectId(order_id)},
        {"$set": {
            "payment_method": payment_data.payment_method,
            "payment_status": PaymentStatus.COMPLETED,
            "updated_at": datetime.utcnow()
        }}
    )
    
    # Create payment record
    payment_doc = {
        "order_id": ObjectId(order_id),
        "user_id": ObjectId(current_user["user_id"]),
        "amount": order["total_amount"],
        "payment_method": payment_data.payment_method,
        "payment_status": PaymentStatus.COMPLETED,
        "transaction_id": payment_data.transaction_id,
        "created_at": datetime.utcnow()
    }
    await db.payments.insert_one(payment_doc)
    
    return {"message": "Payment completed successfully", "order_id": order_id}


@api_router.get("/orders/my-orders", response_model=List[OrderResponse])
async def get_my_orders(current_user: dict = Depends(get_current_customer)):
    """Get current user's orders"""
    orders = await db.orders.find(
        {"user_id": ObjectId(current_user["user_id"])}
    ).sort("created_at", -1).to_list(1000)
    
    return [
        OrderResponse(
            id=str(o["_id"]),
            user_id=str(o["user_id"]),
            customer_name=o["customer_name"],
            contact_number=o["contact_number"],
            delivery_address=o["delivery_address"],
            cylinder_type=o["cylinder_type"],
            quantity=o["quantity"],
            price_per_unit=o["price_per_unit"],
            discount=o["discount"],
            total_amount=o["total_amount"],
            payment_method=o.get("payment_method"),
            payment_status=o["payment_status"],
            order_status=o["order_status"],
            coupon_code=o.get("coupon_code"),
            created_at=o["created_at"],
            updated_at=o["updated_at"]
        )
        for o in orders
    ]


@api_router.get("/orders/{order_id}", response_model=OrderResponse)
async def get_order(
    order_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Get order by ID"""
    query = {"_id": ObjectId(order_id)}
    
    # If customer, only show their own orders
    if current_user["role"] == UserRole.CUSTOMER:
        query["user_id"] = ObjectId(current_user["user_id"])
    
    order = await db.orders.find_one(query)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    return OrderResponse(
        id=str(order["_id"]),
        user_id=str(order["user_id"]),
        customer_name=order["customer_name"],
        contact_number=order["contact_number"],
        delivery_address=order["delivery_address"],
        cylinder_type=order["cylinder_type"],
        quantity=order["quantity"],
        price_per_unit=order["price_per_unit"],
        discount=order["discount"],
        total_amount=order["total_amount"],
        payment_method=order.get("payment_method"),
        payment_status=order["payment_status"],
        order_status=order["order_status"],
        coupon_code=order.get("coupon_code"),
        created_at=order["created_at"],
        updated_at=order["updated_at"]
    )


@api_router.get("/admin/orders", response_model=List[OrderResponse])
async def get_all_orders(current_user: dict = Depends(get_current_admin)):
    """Get all orders (Admin only)"""
    orders = await db.orders.find().sort("created_at", -1).to_list(10000)
    
    return [
        OrderResponse(
            id=str(o["_id"]),
            user_id=str(o["user_id"]),
            customer_name=o["customer_name"],
            contact_number=o["contact_number"],
            delivery_address=o["delivery_address"],
            cylinder_type=o["cylinder_type"],
            quantity=o["quantity"],
            price_per_unit=o["price_per_unit"],
            discount=o["discount"],
            total_amount=o["total_amount"],
            payment_method=o.get("payment_method"),
            payment_status=o["payment_status"],
            order_status=o["order_status"],
            coupon_code=o.get("coupon_code"),
            created_at=o["created_at"],
            updated_at=o["updated_at"]
        )
        for o in orders
    ]


@api_router.put("/admin/orders/{order_id}/status")
async def update_order_status(
    order_id: str,
    status_update: OrderStatusUpdate,
    current_user: dict = Depends(get_current_admin)
):
    """Update order status (Admin only)"""
    result = await db.orders.update_one(
        {"_id": ObjectId(order_id)},
        {"$set": {
            "order_status": status_update.order_status,
            "updated_at": datetime.utcnow()
        }}
    )
    
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Order not found")
    
    return {"message": "Order status updated successfully"}


# ==================== COUPON ROUTES ====================

@api_router.post("/admin/coupons", response_model=CouponResponse)
async def create_coupon(
    coupon_data: CouponCreate,
    current_user: dict = Depends(get_current_admin)
):
    """Create a new coupon (Admin only)"""
    # Check if coupon code already exists
    existing = await db.coupons.find_one({"code": coupon_data.code})
    if existing:
        raise HTTPException(status_code=400, detail="Coupon code already exists")
    
    coupon_doc = {
        **coupon_data.dict(),
        "used_count": 0,
        "created_by": ObjectId(current_user["user_id"]),
        "created_at": datetime.utcnow()
    }
    
    if coupon_doc.get("customer_id"):
        coupon_doc["customer_id"] = ObjectId(coupon_doc["customer_id"])
    
    result = await db.coupons.insert_one(coupon_doc)
    coupon_doc["_id"] = result.inserted_id
    
    return CouponResponse(
        id=str(coupon_doc["_id"]),
        code=coupon_doc["code"],
        discount_amount=coupon_doc["discount_amount"],
        discount_type=coupon_doc["discount_type"],
        expiry_date=coupon_doc["expiry_date"],
        usage_limit=coupon_doc["usage_limit"],
        used_count=coupon_doc["used_count"],
        is_active=coupon_doc["is_active"],
        customer_specific=coupon_doc["customer_specific"],
        customer_id=str(coupon_doc["customer_id"]) if coupon_doc.get("customer_id") else None,
        created_by=str(coupon_doc["created_by"]),
        created_at=coupon_doc["created_at"]
    )


@api_router.get("/admin/coupons", response_model=List[CouponResponse])
async def get_all_coupons(current_user: dict = Depends(get_current_admin)):
    """Get all coupons (Admin only)"""
    coupons = await db.coupons.find().to_list(1000)
    
    return [
        CouponResponse(
            id=str(c["_id"]),
            code=c["code"],
            discount_amount=c["discount_amount"],
            discount_type=c["discount_type"],
            expiry_date=c["expiry_date"],
            usage_limit=c["usage_limit"],
            used_count=c["used_count"],
            is_active=c["is_active"],
            customer_specific=c["customer_specific"],
            customer_id=str(c["customer_id"]) if c.get("customer_id") else None,
            created_by=str(c["created_by"]),
            created_at=c["created_at"]
        )
        for c in coupons
    ]


@api_router.post("/coupons/validate")
async def validate_coupon(
    coupon_data: CouponValidate,
    current_user: dict = Depends(get_current_customer)
):
    """Validate a coupon code"""
    coupon = await db.coupons.find_one({
        "code": coupon_data.code,
        "is_active": True
    })
    
    if not coupon:
        raise HTTPException(status_code=404, detail="Invalid coupon code")
    
    # Check expiry
    if coupon["expiry_date"] < datetime.utcnow():
        raise HTTPException(status_code=400, detail="Coupon has expired")
    
    # Check usage limit
    if coupon["used_count"] >= coupon["usage_limit"]:
        raise HTTPException(status_code=400, detail="Coupon usage limit reached")
    
    # Check customer specific
    if coupon.get("customer_specific") and str(coupon.get("customer_id")) != current_user["user_id"]:
        raise HTTPException(status_code=400, detail="This coupon is not valid for your account")
    
    # Calculate discount
    if coupon["discount_type"] == "fixed":
        discount = coupon["discount_amount"]
    else:  # percentage
        discount = (coupon_data.order_amount * coupon["discount_amount"]) / 100
    
    return {
        "valid": True,
        "discount": discount,
        "discount_type": coupon["discount_type"],
        "message": f"Coupon applied! You save ₹{discount:.2f}"
    }


@api_router.delete("/admin/coupons/{coupon_id}")
async def delete_coupon(
    coupon_id: str,
    current_user: dict = Depends(get_current_admin)
):
    """Delete a coupon (Admin only)"""
    result = await db.coupons.delete_one({"_id": ObjectId(coupon_id)})
    
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Coupon not found")
    
    return {"message": "Coupon deleted successfully"}


# ==================== OFFER ROUTES ====================

@api_router.post("/admin/offers", response_model=OfferResponse)
async def create_offer(
    offer_data: OfferCreate,
    current_user: dict = Depends(get_current_admin)
):
    """Create a new offer (Admin only)"""
    offer_doc = {
        **offer_data.dict(),
        "created_by": ObjectId(current_user["user_id"]),
        "created_at": datetime.utcnow()
    }
    
    result = await db.offers.insert_one(offer_doc)
    offer_doc["_id"] = result.inserted_id
    
    return OfferResponse(
        id=str(offer_doc["_id"]),
        title=offer_doc["title"],
        description=offer_doc["description"],
        discount_percentage=offer_doc["discount_percentage"],
        banner_image=offer_doc["banner_image"],
        is_active=offer_doc["is_active"],
        valid_from=offer_doc["valid_from"],
        valid_to=offer_doc["valid_to"],
        created_by=str(offer_doc["created_by"]),
        created_at=offer_doc["created_at"]
    )


@api_router.get("/offers", response_model=List[OfferResponse])
async def get_active_offers():
    """Get all active offers"""
    now = datetime.utcnow()
    offers = await db.offers.find({
        "is_active": True,
        "valid_from": {"$lte": now},
        "valid_to": {"$gte": now}
    }).to_list(100)
    
    return [
        OfferResponse(
            id=str(o["_id"]),
            title=o["title"],
            description=o["description"],
            discount_percentage=o["discount_percentage"],
            banner_image=o["banner_image"],
            is_active=o["is_active"],
            valid_from=o["valid_from"],
            valid_to=o["valid_to"],
            created_by=str(o["created_by"]),
            created_at=o["created_at"]
        )
        for o in offers
    ]


@api_router.get("/admin/offers", response_model=List[OfferResponse])
async def get_all_offers(current_user: dict = Depends(get_current_admin)):
    """Get all offers (Admin only)"""
    offers = await db.offers.find().to_list(1000)
    
    return [
        OfferResponse(
            id=str(o["_id"]),
            title=o["title"],
            description=o["description"],
            discount_percentage=o["discount_percentage"],
            banner_image=o["banner_image"],
            is_active=o["is_active"],
            valid_from=o["valid_from"],
            valid_to=o["valid_to"],
            created_by=str(o["created_by"]),
            created_at=o["created_at"]
        )
        for o in offers
    ]


@api_router.put("/admin/offers/{offer_id}", response_model=OfferResponse)
async def update_offer(
    offer_id: str,
    offer_update: OfferUpdate,
    current_user: dict = Depends(get_current_admin)
):
    """Update an offer (Admin only)"""
    update_data = {k: v for k, v in offer_update.dict(exclude_unset=True).items() if v is not None}
    
    if not update_data:
        raise HTTPException(status_code=400, detail="No data to update")
    
    result = await db.offers.update_one(
        {"_id": ObjectId(offer_id)},
        {"$set": update_data}
    )
    
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Offer not found")
    
    offer = await db.offers.find_one({"_id": ObjectId(offer_id)})
    
    return OfferResponse(
        id=str(offer["_id"]),
        title=offer["title"],
        description=offer["description"],
        discount_percentage=offer["discount_percentage"],
        banner_image=offer["banner_image"],
        is_active=offer["is_active"],
        valid_from=offer["valid_from"],
        valid_to=offer["valid_to"],
        created_by=str(offer["created_by"]),
        created_at=offer["created_at"]
    )


@api_router.delete("/admin/offers/{offer_id}")
async def delete_offer(
    offer_id: str,
    current_user: dict = Depends(get_current_admin)
):
    """Delete an offer (Admin only)"""
    result = await db.offers.delete_one({"_id": ObjectId(offer_id)})
    
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Offer not found")
    
    return {"message": "Offer deleted successfully"}


# ==================== ADMIN ROUTES ====================

@api_router.get("/admin/customers", response_model=List[UserResponse])
async def get_all_customers(current_user: dict = Depends(get_current_admin)):
    """Get all customers (Admin only)"""
    customers = await db.users.find({"role": UserRole.CUSTOMER}).to_list(10000)
    
    return [
        UserResponse(
            id=str(c["_id"]),
            full_name=c["full_name"],
            email=c["email"],
            phone=c["phone"],
            address=c["address"],
            role=c["role"],
            created_at=c["created_at"]
        )
        for c in customers
    ]


# ==================== INITIALIZATION ====================

@api_router.get("/")
async def root():
    return {
        "message": "Gas Cylinder Booking API",
        "version": "1.0.0",
        "status": "running"
    }


@app.on_event("startup")
async def startup_event():
    """Initialize database with default data"""
    # Create default cylinder prices if they don't exist
    default_prices = [
        {"cylinder_type": CylinderType.KG_5, "price": 515.0},
        {"cylinder_type": CylinderType.KG_14, "price": 859.0},
        {"cylinder_type": CylinderType.KG_19, "price": 1650.0}
    ]
    
    for price_data in default_prices:
        existing = await db.cylinder_prices.find_one({"cylinder_type": price_data["cylinder_type"]})
        if not existing:
            await db.cylinder_prices.insert_one({
                **price_data,
                "updated_at": datetime.utcnow(),
                "updated_by": None
            })
            logger.info(f"Created default price for {price_data['cylinder_type']}")
    
    # Create default admin user if none exists
    admin_exists = await db.users.find_one({"role": UserRole.ADMIN})
    if not admin_exists:
        admin_doc = {
            "full_name": "Admin User",
            "email": "admin@gascylinder.com",
            "phone": "9999999999",
            "password": get_password_hash("admin123"),
            "address": "Admin Office",
            "role": UserRole.ADMIN,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        await db.users.insert_one(admin_doc)
        logger.info("Created default admin user - Email: admin@gascylinder.com, Password: admin123")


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
