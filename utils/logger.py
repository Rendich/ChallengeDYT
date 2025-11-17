import datetime
import traceback

logs = ""  # <-- acumulador


def log(msg: str, level: str = "INFO", console: bool = True):
    """Log simple con timestamp y nivel."""
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    formatted = f"[{timestamp}] [{level}] {msg}"
    if console:
        print(formatted)
    return formatted


def log_error(e: Exception, context: str = "") -> str:
    """Maneja errores y devuelve el mensaje con traza resumida."""
    tb = traceback.format_exc(limit=2)
    err_msg = f"❌ ERROR en {context}: {e}\n{tb}"
    print(err_msg)
    return err_msg


def log_to_ui(message: str) -> str:
    """Acumula y devuelve logs en formato append para Gradio."""
    # nonlocal logs
    global logs
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    formatted = f"[{timestamp}] {message}\n"
    print(formatted)
    logs += formatted + "\n"
    return logs
