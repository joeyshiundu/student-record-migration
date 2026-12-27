select course_code, course_name
from {{ source('staging', 'courses') }}
