from pydantic import BaseModel, ConfigDict


class ProfileCreate(BaseModel):

    user_id:int

    learning_level:str

    preferred_language:str

    learning_goal:str



class ProfileResponse(BaseModel):

    id:int

    user_id:int

    learning_level:str

    preferred_language:str

    learning_goal:str

    skill_level:str

    model_config = ConfigDict(from_attributes=True)