from pydantic import Basemodel, Emailstr
class UserSignupRequest(Basemodel):
    full_name:str
    email:str
    password: str

    class UserResponse(Basemodel):
        id:int
        full_name: str
        email: str

