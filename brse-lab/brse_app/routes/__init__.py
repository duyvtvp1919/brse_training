"""Explicit endpoint dispatch; authorization and transactions remain centralized."""

from brse_app.routes import (
    activity,
    auth,
    auth_public,
    files,
    lab,
    orders,
    practice,
    products,
    spreadsheets,
    users,
)
from brse_app.validation import ApiError


def dispatch(request, db, path, query):
    """Public routes run first; every remaining endpoint requires a valid session."""
    response = auth_public.handle(request, db, path, query)
    if response is not None:
        return response
    user = request.user(db)
    if path in (
        "/api/products/export",
        "/api/products/template",
        "/api/products/import",
    ):
        route = spreadsheets
    elif path == "/api/categories":
        route = products
    else:
        route = {
            "auth": auth,
            "products": products,
            "users": users,
            "orders": orders,
            "files": files,
            "notifications": activity,
            "audit": activity,
            "lab": lab,
            "practice": practice,
        }.get(path.split("/")[2])
    if route is not None:
        response = route.handle(request, db, path, query, user)
        if response is not None:
            return response
    raise ApiError(404, "API không tồn tại hoặc phương thức không phù hợp.")
