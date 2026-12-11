-- Sample data so the pages and report have something to show.

INSERT INTO Companies (company_id, name, industry, location) VALUES
    (1, 'Google',       'Technology',          'Mountain View, CA'),
    (2, 'Microsoft',    'Technology',          'Redmond, WA'),
    (3, 'Amazon',       'E-commerce',          'Seattle, WA'),
    (4, 'Capital One',  'Finance',             'McLean, VA'),
    (5, 'Epic Systems', 'Healthcare Software', 'Verona, WI'),
    (6, 'Salesforce',   'Technology',          'San Francisco, CA'),
    (7, 'Caterpillar',  'Manufacturing',       'Peoria, IL'),
    (8, 'Eli Lilly',    'Pharmaceuticals',     'Indianapolis, IN');

INSERT INTO Statuses (status_id, name, sort_order, is_response) VALUES
    (1, 'Applied',           1, 0),
    (2, 'Online Assessment', 2, 1),
    (3, 'Interviewing',      3, 1),
    (4, 'Offer',             4, 1),
    (5, 'Rejected',          5, 1),
    (6, 'No Response',       6, 0);

INSERT INTO Tags (tag_id, name) VALUES
    (1, 'Backend'),
    (2, 'Career Fair'),
    (3, 'Data'),
    (4, 'Dream Job'),
    (5, 'Frontend'),
    (6, 'Referral'),
    (7, 'Remote');

INSERT INTO Applications (application_id, company_id, status_id, position_title, date_applied, salary, notes) VALUES
    ( 1, 1, 3, 'Software Engineer',                   '2026-08-18', 165000, 'Recruiter screen done, onsite scheduled'),
    ( 2, 2, 2, 'Software Engineer',                   '2026-08-20', 150000, 'OA due in 5 days'),
    ( 3, 3, 5, 'SDE I',                               '2026-08-22', 145000, NULL),
    ( 4, 4, 4, 'Associate Software Engineer',         '2026-08-25', 120000, 'Offer deadline Dec 1'),
    ( 5, 5, 3, 'Software Developer',                  '2026-08-28', 115000, 'Met them at the career fair'),
    ( 6, 6, 6, 'Associate Member of Technical Staff', '2026-09-02', 140000, NULL),
    ( 7, 7, 1, 'Software Engineer',                   '2026-09-05',  95000, NULL),
    ( 8, 8, 2, 'Data Analyst',                        '2026-09-08',  90000, NULL),
    ( 9, 1, 6, 'Data Engineer',                       '2026-09-10',   NULL, NULL),
    (10, 2, 5, 'Program Manager',                     '2026-09-14', 130000, 'Rejected after phone screen'),
    (11, 3, 3, 'Data Engineer I',                     '2026-09-18', 135000, NULL),
    (12, 4, 6, 'Data Analyst',                        '2026-09-21', 100000, NULL),
    (13, 5, 4, 'Technical Solutions Engineer',        '2026-09-25', 105000, NULL),
    (14, 6, 1, 'Frontend Engineer',                   '2026-09-30',   NULL, NULL),
    (15, 7, 5, 'Data Scientist',                      '2026-10-03',  98000, NULL),
    (16, 8, 1, 'Software Engineer',                   '2026-10-07', 102000, 'Referral from an alum'),
    (17, 1, 1, 'Frontend Engineer',                   '2026-10-12', 158000, NULL),
    (18, 3, 2, 'Frontend Engineer',                   '2026-10-15', 140000, NULL),
    (19, 2, 6, 'Data Scientist',                      '2026-10-20',   NULL, NULL),
    (20, 4, 3, 'Software Engineer',                   '2026-10-24', 125000, NULL),
    (21, 6, 1, 'Backend Engineer',                    '2026-11-03', 142000, NULL),
    (22, 5, 1, 'Data Analyst',                        '2026-11-10',  88000, NULL);

INSERT INTO ApplicationTags (application_id, tag_id) VALUES
    ( 1, 1), ( 1, 4), ( 1, 6),
    ( 2, 1),
    ( 3, 1), ( 3, 2),
    ( 4, 1), ( 4, 2),
    ( 5, 2),
    ( 6, 1), ( 6, 7),
    ( 7, 2),
    ( 8, 3),
    ( 9, 3), ( 9, 4),
    (11, 3), (11, 6),
    (12, 3), (12, 7),
    (13, 2),
    (14, 5), (14, 7),
    (15, 3),
    (16, 1), (16, 6),
    (17, 5), (17, 4),
    (18, 5),
    (19, 3), (19, 7),
    (20, 1),
    (21, 1), (21, 7),
    (22, 3), (22, 2);
