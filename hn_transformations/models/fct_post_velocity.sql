{{ config(materialized='table') }}

WITH base_metrics AS (
    SELECT
        f.post_id,
        f.score AS post_score,
        f.comment_count,
        f.ingestion_timestamp AS snapshot_at,
      
        DATEDIFF(
            HOUR, 
            DATEADD(SECOND, p.created_at_timestamp, '1970-01-01 00:00:00'), 
            f.ingestion_timestamp
        ) AS post_age_hours
    FROM {{ ref('fct_engagement') }} f
    JOIN {{ ref('dim_posts') }} p ON f.post_id = p.post_id
),

calculated_gravity AS (
    SELECT
        post_id,
        post_score,
        comment_count,
        post_age_hours,
       
        CAST(
            (post_score - 1) / POWER((CASE WHEN post_age_hours < 0 THEN 0 ELSE post_age_hours END + 2), 1.8) 
            AS DECIMAL(18, 4)
        ) AS gravity_score
    FROM base_metrics
)

SELECT
    post_id,
    post_score,
    comment_count,
    post_age_hours,
    gravity_score,
    DENSE_RANK() OVER (ORDER BY gravity_score DESC) AS velocity_rank
FROM calculated_gravity