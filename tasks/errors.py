from rest_framework.response import Response
from rest_framework.views import exception_handler


def error_response(code, message, details, status):
    return Response(
        {
            "error": {
                "code": str(code),
                "message": str(message),
                "details": details
            }
        },
        status=status
    )


def format_serializer_errors(errors):
    details = []

    for field, issues in errors.items():

        if not isinstance(issues, (list, tuple)):
            issues = [issues]

        for issue in issues:
            details.append({
                "field": str(field),
                "issue": str(issue)
            })

    return details


def custom_exception_handler(exc, context):

    response = exception_handler(exc, context)

    if response is None:
        return None

    if response.status_code == 400:
        return error_response(
            "VALIDATION_ERROR",
            "Validation failed",
            format_serializer_errors(response.data),
            400
        )

    if response.status_code == 404:
        return error_response(
            "NOT_FOUND",
            "Resource not found",
            [],
            404
        )

    return response
