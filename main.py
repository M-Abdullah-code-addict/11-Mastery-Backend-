from fastapi import FastAPI, UploadFile, File, HTTPException, Form, Depends
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import cloudinary
import os
from cloudinary import uploader
from schemas.user_schema import UserSchema, LoginSchema
from database.connection import engine, Session, get_db, Base
from crud.user_crud import create_user, get_current_user, authorize_user
from crud.pdf_crud import create_pdf_DB, get_all_pdfs
from utils.jwt import verify_token, create_access_token

# Load env
load_dotenv()

app = FastAPI(
    title="11+ Mastery API",
    version="1.0.0",
    description="Backend API for 11+ Mastery learning platform"
)

origins = [
    "https://11plusmastery.netlify.app",
]

if os.getenv("ENV") == "development":
    origins.append("http://localhost:5173")

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)


Base.metadata.create_all(bind=engine)

cloudinary.config(
    cloud_name=os.getenv("CLOUD_NAME"),
    api_key=os.getenv("API_KEY"),
    api_secret=os.getenv("API_SECRET")
)



@app.get("/")
def home():
    return {
        "message": "11+ Mastery Backend Running 🚀"
    }

@app.post("/upload_pdf")
def upload_pdf(name: str = Form(...),password:str = Form(...) , subject: str = Form(...), file: UploadFile = File(...), db: Session = Depends(get_db)):
    if (
        name != os.getenv("ADMIN_USER_NAME")
        or password != os.getenv("ADMIN_PASSWORD")
    ):
        raise HTTPException(status_code=401, detail="This functionality is only for admin")
    if file.content_type != "application/pdf":
        raise HTTPException(
            status_code=400, detail="Only PDF files are allowed"
        )
    result = uploader.upload(
        file.file,
        resource_type="raw",
        folder=f"11plus_mastery_pdfs/{subject}"
    )

    data = {
        "filename": str(file.filename),
        "secure_url": str(result["secure_url"]),
        "public_id": str(result["public_id"]),
        "subject": subject
    }

    create_pdf_DB(db, data)

    return {
        "message": "File successfully uploaded",
        "fileName": file.filename,
        "url": result["secure_url"],
        "public_id": result["public_id"]
    }


@app.delete('/delete_pdf')
def delete_pdf(public_id: str):
    if not public_id:
        raise HTTPException(
            status_code=400,
            detail="public_id is required"
        )

    result = uploader.destroy(public_id, resource_type="raw")

    if result.get("result") != "ok":
        raise HTTPException(
            status_code=404,
            detail="PDF not found"
        )

    return {
        "message": "PDF successfully deleted",
        "public_id": public_id
    }

@app.post('/register')
def register_user (user: UserSchema, db: Session = Depends(get_db)):
    user = create_user(db, user)
    return user

@app.get("/profile")
def profile(user=Depends(get_current_user)):
    return {
        "message": "You are authenticated",
        "user": user
    }

@app.post("/refresh")
def refresh_token(token: str):

    payload = verify_token(token)

    if not payload:
        raise HTTPException(status_code=401, detail="Invalid refresh token")

    new_access_token = create_access_token({
        "user_id": payload["user_id"]
    })

    return {
        "access_token": new_access_token
    }

@app.post("/login")
def login_user(credentials: LoginSchema, db: Session = Depends(get_db)):
    user = authorize_user(db, credentials)
    return user

@app.get("/premium-material")
def premium_course(
    current_user = Depends(get_current_user)
):

    if not current_user.is_premium_user:

        raise HTTPException(
            status_code=403,
            detail="Premium subscription required"
        )

    return {
        "course": "Premium Content"
    }

@app.get("/get_pdfs/{subject}")
def get_pdfs(subject: str, db:Session = Depends(get_db)):
    PDFs = get_all_pdfs(db, subject)
    return PDFs 