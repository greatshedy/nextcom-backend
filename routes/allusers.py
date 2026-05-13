from fastapi import APIRouter,status,Depends
from database import product,user
from fastapi.responses import JSONResponse
from model import User,Login
from utills import hash_password,verify_password,create_access_token,get_current_user

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/products")
async def read_users():
    try:
        data=product.find().to_list()
        return JSONResponse({
            "message":"successfull","status":status.HTTP_200_OK,"payload":data
        })
    except Exception as e:
        print("error", e)
        return JSONResponse({"message":"error getting products", "status":status.HTTP_401_UNAUTHORIZED})
    



@router.post("/register")
async def Register(data:User):
    user_data=dict(data)
    try:
        check_user=user.find_one({"email":user_data["email"]})
        if check_user:
            return JSONResponse({"message":"user already existed with this email","status":status.HTTP_401_UNAUTHORIZED})
        
        user_data["password"]=hash_password(user_data["password"])
        user.insert_one(user_data)
        return JSONResponse({"message":"successful", "status":status.HTTP_200_OK})
    except Exception as e:
        return JSONResponse({"message":"There was an error with the program","status":status.HTTP_401_UNAUTHORIZED})
    


@router.post("/login")
async def accept_user(data:Login):
    user_data=dict(data)
    try:
        user_info=user.find_one({"email":user_data["email"]})
        if user_info:
            if verify_password(user_info["password"],user_data["password"]):
                del user_info["password"]
                token=create_access_token(user_info)
                print(token)
                return JSONResponse({"message":"successful", "status":status.HTTP_200_OK,"token":token})
            return JSONResponse({"message":"There was an error with the user password","status":status.HTTP_401_UNAUTHORIZED})
        return JSONResponse({"message":"user not found","status":status.HTTP_401_UNAUTHORIZED})
    except Exception as e:
        print("error",e)
        return JSONResponse({"message":"There was an error with the program","status":status.HTTP_401_UNAUTHORIZED})
    




@router.post("/dashboard")
async def dashboard(data:str=Depends(get_current_user)):
    if data:
        # Fetch the latest user info from DB to include addresses
        user_info = user.find_one({"email": data["email"]})
        if user_info:
            if "password" in user_info:
                del user_info["password"]
            return JSONResponse({"message":"successful", "status":status.HTTP_200_OK,"payload":user_info})
    return JSONResponse({"message":"There was an error with the user token","status":status.HTTP_401_UNAUTHORIZED})


@router.patch("/update-profile")
async def update_profile(update_data: dict, current_user: dict = Depends(get_current_user)):
    try:
        # Identify user by email from token
        email = current_user.get("email")
        
        # Prepare update
        filtered_update = {k: v for k, v in update_data.items() if k in ["username", "email"] and v is not None}
        
        if not filtered_update:
            return JSONResponse({"message": "No valid fields to update", "status": status.HTTP_400_BAD_REQUEST})
            
        # Update in database
        result = user.update_one({"email": email}, {"$set": filtered_update})
        
        if result.matched_count == 0:
            return JSONResponse({"message": "User not found", "status": status.HTTP_404_NOT_FOUND})
            
        # Fetch updated user for the response
        updated_user = user.find_one({"email": filtered_update.get("email", email)})
        if "password" in updated_user:
            del updated_user["password"]
            
        return JSONResponse({
            "message": "Profile updated successfully", 
            "status": status.HTTP_200_OK,
            "payload": updated_user
        })
    except Exception as e:
        return JSONResponse({"message": f"Error updating profile: {str(e)}", "status": status.HTTP_500_INTERNAL_SERVER_ERROR})


@router.post("/add-address")
async def add_address(address_data: dict, current_user: dict = Depends(get_current_user)):
    try:
        email = current_user.get("email")
        import uuid
        address_data["id"] = str(uuid.uuid4())
        
        # Add to addresses list in user document
        result = user.update_one(
            {"email": email},
            {"$push": {"addresses": address_data}}
        )
        
        if result.matched_count == 0:
            return JSONResponse({"message": "User not found", "status": status.HTTP_404_NOT_FOUND})
            
        # Fetch updated user
        updated_user = user.find_one({"email": email})
        if "password" in updated_user:
            del updated_user["password"]
            
        return JSONResponse({
            "message": "Address added successfully", 
            "status": status.HTTP_200_OK,
            "payload": updated_user
        })
    except Exception as e:
        return JSONResponse({"message": f"Error adding address: {str(e)}", "status": status.HTTP_500_INTERNAL_SERVER_ERROR})


@router.delete("/delete-address/{address_id}")
async def delete_address(address_id: str, current_user: dict = Depends(get_current_user)):
    try:
        email = current_user.get("email")
        
        # Remove from addresses list
        result = user.update_one(
            {"email": email},
            {"$pull": {"addresses": {"id": address_id}}}
        )
        
        if result.matched_count == 0:
            return JSONResponse({"message": "User not found", "status": status.HTTP_404_NOT_FOUND})
            
        # Fetch updated user
        updated_user = user.find_one({"email": email})
        if "password" in updated_user:
            del updated_user["password"]
            
        return JSONResponse({
            "message": "Address deleted successfully", 
            "status": status.HTTP_200_OK,
            "payload": updated_user
        })
    except Exception as e:
        return JSONResponse({"message": f"Error deleting address: {str(e)}", "status": status.HTTP_500_INTERNAL_SERVER_ERROR})

