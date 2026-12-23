"""Resume record helpers."""


def create_resume_record(file_name, content=None, file_path=None):
    """Build a resume record from an upload (file or text)."""
    if not file_name:
        raise ValueError("file_name is required")
    return {
        "file_name": file_name,
        "file_path": file_path,
        "content": content,
        "is_active": False,
    }


def set_active_resume(records, resume_id):
    """Return records with only the given resume marked active."""
    return [dict(record, is_active=(record.get("id") == resume_id)) for record in records]
