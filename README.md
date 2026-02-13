# Hospital Booking System — Backend (Django + DRF)

## Overview

A multi‑tenant hospital appointment platform that supports hospitals, doctors and patients. The system enables hospital onboarding, doctor schedule management, automatic slot generation and secure appointment booking using OTP authentication.

This repository currently contains the backend APIs and booking engine.

---

## Core Features Implemented

### Authentication

* Patient login using OTP (phone based)
* JWT access & refresh tokens
* Role‑based profiles (Patient, Doctor, Admin ready structure)

### Hospital Discovery

* List hospitals
* List departments by hospital
* List doctors by department
* List doctor available slots

### Appointment Engine

* Booking preview (validation stage)
* Booking confirm (transaction safe)
* Patient appointments list
* Cancel appointment
* Reschedule appointment

### Doctor Dashboard

* Today's appointments
* Upcoming appointments
* Slot utilization metrics

### Scheduling System

* Doctor weekly schedule configuration
* Automatic rolling slot generation (7‑day window)
* Logical expiration of past slots (no deletion)
* Capacity protected booking (prevents double booking)

### Notifications (Foundation)

* Event based notification trigger (booking event integrated)

---

## Architecture

Layered Service Architecture:

Presentation Layer
→ Django REST APIs

Service Layer
→ Booking engine
→ Slot generation engine
→ Authentication service

Data Layer
→ Relational DB models

Key Principle:

> All bookings occur inside database transactions to prevent race conditions.

---

## User Roles

| Role           | Capabilities                          |
| -------------- | ------------------------------------- |
| Patient        | Search & book appointments            |
| Doctor         | View schedule & appointments          |
| Hospital Admin | Configure hospital data (admin panel) |
| Super Admin    | Activate hospitals (future ready)     |

---

## Booking Workflow

1. Patient searches hospital → department → doctor
2. System returns available slots
3. Patient requests booking preview
4. Server validates slot and rules
5. Patient confirms booking
6. Transaction locks slot and creates appointment
7. Notification triggered

State Lifecycle:

SLOT → PREVIEW → CONFIRM → WAIT → VISIT → CLOSED

---

## Important Design Decisions

### Preview + Confirm Pattern

Prevents accidental or bot bookings and allows patient detail confirmation.

### Transaction Locking

Slot row locked before booking to avoid double booking.

### Rolling Slot Window

Only future slots generated automatically (7 days).
Past slots remain for history but become inactive.

### Logical Expiry

Medical records are never deleted — only marked inactive.

---

## Project Structure

```
backend/
 ├── accounts/        # authentication & profiles
 ├── hospital/        # hospital model & APIs
 ├── department/      # departments & treatments
 ├── doctor/          # doctors, schedules, appointments
 ├── patient/         # patient facing APIs
 ├── common/          # notifications & shared utilities
```

---

## Setup Instructions

### 1. Create Virtual Environment

```
python -m venv venv
venv\Scripts\activate
```

### 2. Install Dependencies

```
pip install -r requirements.txt
```

### 3. Run Migrations

```
python manage.py makemigrations
python manage.py migrate
```

### 4. Create Superuser

```
python manage.py createsuperuser
```

### 5. Start Server

```
python manage.py runserver
```

Server runs at:
[http://127.0.0.1:8000](http://127.0.0.1:8000)

---

## Key API Endpoints

### Authentication

POST /api/accounts/auth/patient/request-otp/
POST /api/accounts/auth/patient/verify-otp/

### Discovery

GET /api/patient/hospitals/
GET /api/patient/hospitals/{id}/departments/
GET /api/patient/departments/{id}/doctors/
GET /api/patient/doctors/{id}/slots/

### Booking

POST /api/patient/bookings/preview/
POST /api/patient/bookings/confirm/

### Appointment Management

GET /api/patient/appointments/
POST /api/patient/appointments/{id}/cancel/
POST /api/patient/appointments/{id}/reschedule/

### Doctor Dashboard

GET /api/doctor/dashboard/today-appointments/
GET /api/doctor/dashboard/upcoming-appointments/
GET /api/doctor/dashboard/slot-utilization/

---

## Slot Generation Command

```
python manage.py generate_slots
```

Automatically keeps next 7 days available.

---

## Security Considerations

* JWT authentication required for protected APIs
* Booking occurs only in DB transaction
* Slot capacity validated twice (preview + confirm)
* Past slots cannot be booked

---

## Future Enhancements (Planned)

* Hospital Admin onboarding workflow
* Doctor credential provisioning
* Payment integration
* SMS/Email notification delivery
* Mobile app integration
* Analytics dashboards

---

## Current Status

Backend booking engine is functional and production‑pattern compliant.
System supports full appointment lifecycle from discovery to completion.
