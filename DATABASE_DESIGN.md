# Database Design: Job Application Tracker

**DBMS:** SQLite 3

The app tracks a student's job applications. **Applications** is the main table (Requirement 1). **ApplicationTags** is the supporting table that changes along with it. **Companies**, **Statuses** and **Tags** are lookup tables that fill the dropdowns and checkboxes.

## Schema

**Bold** = primary key, *italic* = foreign key.

- Companies(**company_id**, name, industry, location)
- Statuses(**status_id**, name, sort_order, is_response)
- Tags(**tag_id**, name)
- Applications(**application_id**, *company_id*, *status_id*, position_title, date_applied, salary, notes)
- ApplicationTags(***application_id***, ***tag_id***)

## Tables

### Companies
| Column | Type | Constraints |
|---|---|---|
| company_id | INTEGER | **PRIMARY KEY** |
| name | TEXT | NOT NULL, UNIQUE |
| industry | TEXT | |
| location | TEXT | |

### Statuses
| Column | Type | Constraints |
|---|---|---|
| status_id | INTEGER | **PRIMARY KEY** |
| name | TEXT | NOT NULL, UNIQUE |
| sort_order | INTEGER | NOT NULL. Sets the order of statuses in dropdowns and the report |
| is_response | INTEGER | NOT NULL, CHECK (is_response IN (0, 1)). 1 means the company replied |

### Tags
| Column | Type | Constraints |
|---|---|---|
| tag_id | INTEGER | **PRIMARY KEY** |
| name | TEXT | NOT NULL, UNIQUE |

### Applications (main table)
| Column | Type | Constraints |
|---|---|---|
| application_id | INTEGER | **PRIMARY KEY** |
| company_id | INTEGER | NOT NULL, **FOREIGN KEY → Companies(company_id)** |
| status_id | INTEGER | NOT NULL, **FOREIGN KEY → Statuses(status_id)** |
| position_title | TEXT | NOT NULL |
| date_applied | TEXT | NOT NULL, stored as `YYYY-MM-DD` |
| salary | INTEGER | CHECK (salary >= 0). USD per year. NULL means unknown |
| notes | TEXT | |

### ApplicationTags (supporting, many-to-many)
| Column | Type | Constraints |
|---|---|---|
| application_id | INTEGER | NOT NULL, **FOREIGN KEY → Applications(application_id) ON DELETE CASCADE** |
| tag_id | INTEGER | NOT NULL, **FOREIGN KEY → Tags(tag_id)** |
| | | **PRIMARY KEY (application_id, tag_id)** |
