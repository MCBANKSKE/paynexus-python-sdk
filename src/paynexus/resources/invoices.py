"""Invoices resource."""

from __future__ import annotations

from dataclasses import asdict
from typing import Any

from paynexus.http import HttpClient


class InvoicesResource:
    """Interact with the PayNexus Invoices API."""

    def __init__(self, http: HttpClient) -> None:
        self._http = http

    def create(
        self,
        params: dict[str, Any],
        *,
        timeout: float | None = None,
    ) -> dict[str, Any]:
        """Create a new invoice.

        Args:
            params: Invoice creation parameters (amount, description, due_date, etc.).
            timeout: Request timeout in seconds.

        Returns:
            Created invoice response.
        """
        return self._http.post("/invoices", json=params, timeout=timeout)

    def list(
        self,
        params: dict[str, Any] | None = None,
        *,
        timeout: float | None = None,
    ) -> dict[str, Any]:
        """List invoices for the authenticated merchant.

        Args:
            params: Optional query parameters (status, per_page, page, etc.).
            timeout: Request timeout in seconds.

        Returns:
            Paginated list of invoices.
        """
        query = {k: v for k, v in (params or {}).items() if v is not None}
        return self._http.get("/invoices", params=query or None, timeout=timeout)

    def get(
        self,
        invoice_id: str,
        *,
        timeout: float | None = None,
    ) -> dict[str, Any]:
        """Get a specific invoice by ID.

        Args:
            invoice_id: The invoice ID or reference.
            timeout: Request timeout in seconds.

        Returns:
            Invoice details.
        """
        return self._http.get(f"/invoices/{invoice_id}", timeout=timeout)

    def update(
        self,
        invoice_id: str,
        params: dict[str, Any],
        *,
        timeout: float | None = None,
    ) -> dict[str, Any]:
        """Update an existing invoice.

        Args:
            invoice_id: The invoice ID or reference.
            params: Fields to update (description, due_date, status, etc.).
            timeout: Request timeout in seconds.

        Returns:
            Updated invoice response.
        """
        return self._http.put(
            f"/invoices/{invoice_id}", json=params, timeout=timeout
        )

    def delete(
        self,
        invoice_id: str,
        *,
        timeout: float | None = None,
    ) -> dict[str, Any]:
        """Delete an invoice.

        Args:
            invoice_id: The invoice ID or reference.
            timeout: Request timeout in seconds.

        Returns:
            Deletion confirmation.
        """
        return self._http.delete(f"/invoices/{invoice_id}", timeout=timeout)

    def send(
        self,
        invoice_id: str,
        *,
        timeout: float | None = None,
    ) -> dict[str, Any]:
        """Send an invoice to the customer.

        Args:
            invoice_id: The invoice ID or reference.
            timeout: Request timeout in seconds.

        Returns:
            Send confirmation response.
        """
        return self._http.post(
            f"/invoices/{invoice_id}/send", timeout=timeout
        )