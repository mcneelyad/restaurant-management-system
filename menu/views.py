from django.forms import model_to_dict
from django.http import JsonResponse, QueryDict
from django.views.decorators.csrf import csrf_exempt
from django.shortcuts import render

from http import HTTPStatus
import json

from menu.models import MenuItem, MenuCategory, Special, DailySpecial


def get_menu(request):
    match request.method:
        case "GET":
            menu_items = MenuItem.objects.all()
            menu_dict = {}

            # Group menu items by category
            for item in menu_items:
                category_name = item.category.name
                category_id = item.category.id
                category_subtitle = (
                    item.category.subtitle if item.category.subtitle else ""
                )
                if category_name not in menu_dict:
                    menu_dict[category_name] = {
                        "id": category_id,
                        "name": category_name,
                        "subtitle": category_subtitle,
                        "items": [],
                    }
                menu_dict[category_name]["items"].append(model_to_dict(item))

            # Convert menu_dict to an array of categories
            menu_array = list(menu_dict.values())

            # Fetch all categories for the dropdown or other purposes
            category_dict = [
                {"id": category.id, "name": category.name}
                for category in MenuCategory.objects.all()
            ]

            return render(
                request,
                "menu/menu_items.html",
                {"menu_dict": menu_array, "categories": category_dict},
            )
        case "POST":
            print(f"Request body: {request.POST}")
            required_fields = ["name", "price", "category"]
            if not all(field in request.POST for field in required_fields):
                return JsonResponse(
                    {"error": "Invalid request body"}, status=HTTPStatus.BAD_REQUEST
                )

            # if item already exists
            if MenuItem.objects.filter(
                name=request.POST["name"], category=request.POST["category"]
            ).exists():
                return JsonResponse(
                    {"error": "Item already exists"}, status=HTTPStatus.CONFLICT
                )
            try:
                category = MenuCategory.objects.get(pk=request.POST["category"])
                if not category:
                    return JsonResponse(
                        {"error": "Category not found"}, status=HTTPStatus.NOT_FOUND
                    )

                new_item = MenuItem(
                    name=request.POST["name"],
                    description=(
                        request.POST["description"]
                        if request.POST["description"]
                        else ""
                    ),
                    price=request.POST["price"],
                    category=category,
                    is_available=True,
                )
                new_item.save()
                return JsonResponse(
                    {
                        "message": "success",
                        "item": {
                            "id": new_item.id,
                            "name": new_item.name,
                            "description": new_item.description,
                            "price": new_item.price,
                            "is_available": new_item.is_available,
                            "category": {
                                "id": new_item.category.id,
                                "name": new_item.category.name,
                            },
                        },
                    }
                )
            except Exception as e:
                return JsonResponse(
                    {"error": str(e)}, status=HTTPStatus.INTERNAL_SERVER_ERROR
                )
        case _:
            return JsonResponse(
                {"error": "Invalid request method"},
                status=HTTPStatus.METHOD_NOT_ALLOWED,
            )


def get_menu_item(request, id):
    match request.method:
        case "GET":
            try:
                item = MenuItem.objects.get(pk=id)
                return JsonResponse(
                    {
                        "message": "success",
                        "item": {
                            "name": item.name,
                            "description": item.description,
                            "price": item.price,
                            "is_available": item.is_available,
                            "category": {
                                "id": item.category.id,
                                "name": item.category.name,
                            },
                        },
                    }
                )
            except MenuItem.DoesNotExist:
                return JsonResponse(
                    {"error": "Item not found"}, status=HTTPStatus.NOT_FOUND
                )
        case "PUT":
            try:
                reqData = json.loads(request.body.decode("utf-8"))
                print(reqData)

                item = MenuItem.objects.get(pk=id)

                if "name" in reqData:
                    item.name = reqData["name"]
                if "description" in reqData:
                    item.description = reqData["description"]
                if "price" in reqData:
                    item.price = reqData["price"]
                if "category" in reqData:
                    category = MenuCategory.objects.get(id=reqData["category"])
                    if not category:
                        return JsonResponse(
                            {"error": "Category not found"}, status=HTTPStatus.NOT_FOUND
                        )
                    item.category = category

                if "is_available" in reqData:
                    item.is_available = reqData["is_available"]
                item.save()

                return JsonResponse(
                    {
                        "message": "success",
                        "item": {
                            "name": item.name,
                            "description": item.description,
                            "price": item.price,
                            "is_available": item.is_available,
                            "category": {
                                "id": item.category.id,
                                "name": item.category.name,
                            },
                        },
                    }
                )
            except MenuItem.DoesNotExist:
                return JsonResponse(
                    {"error": "Item not found"}, status=HTTPStatus.NOT_FOUND
                )
            except Exception as e:
                print(f"Error: {e}")
                return JsonResponse(
                    {"error": str(e)}, status=HTTPStatus.INTERNAL_SERVER_ERROR
                )
        case "DELETE":
            try:
                item = MenuItem.objects.get(pk=id)
                item.delete()
                return JsonResponse({"message": "success"})
            except MenuItem.DoesNotExist:
                return JsonResponse(
                    {"error": "Item not found"}, status=HTTPStatus.NOT_FOUND
                )
            except Exception as e:
                return JsonResponse(
                    {"error": str(e)}, status=HTTPStatus.INTERNAL_SERVER_ERROR
                )
        case _:
            return JsonResponse(
                {"error": "Invalid request method"},
                status=HTTPStatus.METHOD_NOT_ALLOWED,
            )


