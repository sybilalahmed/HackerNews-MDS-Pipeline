

WITH raw_posts AS (
    SELECT 
        item_id AS post_id,
        title,
        post_type AS type,
        post_url AS url,
        post_time_epoch AS created_at_timestamp,
        extracted_at AS ingestion_timestamp
    FROM "HN_Analytics"."dbo"."stg_raw_hn_posts"
)

SELECT * FROM raw_posts


  
    WHERE ingestion_timestamp > (SELECT MAX(ingestion_timestamp) FROM "HN_Analytics"."dbo"."dim_posts")
