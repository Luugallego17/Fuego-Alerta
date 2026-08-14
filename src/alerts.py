"""Alertas por WhatsApp (semana 3 — en desarrollo).

Por ahora solo se genera el texto del mensaje; el envío real por
WhatsApp (Twilio o la Cloud API de Meta) se conecta en la semana 3.
"""

NIVELES_QUE_ALERTAN = {"ALTO", "CRÍTICO"}


def formatear_alerta(resultado: dict) -> str:
    """Arma el mensaje de alerta a partir de un resultado de risk_score."""
    return (
        f"🔥 ALERTA DE INCENDIO — {resultado['nombre']}\n"
        f"Nivel de riesgo: {resultado['nivel']}\n"
        f"Focos de calor detectados: {resultado['focos']} "
        f"(el más cercano a {resultado['dist_min_km']} km)\n"
        f"Fuente: satélites NASA (FIRMS). "
        f"Verifica con tu unidad de gestión de riesgos local."
    )


def enviar_whatsapp(mensaje: str, destinatario: str) -> None:
    """Envía la alerta por WhatsApp. Pendiente para la semana 3."""
    # TODO(semana 3): integrar Twilio (twilio.rest.Client) o la Cloud API
    # de Meta. Las credenciales van en .env (ver .env.example).
    raise NotImplementedError("El envío por WhatsApp llega en la semana 3.")