def get_categories(request):
    match request.method:
        case "GET":
            categories = MenuCategory.objects.all()
            return JsonResponse(
                {
                    "message": "success",
                    "categories": [model_to_dict(category) for category in categories],
                }
            )
        case "POST":
            required_fields = ["name"]
            if not all(field in request.POST for field in required_fields):
                return JsonResponse(
                    {"error": "Invalid request body"}, status=HTTPStatus.BAD_REQUEST
                )

            # if category already exists
            if MenuCategory.objects.filter(name=request.POST["name"]).exists():
                return JsonResponse(
                    {"error": "Category already exists"}, status=HTTPStatus.CONFLICT
                )
            try:
                new_category = MenuCategory(name=request.POST["name"])
                if request.POST.get("subtitle") != "":
                    print(f"Subtitle: {request.POST['subtitle']}")
                    new_category.subtitle = request.POST["subtitle"]
                new_category.save()
                return JsonResponse(
                    {"message": "success", "category": model_to_dict(new_category)}
                )
            except Exception as e:
                return JsonResponse(
                    {"error": str(e)}, status=HTTPStatus.INTERNAL_SERVER_ERROR
                )
        case _:
            return JsonResponse(
                {"error": "Invalid request method"},
                status=HTTPStatus.METHOD_NOT_ALLOWED,
            )


def get_category(request, id):
    try:
        category = MenuCategory.objects.get(pk=id)
    except MenuCategory.DoesNotExist:
        return JsonResponse(
            {"error": "Category not found"}, status=HTTPStatus.NOT_FOUND
        )

    match request.method:
        case "GET":
            try:
                return JsonResponse(
                    {"message": "success", "category": model_to_dict(category)}
                )
            except MenuCategory.DoesNotExist:
                return JsonResponse(
                    {"error": "Category not found"}, status=HTTPStatus.NOT_FOUND
                )
        case "PUT":
            try:
                reqData = json.loads(request.body.decode("utf-8"))
                print(reqData)

                if "name" in reqData:
                    category.name = reqData["name"]
                if "subtitle" in reqData:
                    category.subtitle = reqData["subtitle"]

                category.save()

                return JsonResponse(
                    {"message": "success", "category": model_to_dict(category)}
                )
            except Exception as e:
                return JsonResponse(
                    {"error": str(e)}, status=HTTPStatus.INTERNAL_SERVER_ERROR
                )
        case "DELETE":
            try:
                category.delete()
                return JsonResponse({"message": "success"})
            except Exception as e:
                return JsonResponse(
                    {"error": str(e)}, status=HTTPStatus.INTERNAL_SERVER_ERROR
                )
        case _:
            return JsonResponse(
                {"error": "Invalid request method"},
                status=HTTPStatus.METHOD_NOT_ALLOWED,
            )


def get_category_items(request, id):
    try:
        category = MenuCategory.objects.get(pk=id)
    except MenuCategory.DoesNotExist:
        return JsonResponse(
            {"error": "Category not found"}, status=HTTPStatus.NOT_FOUND
        )

    match request.method:
        case "GET":
            items = MenuItem.objects.filter(category=category.id)
            return JsonResponse(
                {"message": "success", "items": [model_to_dict(item) for item in items]}
            )
        case _:
            return JsonResponse(
                {"error": "Invalid request method"},
                status=HTTPStatus.METHOD_NOT_ALLOWED,
            )


def get_specials(request):
    match request.method:
        case "GET":
            specials = Special.objects.all()
            daily_specials = DailySpecial.objects.all()

            specials_dict = {"specials": []}

            for special in specials:
                specials_dict["specials"].append(
                    {
                        "name": special.name,
                        "description": special.description,
                        "price": special.price,
                        "is_recurring": special.is_recurring,
                    }
                )

            for daily_special in daily_specials:
                specials_dict["specials"].append(
                    {
                        "name": daily_special.special.name,
                        "description": daily_special.special.description,
                        "price": daily_special.special.price,
                        "is_recurring": daily_special.special.is_recurring,
                        "day_of_week": daily_special.day_of_week,
                        "is_unique": daily_special.is_unique,
                    }
                )

            return JsonResponse({"message": "success", "specials": specials_dict})

        case "POST":
            reqData = json.loads(request.body.decode("utf-8"))
            required_fields = ["name", "description", "price", "is_recurring"]
            if not all(field in reqData for field in required_fields):
                return JsonResponse(
                    {"error": "Invalid request body"}, status=HTTPStatus.BAD_REQUEST
                )

            # if special already exists
            if Special.objects.filter(name=reqData["name"]).exists():
                return JsonResponse(
                    {"error": "Special already exists"}, status=HTTPStatus.CONFLICT
                )
            try:
                new_special = Special(
                    name=reqData["name"],
                    description=reqData["description"],
                    price=reqData["price"],
                    is_recurring=reqData["is_recurring"],
                )
                new_special.save()
                return JsonResponse(
                    {"message": "success", "special": model_to_dict(new_special)}
                )
            except Exception as e:
                return JsonResponse(
                    {"error": str(e)}, status=HTTPStatus.INTERNAL_SERVER_ERROR
                )

        case _:
            return JsonResponse(
                {"error": "Invalid request method"},
                status=HTTPStatus.METHOD_NOT_ALLOWED,
            )


def get_menu_images(request):
    match request.method:
        case "GET":
            return JsonResponse(
                {"message": "success", "images": ["image1.jpg", "image2.jpg"]}
            )
        case _:
            return JsonResponse(
                {"error": "Invalid request method"},
                status=HTTPStatus.METHOD_NOT_ALLOWED,
            )


def upload_menu_image(request):
    match request.method:
        case "POST":
            return JsonResponse({"message": "success"})
        case _:
            return JsonResponse(
                {"error": "Invalid request method"},
                status=HTTPStatus.METHOD_NOT_ALLOWED,
            )
