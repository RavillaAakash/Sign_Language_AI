from pydantic import BaseModel, ConfigDict


class CourseCreate(BaseModel):

    title:str

    category:str

    description:str

    level:str



class CourseResponse(CourseCreate):

    id:int

    model_config = ConfigDict(from_attributes=True)