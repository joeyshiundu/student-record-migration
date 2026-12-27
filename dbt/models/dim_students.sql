select
    student_id,
    full_name,
    cast(date_of_birth as date) as date_of_birth,
    phone,
    course_code,
    source
from {{ source('staging', 'students') }}
