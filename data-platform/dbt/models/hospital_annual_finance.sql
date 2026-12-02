select
    reporting_year,
    count(distinct ccn) as hospital_count,
    sum(net_patient_revenue) as net_patient_revenue,
    sum(operating_expenses) as operating_expenses,
    sum(net_income) as net_income,
    sum(net_income) / nullif(sum(net_patient_revenue), 0) as net_margin
from {{ source('raw', 'hospital_finance') }}
group by reporting_year
