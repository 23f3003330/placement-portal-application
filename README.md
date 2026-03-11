# PlacementPortal

A Flask web application for managing campus placement drives, built for IITM MAD1 project. Lets the institute admin control everything, companies post job drives, and students discover and apply to opportunities.

## Table of Contents
- [Installation]
- [Usage]
  - [For Students]
  - [For Companies]
  - [For Admin]
- [Features]
  - [For Students]
  - [For Companies]
  - [For Admin]
  - [General Features]
- [Tech Stack]
- [Default Login]

## Installation
1. Clone the repo
2. pip install -r requirement.txt
3. python app.py

## Usage
### For Students
- register and login
- upload resume (pdf)
- browse approved placement drives
- apply to drives and track application status

### For Companies
- register (requires admin approval)
- post placement drives
- review applicants and update shortlist/selection status

### For Admin
- login with default credentials
- approve or reject company registrations
- approve or reject placement drives
- blacklist companies or students
- search across all data
- view all applications

## Features
### For Students
- User Authentication: register and login system
- Resume Upload: upload pdf resume to profile
- Drive Discovery: browse and search approved drives
- Application Tracking: view history and current status of all applications

### For Companies
- Recruiter Dashboard: manage all posted drives
- Drive Management: create, edit, close, delete drives
- Applicant Review: view applicants, shortlist, select, or reject

### For Admin
- Admin Dashboard: stats for companies, students, drives, applications
- Approval System: approve or reject company registrations and drives
- Blacklist Control: blacklist companies (auto-closes their drives) or students
- Search: search students and companies by name

### General Features
- Role-Based Access: three separate dashboards for admin, company, student
- Error Handling: custom 404 page
- Database: SQLite with SQLAlchemy ORM, created programmatically
- No JS Logic: all business logic is server-side Flask

## Tech Stack
- Backend: Flask (Python), Flask-SQLAlchemy
- Database: SQLite with SQLAlchemy ORM
- Frontend: HTML5, CSS3, Bootstrap 5.3
- Icons: Bootstrap Icons
- Templating: Jinja2

## Default Login
- Admin: username=admin, password=123

## UI Design Inspiration
- Bootstrap Documentation (https://getbootstrap.com/docs/5.3/)
- Bootstrap Icons (https://icons.getbootstrap.com/)
- Flask Documentation (https://flask.palletsprojects.com/)
