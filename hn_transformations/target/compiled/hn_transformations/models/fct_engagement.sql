

WITH raw_engagement AS (
    SELECT 
        CONCAT(item_id, '_', extracted_at) AS engagement_id,
        item_id AS post_id,
        score,
        comment_count,
        extracted_at AS ingestion_timestamp
    FROM "HN_Analytics"."dbo"."stg_raw_hn_posts"
)

SELECT * FROM raw_engagement


  
    WHERE ingestion_timestamp > (SELECT MAX(ingestion_timestamp) FROM "HN_Analytics"."dbo"."fct_engagement")
