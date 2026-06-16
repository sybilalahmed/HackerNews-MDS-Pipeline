{{ config(
    materialized='incremental',
    unique_key='post_id'
) }}

WITH raw_posts AS (
    SELECT 
        item_id AS post_id,
        title,
        post_type AS type,
        post_url AS url,
        post_time_epoch AS created_at_timestamp,
        extracted_at AS ingestion_timestamp
    FROM {{ source('dbo', 'stg_raw_hn_posts') }}
)

SELECT * FROM raw_posts

{% if is_incremental() %}
  
    WHERE ingestion_timestamp > (SELECT MAX(ingestion_timestamp) FROM {{ this }})
{% else %}
    
    WHERE ingestion_timestamp >= DATEADD(day, -3, GETDATE())
{% endif %}