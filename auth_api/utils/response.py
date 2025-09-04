from typing import Any, Optional
from http import HTTPStatus
import json
from django.http import JsonResponse

class CustomResponse:
    @staticmethod
    def create(
        status_code:int,
        message:str,
        data:Optional[Any]= None,
        errors:Optional[Any]= None,
    )->JsonResponse:
        response_payload = {
            "status":status_code,
            "message" :message,
        }
        if data is not None:
            response_payload["data"] = data
        
        if errors is not None:
            response_payload["errors"] = errors

        return JsonResponse(data = response_payload, status = status_code, safe=False)
    
    @staticmethod
    def success(
        message: str = "Success",
        data:Optional[Any]= None,
        status_code:int = HTTPStatus.OK
    )-> JsonResponse:
        return CustomResponse.create(status_code,message,data)
    
    @staticmethod
    def created(
        message :str = "Created Successfully",
        data:Optional[Any]=None,
    )-> JsonResponse:
        return CustomResponse.create(HTTPStatus.CREATED,message,data)
    
    @staticmethod
    def not_found(
        message :str  ="Bad Request",
        errors:Optional[Any]=None
    )->JsonResponse:
        return CustomResponse.create(HTTPStatus.NOT_FOUND,message,None,errors)
    
    @staticmethod
    def internal_server_error(
        message:str = "Internal Server Error",
        errors:Optional[Any]=None
    )->JsonResponse:
        return CustomResponse.create(HTTPStatus.INTERNAL_SERVER_ERROR, message, None, errors)

    @staticmethod
    def logout(
        message :str = "Logged out successfully"        
    )->JsonResponse:
        return CustomResponse.create(HTTPStatus.HTTP_205_RESET_CONTENT,message)
    
customReponse = CustomResponse