{{ config(materialized='table') }}

WITH raw_source AS (
    SELECT 
        author,
        extracted_at
    FROM {{ source('dbo', 'stg_raw_hn_posts') }}
    WHERE author IS NOT NULL AND TRIM(author) <> ''
),

user_metrics AS (
    SELECT
        TRIM(author) AS author_username,
    
        MIN(extracted_at) OVER (PARTITION BY author) AS first_seen_at,
        MAX(extracted_at) OVER (PARTITION BY author) AS last_seen_at,
        ROW_NUMBER() OVER (PARTITION BY author ORDER BY extracted_at DESC) AS row_num
    FROM raw_source
)

SELECT
    author_username,
    first_seen_at,
    last_seen_at
FROM user_metrics
WHERE row_num = 1