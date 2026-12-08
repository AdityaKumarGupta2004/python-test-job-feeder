The feed lacked case-insensitive city matching, minimum experience parsing, and reliable duplicate detection.
City aliases now ignore capitalization; experience ranges use the first number.
Deduplication now ignores case, trims text, and removes UTM tracking parameters from URLs.
Added search(jobs, city=None, role_contains=None, fresher_only=True) with normalized city and title matching.
Added a dependency-free GET /jobs endpoint; city and q query parameters filter the fresher results.
Added a mobile-first frontend with a city selector, role search, and job cards served at /.
Run locally with: python -m jobfeed.api
Example: http://127.0.0.1:8000/jobs?city=Pune&q=analyst
Threw away framework/dependency setup in favor of Python's built-in HTTP server.
No deployment credentials or hosting configuration are available in this workspace.
