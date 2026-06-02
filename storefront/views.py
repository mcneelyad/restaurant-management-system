import json

from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.conf import settings
from werkzeug.utils import secure_filename

from utils.constants import days_of_the_week

from .models import RestuarantProfile, RestaurantImage, BusinessHours

TESTING_ID = 1

def index(request):
    restaurant = RestuarantProfile.objects.get(id=TESTING_ID)
    if not restaurant:
        return render(request, "storefront/index.html", {"error": "Restaurant not found."})

    if request.method == "POST":
        reqData = json.loads(request.body.decode('utf-8'))   

        restaurant.name = reqData.get("restaurant_name")
        restaurant.description = reqData.get("restaurant_description")
        restaurant.address = reqData.get("restaurant_address")
        restaurant.phone = reqData.get("restaurant_phone")
        restaurant.email = reqData.get("restaurant_email")
        restaurant.save()

        business_hours = reqData.get("business_hours")

        # check the value of each day's business hour and if its different from the current value, update it
        for day in business_hours:
            try:
                business_hour = BusinessHours.objects.get(restaurant=restaurant, day=day[:3])
            except BusinessHours.DoesNotExist:
                business_hour = BusinessHours(restaurant=restaurant, day=day[:3])
            
            # if theres no times set for the day, skip it
            if not business_hours[day][f"{day}_hours_open"] or not business_hours[day][f"{day}_hours_close"]:
                if business_hour.id:
                    business_hour.opening_time = None
                    business_hour.closing_time = None
                    business_hour.save()
                continue

            if business_hour.opening_time != business_hours[day][f"{day}_hours_open"]:
                business_hour.opening_time = business_hours[day][f"{day}_hours_open"]
            if business_hour.closing_time != business_hours[day][f"{day}_hours_close"]:
                business_hour.closing_time = business_hours[day][f"{day}_hours_close"]
            business_hour.save()

    # get images from django static files
    restaurant.images = []
    for img in RestaurantImage.objects.filter(restaurant=restaurant):
        restaurant.images.append({
            "id": img.id,
            "img_path": f"{settings.MEDIA_URL}{img.image}"
        })
        
    business_hours_dict = {}
    business_hours_queryset = BusinessHours.objects.filter(restaurant=restaurant)
    for bh in business_hours_queryset:
        business_hours_dict[bh.day] = {
            "opening_time": bh.opening_time.strftime("%H:%M") if bh.opening_time else None,
            "closing_time": bh.closing_time.strftime("%H:%M") if bh.closing_time else None
        }
    
    restaurant.business_hours = business_hours_dict
    
    return render(request, "storefront/index.html", {
        "restaurant": restaurant,
        "days_of_the_week": days_of_the_week
    })

def upload_images(request, id: int):
    restaurant = get_object_or_404(RestuarantProfile, id=id)
    images_already_uploaded = [image.image.name.split("/")[-1] for image in RestaurantImage.objects.filter(restaurant=restaurant)]
    if request.method == "POST":
        file = request.FILES.get("image")
        try:
            if file.name in images_already_uploaded:
                print(f"Skipping {file} because it's already uploaded.")
                return JsonResponse({"status": "error", "message": "Image already uploaded."})
                
            file.name = secure_filename(file.name)
            restuarant_image = RestaurantImage(restaurant=restaurant, image=file)
            restuarant_image.save()
            return JsonResponse({"status": "success", "message": "Image uploaded successfully."})
        except Exception as e:
            print(f"Error: {e}")
            return JsonResponse({"status": "error", "message": f"Error uploading image: {e}"})

    else:
        return JsonResponse({"status": "error", "message": "Invalid request."})

def select_featured_images(request, id: int):
    restaurant = get_object_or_404(RestuarantProfile, id=id)
    if request.method == "POST":
        selected_images = request.POST.getlist("featured_images")
        restaurant.featured_images.set(selected_images)
        restaurant.save()
        return redirect("storefront:index")
    
    return JsonResponse({"status": "error", "message": "Invalid request."})

def delete_image(request, id: int):
    # TODO - add authentication
    if request.method != "DELETE":
        return JsonResponse({"status": "error", "message": "Invalid request."})

    reqData = json.loads(request.body.decode('utf-8')) 
    image = get_object_or_404(RestaurantImage, id=reqData.get("imageId"))

    try:
        image.delete()
        return JsonResponse({"status": "success", "message": "Image deleted successfully."})
    except Exception as e:
        return JsonResponse({"status": "error", "message": f"Error deleting image: {e}"})
    