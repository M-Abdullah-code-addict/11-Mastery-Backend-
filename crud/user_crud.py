from models.models import UserModel
from fastapi import HTTPException, Depends
from utils.security import hash_password, verify_password
from fastapi.security import OAuth2PasswordBearer
from utils.jwt import verify_token, create_access_token, create_refresh_token


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

def create_user(db, user):
    stmt = db.query(UserModel).where(
        UserModel.email == user.email)
    result = db.execute(stmt)
    found_user = result.scalar()
    if found_user:
        raise HTTPException(status_code=401, detail="Email already exist")
    
    new_user = UserModel(
        name = user.name,
        email = user.email,
        password = hash_password(user.password),
        is_premium_user = user.is_premium_user
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user

def get_users(db):
    users = db.query(UserModel).all()
    return users

def get_user_by_id(db, user_id: int):
    user = db.query(UserModel).filter(UserModel.id == user_id).first()
    return user

def update_user(db, user_id, updated_data):
    user = db.query(UserModel).filter(UserModel.id == user_id).first()

    if not user:
        return None
    
    user.name = updated_data.name
    user.email = updated_data.email
    user.password = updated_data.password

    db.commit()
    db.refresh(user)

    return user

def delete_user(db, user_id):
    user = db.query(UserModel).filter(UserModel.id == user_id).first()
    
    if not user:
        return None
    
    db.delete(user)
    db.commit()

    return user

def authorize_user (db, credentials):
    stmt = db.query(UserModel).where(
        UserModel.email == credentials.email)

    result = db.execute(stmt)
    user = result.scalar()
    
    if not user:
        raise HTTPException(status_code=404, detail="Email not found")

    if not verify_password(credentials.password, user.password):
        raise HTTPException(status_code=401, detail="Invalid Password")

    access_token = create_access_token({
        "user_id": user.id
    })

    refresh_token = create_refresh_token({
        "user_id": user.id
    })

    return {
        "message": "Login Successful",
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
        "user": user
    }

def get_current_user(token: str = Depends(oauth2_scheme)):
    payload = verify_token(token)

    if not payload:
        raise HTTPException(status_code=401, detail="Invalid token")

    return payload

