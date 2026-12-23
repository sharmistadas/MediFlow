"""Dashboard statistics schema."""
from __future__ import annotations

from pydantic import BaseModel


class DashboardStats(BaseModel):
    total_patients: int
    total_doctors: int
    total_departments: int
    total_appointments: int
    today_appointments: int
    pending_appointments: int
    confirmed_appointments: int
    completed_appointments: int
    cancelled_appointments: int
    recent_registrations: list[dict]
    recent_appointments: list[dict]
    status_breakdown: list[dict]
    department_stats: list[dict]
