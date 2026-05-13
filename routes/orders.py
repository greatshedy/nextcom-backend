from fastapi import APIRouter, HTTPException, status, Depends
from model import Order, OrderUpdate
from database import orders
from utills import get_current_user, get_admin_user
from datetime import datetime, timedelta, timezone
import uuid
import os


router = APIRouter(prefix="/orders", tags=["orders"])


def generate_order_number():
    """Generate a unique order number"""
    return f"ORD-{uuid.uuid4().hex[:8].upper()}"


@router.post("/create", response_model=dict)
async def create_order(order: Order, current_user: dict = Depends(get_current_user)):
    """Create a new order"""
    try:
        # Override user details with authenticated user info for security
        order.user_id = str(current_user.get("_id"))
        order.user_email = current_user.get("email")
        
        # Generate order number if not provided
        if not order.order_number:
            order.order_number = generate_order_number()
        
        # Set timestamps
        order.created_at = datetime.now(timezone.utc)
        order.updated_at = datetime.now(timezone.utc)
        
        # Set estimated delivery (7 days from now)
        if not order.estimated_delivery:
            estimated_date = datetime.now(timezone.utc) + timedelta(days=7)
            order.estimated_delivery = estimated_date.strftime("%B %d, %Y")
        
        # Insert into database
        result = orders.insert_one(order.dict())
        
        return {
            "success": True,
            "message": "Order created successfully",
            "order_number": order.order_number,
            "order_id": str(result.inserted_id),
            "total": order.total
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Error creating order. Please try again later."

        )


@router.get("/{order_number}")
async def get_order(order_number: str):
    """Get order by order number"""
    try:
        order = orders.find_one({"order_number": order_number})
        
        if not order:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Order {order_number} not found"
            )
        
        return {
            "success": True,
            "data": order
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error retrieving order."

        )


@router.get("/user/{user_email}")
async def get_user_orders(user_email: str):
    """Get all orders for a specific user"""
    try:
        user_orders = list(orders.find({"user_email": user_email}))
        
        if not user_orders:
            return {
                "success": True,
                "message": "No orders found for this user",
                "data": []
            }
        
        return {
            "success": True,
            "count": len(user_orders),
            "data": user_orders
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving orders: {str(e)}"
        )


@router.get("/user/id/{user_id}")
async def get_orders_by_user_id(user_id: str):
    """Get all orders for a specific user ID"""
    try:
        # Fetch orders matching this user_id
        user_orders = list(orders.find({"user_id": user_id}))
        
        # If no orders found by user_id, check if we can find them by email as a fallback
        # This helps with legacy orders created before user_id was implemented
        if not user_orders:
            from database import user as user_collection
            user_record = user_collection.find_one({"_id": user_id})
            if user_record and "email" in user_record:
                email_orders = list(orders.find({"user_email": user_record["email"]}))
                if email_orders:
                    # Update these legacy orders with the user_id for future faster lookups
                    orders.update_many(
                        {"user_email": user_record["email"], "user_id": None},
                        {"$set": {"user_id": user_id}}
                    )
                    user_orders = email_orders

        if not user_orders:
            return {
                "success": True,
                "message": "No orders found for this user",
                "data": []
            }
        
        return {
            "success": True,
            "count": len(user_orders),
            "data": user_orders
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error retrieving orders."
        )


@router.get("/admin/all-orders")
async def get_all_orders(skip: int = 0, limit: int = 50, admin: dict = Depends(get_admin_user)):
    """Get all orders (admin only)"""
    try:
        all_orders = list(orders.find({}, sort={"created_at": -1}).skip(skip).limit(limit))
        total_count = orders.count_documents({}, upper_bound=10000)
        
        return {
            "success": True,
            "total": total_count,
            "count": len(all_orders),
            "data": all_orders
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error retrieving orders."
        )


@router.patch("/{order_number}/update-status")
async def update_order_status(order_number: str, update: OrderUpdate, admin: dict = Depends(get_admin_user)):
    """Update order status (admin only)"""
    try:
        update_data = {}
        if update.status:
            update_data["status"] = update.status
        if update.tracking_number:
            update_data["tracking_number"] = update.tracking_number
        if update.payment_status:
            update_data["payment_status"] = update.payment_status
        if update.notes:
            update_data["notes"] = update.notes
        
        update_data["updated_at"] = datetime.now(timezone.utc)
        
        result = orders.update_one(
            {"order_number": order_number},
            {"$set": update_data}
        )
        
        # In astrapy 2.0, use update_info.get("n") to check matched documents
        if result.update_info.get("n", 0) == 0:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Order {order_number} not found"
            )
        
        return {
            "success": True,
            "message": "Order updated successfully",
            "order_number": order_number
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error updating order."

        )


@router.delete("/{order_number}/cancel")
async def cancel_order(order_number: str, current_user: dict = Depends(get_current_user)):
    """Cancel an order"""
    try:
        order = orders.find_one({"order_number": order_number})
        
        if not order:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Order {order_number} not found"
            )
        
        # Security: Only owner or admin can cancel
        is_admin = current_user.get("email") == os.getenv("ADMIN_EMAIL")
        is_owner = order.get("user_email") == current_user.get("email")
        
        if not (is_owner or is_admin):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to cancel this order"
            )
        
        if order.get("status") == "shipped" or order.get("status") == "delivered":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot cancel orders that have been shipped or delivered"
            )
        
        result = orders.update_one(
            {"order_number": order_number},
            {"$set": {
                "status": "cancelled",
                "updated_at": datetime.now(timezone.utc)
            }}
        )
        
        return {
            "success": True,
            "message": "Order cancelled successfully",
            "order_number": order_number
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error cancelling order."

        )


@router.get("/stats/order-summary")
async def get_order_summary(admin: dict = Depends(get_admin_user)):
    """Get order statistics (admin only)"""
    try:
        total_orders = orders.count_documents({})
        pending_orders = orders.count_documents({"status": "pending"})
        processing_orders = orders.count_documents({"status": "processing"})
        shipped_orders = orders.count_documents({"status": "shipped"})
        delivered_orders = orders.count_documents({"status": "delivered"})
        cancelled_orders = orders.count_documents({"status": "cancelled"})
        
        return {
            "success": True,
            "stats": {
                "total_orders": total_orders,
                "pending": pending_orders,
                "processing": processing_orders,
                "shipped": shipped_orders,
                "delivered": delivered_orders,
                "cancelled": cancelled_orders
            }
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error retrieving statistics."

        )
