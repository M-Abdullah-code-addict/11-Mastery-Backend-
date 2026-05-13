from models.models import PdfModel

def create_pdf_DB(db, data: dict):
    new_pdf = PdfModel(
        filename = data["filename"],
        secure_url = data["secure_url"],
        public_id = data["public_id"],
        subject = data["subject"]
    )

    db.add(new_pdf)
    db.commit()
    db.refresh(new_pdf)

    return new_pdf

def get_all_pdfs(db, subject):

    all_pdfs = db.query(PdfModel).filter(
        PdfModel.subject == subject
    ).all()

    return all_pdfs