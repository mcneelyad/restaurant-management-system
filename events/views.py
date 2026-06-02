from datetime import datetime
from http import HTTPStatus
import json

from django.forms import model_to_dict
from django.http import JsonResponse

from .models import Event

def get_events(request):
    match request.method:
        case "GET":
            events = Event.objects.filter(date_end__lt=datetime.now())

            # check if the date for the event has passed and mark it as inactive
            for event in events:
                event.active = False
                event.save()

            return JsonResponse({"message": "Success", "events": [model_to_dict(event) for event in events]})
        
        case "POST":
            reqData = json.loads(request.body.decode('utf-8'))

            # check if the date for the event has passed
            if datetime.strptime(reqData["date_end"], "%Y-%m-%d %H:%M:%S") < datetime.now():
                return JsonResponse({"error": "Event has already passed"}, status=HTTPStatus.BAD_REQUEST)   

            # check if the event already exists
            elif Event.objects.filter(title=reqData["title"], date_start=reqData["date_start"], date_end=reqData["date_end"]).exists():
                return JsonResponse({"error": "Event already exists"}, status=HTTPStatus.BAD_REQUEST)
            
            else:
                new_event = Event(
                    title=reqData["title"],
                    description=reqData["description"],
                    # TODO - save event image file
                    date_start=reqData["date_start"],
                    date_end=reqData["date_end"]
                )
                new_event.save()

                return JsonResponse({"message": "Success", "event": model_to_dict(new_event)}, status=HTTPStatus.CREATED)
        case _:
            return JsonResponse({"error": "Method not allowed"}, status=HTTPStatus.METHOD_NOT_ALLOWED)

def get_event_item(request, id):
    try:
        event = Event.objects.get(id=id)
    except Event.DoesNotExist:
        return JsonResponse({"error": "Event not found"}, status=HTTPStatus.NOT_FOUND)

    match request.method:
        case "GET":
            return JsonResponse({"message": "Success", "event": model_to_dict(event)})

        case "POST": 
            reqData = json.loads(request.body.decode('utf-8'))

            if "title" in reqData:
                event.title = reqData["title"]
            if "description" in reqData:
                event.description = reqData["description"]
            # TODO - save event image file
            if "date_start" in reqData:
                event.date_start = reqData["date_start"]
            if "date_end" in reqData:
                event.date_end = reqData["date_end"]
            event.save()
        case _:
            return JsonResponse({"error": "Method not allowed"}, status=HTTPStatus.METHOD_NOT_ALLOWED)

def toggle_event_active(request, id):
    try:
        # check if the event exists first
        event = Event.objects.get(id=id)
    except Event.DoesNotExist:
        return JsonResponse({"error": "Event not found"}, status=HTTPStatus.NOT_FOUND)

    match request.method:
        case "POST":
            event.active = not event.active
            event.save()
            return JsonResponse({"message": "Success", "event": model_to_dict(event)})
        case _:
            return JsonResponse({"error": "Method not allowed"}, status=HTTPStatus.METHOD_NOT_ALLOWED)