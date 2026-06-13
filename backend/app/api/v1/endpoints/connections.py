"""
Connection management endpoints.
"""
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.user import User
from app.models.connection import Connection
from app.schemas.connection import ConnectionResponse, ConnectionCreate
from app.core.neo4j_client import neo4j_client
from typing import List
import csv
import io

router = APIRouter()


def get_current_user(db: Session = Depends(get_db)) -> User:
    """Get current user."""
    user = db.query(User).first()
    if not user:
        raise HTTPException(status_code=401, detail="Authentication required")
    return user


@router.get("/", response_model=List[ConnectionResponse])
async def get_connections(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    """Get user's connections."""
    
    connections = db.query(Connection).filter(
        Connection.user_id == user.id
    ).all()
    
    return connections


@router.post("/", response_model=ConnectionResponse)
async def create_connection(
    connection_data: ConnectionCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    """Add a new connection."""
    
    connection = Connection(
        user_id=user.id,
        name=connection_data.name,
        email=connection_data.email,
        title=connection_data.title,
        company=connection_data.company,
        relationship_type=connection_data.relationship_type,
        relationship_strength=connection_data.relationship_strength,
        notes=connection_data.notes
    )
    
    db.add(connection)
    db.commit()
    db.refresh(connection)
    
    # Add to Neo4j graph
    neo4j_client.create_connection(
        user_id=user.id,
        contact_id=connection.id,
        relationship_type=connection.relationship_type,
        strength=connection.relationship_strength
    )
    
    return connection


@router.post("/upload-csv")
async def upload_connections_csv(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    """Upload connections from CSV file."""
    
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="File must be CSV")
    
    contents = await file.read()
    csv_data = io.StringIO(contents.decode('utf-8'))
    reader = csv.DictReader(csv_data)
    
    created = 0
    errors = []
    
    for row in reader:
        try:
            connection = Connection(
                user_id=user.id,
                name=row.get('name', ''),
                email=row.get('email'),
                title=row.get('title'),
                company=row.get('company'),
                relationship_type=row.get('relationship_type', 'KNOWS'),
                relationship_strength=float(row.get('relationship_strength', 1.0)),
                notes=row.get('notes'),
                source='csv_import'
            )
            db.add(connection)
            created += 1
        except Exception as e:
            errors.append(f"Row {reader.line_num}: {str(e)}")
    
    db.commit()
    
    # Add to Neo4j
    connections = db.query(Connection).filter(
        Connection.user_id == user.id,
        Connection.source == 'csv_import'
    ).all()
    
    for conn in connections:
        neo4j_client.create_connection(
            user_id=user.id,
            contact_id=conn.id,
            relationship_type=conn.relationship_type,
            strength=conn.relationship_strength
        )
    
    return {
        "created": created,
        "errors": errors
    }

