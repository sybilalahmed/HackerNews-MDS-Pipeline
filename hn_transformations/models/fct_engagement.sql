{{ config(
    materialized='incremental',
    unique_key='engagement_id'
) }}

WITH raw_engagement AS (
    SELECT 
        CONCAT(item_id, '_', extracted_at) AS engagement_id,
        item_id AS post_id,
        score,
        comment_count,
        extracted_at AS ingestion_timestamp
    FROM {{ source('dbo', 'stg_raw_hn_posts') }}
)

SELECT * FROM raw_engagement

{% if is_incremental() %}
  
    WHERE ingestion_timestamp > (SELECT MAX(ingestion_timestamp) FROM {{ this }})
{% else %}
    
    WHERE ingestion_timestamp >= DATEADD(day, -3, GETDATE())
{% endif %}