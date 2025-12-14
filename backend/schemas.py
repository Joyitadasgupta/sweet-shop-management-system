from pydantic import BaseModel, EmailStr

class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str
class UserLogin(BaseModel):
    username: str
    password: str

class SweetCreate(BaseModel):
    name: str
    category: str
    price: float
    quantity: int


class SweetResponse(BaseModel):
    id: int
    name: str
    category: str
    price: int
    quantity: int

    class Config:
        orm_mode = True   