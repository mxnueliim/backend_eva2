from django.contrib import messages
from django.contrib.messages.views import SuccessMessageMixin
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.forms.utils import ErrorDict

class FormMessagesMixin(SuccessMessageMixin):
    """
    - Success en form_valid()
    - Muestra alert-danger si hay ValidationError/IntegrityError dentro de form_valid()
    - Y también muestra alert-danger en form_invalid() (errores de formulario/model.clean)
    """
    success_message = None

    def form_valid(self, form):
        try:
            with transaction.atomic():
                resp = super().form_valid(form)
            if self.success_message:
                messages.success(self.request, self.success_message)
            return resp
        except (ValidationError, IntegrityError) as e:
            msg = "; ".join(e.messages) if isinstance(e, ValidationError) else str(e)
            messages.error(self.request, msg or "No se pudo guardar. Revisa los datos.")
            form.add_error(None, msg)
            return self.form_invalid(form)

    def form_invalid(self, form):
        # construir un mensaje corto y legible con los errores
        def _flatten_errors(errs: ErrorDict) -> str:
            parts = []
            for field, msgs in errs.items():
                label = "Error" if field == "__all__" else field
                for m in msgs:
                    parts.append(f"{label}: {m}")
            return " | ".join(parts) if parts else "Revisa los datos del formulario."
        messages.error(self.request, _flatten_errors(form.errors))
        return super().form_invalid(form)

class DeleteMessagesMixin:
    delete_success_message = "Registro eliminado correctamente."
    delete_error_message   = "No se pudo eliminar este registro."

    def delete(self, request, *args, **kwargs):
        try:
            with transaction.atomic():
                resp = super().delete(request, *args, **kwargs)
            messages.success(self.request, self.delete_success_message)
            return resp
        except (ValidationError, IntegrityError) as e:
            messages.error(self.request, str(e) or self.delete_error_message)
            from django.shortcuts import redirect
            return redirect(self.get_success_url())
