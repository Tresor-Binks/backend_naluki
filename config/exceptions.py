"""
Handler d'exceptions DRF unique : uniformise le format des erreurs renvoyées
au client Flutter, quelle que soit l'app d'origine.

Format de sortie :
{
  "error": {
    "code": "validation_error" | "not_found" | "permission_denied" | ...,
    "message": "Message lisible",
    "details": { ... }   # optionnel, ex. erreurs de champ
  }
}
"""

from rest_framework.response import Response
from rest_framework.views import exception_handler
from rest_framework import status


def error_response(code, message, status_code, details=None):
    """
    À utiliser dans les vues qui renvoient une erreur "à la main" (hors
    exception DRF), pour garder EXACTEMENT la même enveloppe que
    naluki_exception_handler ci-dessous.
    """
    return Response({"error": {"code": code, "message": message, "details": details}}, status=status_code)


def naluki_exception_handler(exc, context):
    response = exception_handler(exc, context)

    if response is None:
        return None

    code_by_status = {
        status.HTTP_400_BAD_REQUEST: "validation_error",
        status.HTTP_401_UNAUTHORIZED: "unauthenticated",
        status.HTTP_403_FORBIDDEN: "permission_denied",
        status.HTTP_404_NOT_FOUND: "not_found",
        status.HTTP_405_METHOD_NOT_ALLOWED: "method_not_allowed",
        status.HTTP_409_CONFLICT: "conflict",
    }

    detail = response.data

    if isinstance(detail, dict) and "detail" in detail:
        message = str(detail["detail"])
        details = detail
    elif isinstance(detail, dict):
        message = "Une erreur est survenue."
        details = detail
    elif isinstance(detail, list) and detail:
        # Cas d'une ValidationError levée avec une chaîne simple hors contexte
        # de champ (ex: raise serializers.ValidationError("...") dans un
        # .create()) : DRF la retourne sous forme de liste, pas de dict.
        message = str(detail[0])
        details = {"nonFieldErrors": [str(d) for d in detail]}
    elif isinstance(detail, str):
        message = detail
        details = None
    else:
        message = "Une erreur est survenue."
        details = None

    response.data = {
        "error": {
            "code": code_by_status.get(response.status_code, "error"),
            "message": message,
            "details": details,
        }
    }
    return response
