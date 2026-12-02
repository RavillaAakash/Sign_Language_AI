from pydantic import BaseModel, ConfigDict, EmailStr



class UserCreate(BaseModel):

    full_name:str

    email:EmailStr

    password:str

    role:str="learner"



class UserLogin(BaseModel):

    email:EmailStr

    password:str



class UserResponse(BaseModel):

    id:int

    full_name:str

    email:str

    role:str

    model_config = ConfigDict(from_attributes=True)